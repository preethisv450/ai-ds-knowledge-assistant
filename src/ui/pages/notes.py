"""Notes: browse the uploaded PDFs by semester (or first-year cycle) and subject.

Everything on this page comes from the document manifest: a PDF registered
against exactly one module is that unit's notes. Opening one hands it to the
browser's own PDF viewer in a new tab, which already does search, zoom,
thumbnails and printing better than anything worth rebuilding here.

Streamlit only serves files under ./static, so each PDF gets a hard link in
static/notes/ the first time the page runs. A link costs no disk space and the
folder is in .gitignore; delete it and it rebuilds itself.
"""
import json
from pathlib import Path
from urllib.parse import quote

import streamlit as st

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "data" / "processed" / "documents.json"
CURRICULUM = ROOT / "data" / "processed" / "curriculum.json"
PDF_DIR = ROOT / "data" / "pdfs"
SERVED = ROOT / "static" / "notes"
CYCLES = ROOT / "data" / "processed" / "first_year_cycles.json"

# First year is taught as two cycles rather than two semesters: a student does
# Physics in one half and Chemistry in the other. The syllabus does not say
# which subjects go with which, so the default is by department - PH physics,
# CY chemistry, everything else common to both - and first_year_cycles.json
# overrides it when someone writes the real split down.
PHYSICS, CHEMISTRY = "Physics cycle", "Chemistry cycle"

# A glyph per department, so the grid is scannable.
_DEPT_ICONS = {
    "MA": "sigma", "PH": "atom", "CY": "flask", "CH": "flask", "BT": "flask",
    "CS": "code", "EC": "chip", "EE": "bolt", "ME": "cog", "IM": "cog",
    "CV": "ruler", "DC": "chip", "DS": "chart", "AI": "chip",
}
_GLYPHS = {
    "sigma": '<path d="M18 4H6l6 8-6 8h12"/>',
    "atom": '<circle cx="12" cy="12" r="2"/><path d="M20.2 20.2c1.9-1.9-.6-7-5.6-12s-10.1-7.5-12-5.6 .6 7 5.6 12 10.1 7.5 12 5.6z"/><path d="M3.8 20.2c-1.9-1.9.6-7 5.6-12s10.1-7.5 12-5.6-.6 7-5.6 12-10.1 7.5-12 5.6z"/>',
    "flask": '<path d="M9 3h6M10 3v6l-5.5 9A2 2 0 0 0 6.2 21h11.6a2 2 0 0 0 1.7-3L14 9V3"/>',
    "code": '<path d="m16 18 6-6-6-6M8 6l-6 6 6 6"/>',
    "chip": '<rect x="7" y="7" width="10" height="10" rx="1"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>',
    "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "cog": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>',
    "ruler": '<path d="m16 2 6 6L8 22l-6-6z"/><path d="m11 7 2 2M8 10l2 2M5 13l2 2"/>',
    "chart": '<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 5-6"/>',
    "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
}


def _glyph(code):
    name = _DEPT_ICONS.get((code or "")[2:4].upper(), "book")
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + _GLYPHS[name] + "</svg>")

_PDF_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
    '<path d="M14 2v6h6"/></svg>'
)

_CSS = """
<style>
  .nt-stats{display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
    gap:14px; margin:4px 0 22px;}
  .nt-stat{background:#fff; border:1px solid #DCE3EF; border-radius:14px; padding:16px 18px;}
  .nt-stat b{display:block; font-size:28px; line-height:1.1; color:#0F2A62;}
  .nt-stat span{font-size:12.5px; color:#5A6B8C;}
  .nt-unit{display:flex; align-items:center; gap:10px; padding:4px 0 2px;}
  .nt-no{font-variant-numeric:tabular-nums; color:#8595B2; font-size:13px; font-weight:700;}
  .nt-name{font-size:14.5px; color:#18233A; font-weight:600;}
  .nt-none{font-size:13px; color:#8595B2; padding:2px 0 8px;}
  .nt-files{display:flex; flex-wrap:wrap; gap:8px; margin:2px 0 12px;}
  .nt-open{display:inline-flex; align-items:center; gap:7px; text-decoration:none;
    background:#0F2A62; color:#fff !important; font-size:13px; font-weight:600;
    padding:8px 14px; border-radius:9px; transition:background .15s;}
  .nt-open:hover{background:#1C4494;}
  .nt-open svg{width:15px; height:15px; flex:none;}
  .nt-pages{font-size:12px; color:#8595B2; align-self:center;}

  /* Subject cards. */
  .nt-card{border:1px solid #DCE3EF; border-radius:14px; background:#fff;
    padding:16px 18px 12px; display:flex; flex-direction:column;
    /* A fixed body height keeps every Open button on the same line, whether
       the subject name wraps to one line or three. */
    min-height:152px;}
  .nt-card h4{flex:1;}
  .nt-card .ic{width:38px; height:38px; border-radius:10px; background:#EEF3FC;
    color:#0F2A62; display:flex; align-items:center; justify-content:center; margin-bottom:12px;}
  .nt-card .ic svg{width:20px; height:20px;}
  .nt-card h4{margin:0 0 8px; font-size:15px; line-height:1.3; color:#18233A; font-weight:650;}
  .nt-card .meta{font-size:12.5px; color:#8595B2;}
  .nt-back{margin-bottom:6px;}

  /* Semesters and cycles as cards rather than radio dots. */
  .st-key-notes_semester [data-testid="stWidgetLabel"]{display:none;}
  .st-key-notes_semester [role="radiogroup"]{gap:12px; flex-wrap:wrap;}
  .st-key-notes_semester [role="radiogroup"] label{margin:0 !important;
    padding:14px 22px !important; border:1px solid #DCE3EF; border-radius:14px;
    background:#fff; cursor:pointer; transition:border-color .15s, box-shadow .15s;}
  .st-key-notes_semester [role="radiogroup"] label:hover{border-color:#9DB9EC;}
  .st-key-notes_semester [role="radiogroup"] label > div:first-child{display:none !important;}
  .st-key-notes_semester [role="radiogroup"] label p{font-size:16px; font-weight:700;
    color:#5A6B8C; margin:0;}
  .st-key-notes_semester [role="radiogroup"] label:has(input:checked){
    border-color:#0F2A62; box-shadow:0 2px 10px rgba(15,42,98,.12);}
  .st-key-notes_semester [role="radiogroup"] label:has(input:checked) p{color:#0F2A62;}
</style>
"""


@st.cache_data(show_spinner=False)
def _manifest():
    try:
        loaded = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except Exception:
        return []
    return loaded.get("documents", loaded) if isinstance(loaded, dict) else loaded


@st.cache_data(show_spinner=False)
def _curriculum():
    """[(year, semester, code, name, [(module_id, title)])] in syllabus order."""
    try:
        data = json.loads(CURRICULUM.read_text(encoding="utf-8"))
    except Exception:
        return []
    out = []
    for year in data.get("years", []):
        for sem in year.get("semesters", []):
            for subject in sem.get("subjects", []):
                out.append((
                    year.get("year", ""),
                    sem.get("semester", ""),
                    subject.get("code", ""),
                    subject.get("name", ""),
                    [(m.get("id"), m.get("title") or m.get("id")) for m in subject.get("modules", [])],
                ))
    return out


@st.cache_data(show_spinner=False)
def _files_by_module():
    """{module_id: [filename]} for decks covering a single module."""
    out = {}
    for entry in _manifest():
        modules = entry.get("modules") or {}
        if len(modules) != 1:
            continue
        name = entry.get("file", "")
        if (PDF_DIR / name).exists():
            out.setdefault(next(iter(modules)), []).append(name)
    return {k: sorted(v) for k, v in out.items()}


@st.cache_data(show_spinner=False)
def _page_count(name):
    try:
        import pymupdf
        with pymupdf.open(PDF_DIR / name) as doc:
            return doc.page_count
    except Exception:
        return 0


@st.cache_data(show_spinner=False)
def _cycle_overrides():
    """{cycle name: [subject codes]} written by hand, if anyone has."""
    try:
        return json.loads(CYCLES.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _cycles_of(code):
    """Which first-year cycles a subject belongs to, or none at all.

    Once first_year_cycles.json exists it is the whole truth: the first year is
    shared across every branch, so most of its 37 subjects belong to other
    streams, and a subject left out of both lists is left off the page.
    Without that file, fall back to the department letters.
    """
    overrides = _cycle_overrides()
    if overrides:
        return [c for c, codes in overrides.items() if code in codes]
    dept = (code or "")[2:4].upper()
    if dept == "PH":
        return [PHYSICS]
    if dept == "CY":
        return [CHEMISTRY]
    return [PHYSICS, CHEMISTRY]


def _groups(subjects):
    """[(group name, [subject])] - cycles for first year, semesters after it."""
    buckets, order = {}, []

    def put(name, row):
        if name not in buckets:
            buckets[name] = []
            order.append(name)
        buckets[name].append(row)

    for row in subjects:
        year, semester = row[0], row[1]
        if year == "Year 1":
            for cycle in _cycles_of(row[2]):
                put(cycle, row)
        else:
            put(semester, row)

    def rank(name):
        if name == PHYSICS:
            return (0, 0)
        if name == CHEMISTRY:
            return (0, 1)
        return (1, int("".join(ch for ch in name if ch.isdigit()) or 0))

    return [(name, buckets[name]) for name in sorted(order, key=rank)]


def _served(name):
    """The public URL for one PDF, linking it into ./static the first time."""
    SERVED.mkdir(parents=True, exist_ok=True)
    link = SERVED / name
    source = PDF_DIR / name
    if not link.exists():
        try:
            link.hardlink_to(source)
        except Exception:
            # Different filesystem, or a platform without hard links.
            link.write_bytes(source.read_bytes())
    return f"app/static/notes/{quote(name)}"


def _pick(code):
    st.session_state["notes_subject"] = code


def _clear():
    st.session_state.pop("notes_subject", None)


def _units_of(subject, by_module):
    """One subject's units, each with its notes as new-tab links."""
    _, _, code, name, modules = subject
    st.button("← All subjects", key="nt_back", on_click=_clear)
    st.markdown(
        f'<div class="nt-unit" style="margin:6px 0 14px"><span class="nt-name" '
        f'style="font-size:19px;color:#0F2A62">{name}</span>'
        f'<span class="nt-pages">{code}</span></div>',
        unsafe_allow_html=True,
    )
    for n, (mid, title) in enumerate(modules, start=1):
        st.markdown(
            f'<div class="nt-unit"><span class="nt-no">{n:02d}</span>'
            f'<span class="nt-name">{title}</span></div>',
            unsafe_allow_html=True,
        )
        found = by_module.get(mid, [])
        if not found:
            st.markdown('<div class="nt-none">No notes uploaded for this unit yet.</div>',
                        unsafe_allow_html=True)
            continue
        links = []
        for filename in found:
            pages = _page_count(filename)
            label = "Notes" if len(found) == 1 else filename.replace(".pdf", "")[:28]
            links.append(
                f'<a class="nt-open" href="{_served(filename)}" target="_blank" '
                f'rel="noopener">{_PDF_ICON}{label}</a>'
                + (f'<span class="nt-pages">{pages} pages</span>' if pages else "")
            )
        st.markdown(f'<div class="nt-files">{"".join(links)}</div>', unsafe_allow_html=True)


def _grid(rows, by_module):
    """Subject cards, three to a row."""
    for start in range(0, len(rows), 3):
        for col, subject in zip(st.columns(3), rows[start:start + 3]):
            _, _, code, name, modules = subject
            notes = sum(len(by_module.get(mid, [])) for mid, _ in modules)
            with col:
                with st.container(key=f"card|{code}"):
                    st.markdown(
                        f'<div class="nt-card"><div class="ic">{_glyph(code)}</div>'
                        f"<h4>{name}</h4>"
                        f'<div class="meta">{len(modules)} unit{"" if len(modules) == 1 else "s"}'
                        + (f' &middot; {notes} note{"" if notes == 1 else "s"}' if notes else "")
                        + "</div></div>",
                        unsafe_allow_html=True,
                    )
                    st.button("Open  →", key=f"open|{code}", on_click=_pick, args=(code,),
                              use_container_width=True)


def show_notes():
    st.markdown(_CSS, unsafe_allow_html=True)

    subjects = _curriculum()
    by_module = _files_by_module()
    if not subjects:
        st.info("No curriculum yet. Run `python scripts/import_syllabus_pdf.py <syllabus.pdf> --write`.")
        return

    groups = _groups(subjects)
    names = [name for name, _ in groups]

    # Open on a group that actually has notes in it; an empty first screen
    # makes the page look broken when only later semesters have been uploaded.
    stocked = [name for name, rows in groups
               if any(by_module.get(mid) for row in rows for mid, _ in row[4])]
    default = names.index(stocked[0]) if stocked else 0
    chosen = st.radio("Semester", names, horizontal=True, index=default,
                      key="notes_semester")
    here = dict(groups)[chosen]

    open_code = st.session_state.get("notes_subject")
    if open_code:
        subject = next((row for row in here if row[2] == open_code), None)
        if subject:
            _units_of(subject, by_module)
            return
        _clear()   # the chosen subject is not in this group any more

    units = sum(len(row[4]) for row in here)
    files = sum(len(by_module.get(mid, [])) for row in here for mid, _ in row[4])
    st.markdown(
        '<div class="nt-stats">'
        f'<div class="nt-stat"><b>{len(here)}</b><span>Subjects</span></div>'
        f'<div class="nt-stat"><b>{units}</b><span>Units</span></div>'
        f'<div class="nt-stat"><b>{files}</b><span>Note files</span></div>'
        "</div>",
        unsafe_allow_html=True,
    )

    search = st.text_input("Search subjects", placeholder="Search subjects",
                           key="notes_search", label_visibility="collapsed")
    needle = (search or "").strip().lower()
    rows = [row for row in sorted(here, key=lambda r: r[3])
            if not needle or needle in row[3].lower() or needle in row[2].lower()]

    if not rows:
        st.info(f"No subject in {chosen} matches \u201c{search}\u201d.")
        return
    _grid(rows, by_module)

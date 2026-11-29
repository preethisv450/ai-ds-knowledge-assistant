"""Read the section structure out of the lecture-note PDFs.

The syllabus gives one or two levels per module and no more. The lecture decks
your teachers wrote carry their own outline: a section slide in large type,
then the slides belonging to it. This reads that outline straight off the page
by font size and writes it to

  data/processed/note_outlines.json   {module_id: [{heading, items}, ...]}

concepts_from_curriculum.py prefers these over the syllabus for any module a
deck covers, so those modules get their real structure rather than a guess.
Nothing here is invented: every heading is a slide title in the document.

    python scripts/outline_from_notes.py            preview
    python scripts/outline_from_notes.py --write    save the outlines
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data" / "processed" / "documents.json"
PDF_DIR = ROOT / "data" / "pdfs"
OUT = ROOT / "data" / "processed" / "note_outlines.json"

MAX_SECTIONS = 8
MAX_ITEMS = 6
# Front matter and housekeeping slides: real titles, but not course content.
SKIP = re.compile(
    r"^(syllabus|text ?and ?reference|text ?books?|references?|course outcomes?|"
    r"proposed assessment|assessment|outline|contents?|agenda|topics covered|"
    r"thank ?you|questions|recap|module\s*-?\s*[ivx\d]+\.?$|"
    r"unit\s*-?\s*[ivx\d]+|overview|what you will learn|acknowledge)", re.I)
# A deck's cover slide carries the course code in brackets.
COVER = re.compile(r"\(\s*\d{2}[A-Z]{2,6}\d[A-Z]{2,6}\s*\)")


def clean(title):
    """A slide title as a topic name, or "" if it is not one."""
    t = " ".join((title or "").split())
    # Slides are continued with "(Cont’)", "(contd.)", "(continued)" - and the
    # apostrophe is usually the curly one a word processor inserts.
    t = re.sub(r"\s*[\(\[]\s*cont(inued|d|\u2019|')?\.?\s*[\)\]]\s*$", "", t, flags=re.I)
    t = re.sub(r"\s*[-\u2013]\s*cont(inued|d)?\.?\s*$", "", t, flags=re.I)
    t = re.sub(r"^\d+[\.\)]?\s*", "", t)          # "3.Sampling data"
    t = t.strip(" .:-–")
    if len(t) < 4 or len(t) > 70 or SKIP.match(t) or COVER.search(t):
        return ""
    if not any(ch.isalpha() for ch in t):
        return ""
    if len(t.split()) > 10:
        return ""
    # ALL CAPS decks read better in title case.
    return t.title() if t.isupper() else t


def page_titles(doc):
    """(font size, title) for each page, from the largest type near the top."""
    rows = []
    for page in doc:
        spans = []
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = " ".join(span["text"].split())
                    if text:
                        spans.append((round(span["size"], 1), span["bbox"][1],
                                      span["bbox"][0], text))
        if not spans:
            rows.append(None)
            continue
        biggest = max(s[0] for s in spans)
        # Only the top of the slide: a big number in the middle of a chart is
        # not a title.
        picked = [s for s in spans
                  if s[0] >= biggest - 0.6 and s[1] < page.rect.height * 0.45]
        if not picked:
            rows.append(None)
            continue
        picked.sort(key=lambda s: (round(s[1]), s[2]))
        rows.append((biggest, " ".join(p[3] for p in picked)))
    return rows


def outline(doc):
    """The deck's sections and the slides under each, by type size."""
    rows = page_titles(doc)
    sizes = [r[0] for r in rows if r]
    if not sizes:
        return []
    # A page whose biggest type is small has no title of its own; it is a
    # continuation slide, all body text.
    floor = max(sizes) * 0.6
    titled = [r for r in rows if r and r[0] >= floor]
    if not titled:
        return []

    common = Counter(r[0] for r in titled).most_common(1)[0][0]
    # A section divider is set noticeably larger than an ordinary slide title,
    # and a deck has more than one of them.
    bigger = sorted({s for s, n in Counter(r[0] for r in titled).items()
                     if s > common * 1.1 and n >= 2})
    section_size = bigger[0] if bigger else None

    def key(text):
        # "Register Transfer Notation" and "Register TransferNotation" are the
        # same slide title typed twice; compare without spacing or punctuation.
        return re.sub(r"[^a-z0-9]", "", text.lower())

    sections, current, used = [], None, set()
    for size, raw in titled:
        name = clean(raw)
        if not name or key(name) in used:
            continue
        used.add(key(name))
        if section_size and size >= section_size:
            current = {"heading": name, "items": []}
            sections.append(current)
        elif current is not None:
            if len(current["items"]) < MAX_ITEMS:
                current["items"].append(name)
        else:
            # Slides before the first divider, or a deck with no dividers.
            sections.append({"heading": name, "items": []})
    return sections[:MAX_SECTIONS]


def notes_by_module():
    """{module_id: [pdf paths]} for decks that cover a single module."""
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except Exception:
        sys.exit(f"Cannot read {MANIFEST}. Run import_syllabus_pdf.py first.")
    out = {}
    for entry in manifest:
        modules = entry.get("modules") or {}
        # A whole-syllabus PDF covers dozens of modules; a lecture deck covers
        # one. Only the deck can say anything about that module's structure.
        if len(modules) != 1:
            continue
        path = PDF_DIR / entry.get("file", "")
        if path.exists():
            out.setdefault(next(iter(modules)), []).append(path)
    return out


def main():
    found = {}
    for module_id, paths in sorted(notes_by_module().items()):
        sections = []
        for path in sorted(paths):
            try:
                sections += outline(pymupdf.open(path))
            except Exception as e:
                print(f"  {path.name}: skipped ({e})")
        # Two decks for one module can repeat a heading.
        seen, merged = set(), []
        for s in sections:
            flat = re.sub(r"[^a-z0-9]", "", s["heading"].lower())
            if flat in seen:
                continue
            seen.add(flat)
            merged.append(s)
        # A deck with no section dividers gives one flat list of slide titles,
        # which is no better than the syllabus and often worse. Keep only the
        # decks that really do carry two levels.
        merged = merged[:MAX_SECTIONS]
        depth = sum(len(s["items"]) for s in merged)
        if len(merged) >= 2 and depth >= 3:
            found[module_id] = merged
        elif merged:
            print(f"  {module_id:<18} skipped: its deck has no section slides")

    for module_id, sections in found.items():
        nested = sum(len(s["items"]) for s in sections)
        print(f"  {module_id:<18} {len(sections)} topics, {nested} subtopics")
        for s in sections[:3]:
            print(f"        {s['heading'][:46]:48} {s['items'][:3]}")
    print(f"\n{len(found)} module(s) have an outline from their notes")

    if "--write" not in sys.argv:
        print("Nothing written. Re-run with --write to save.")
        return 0
    OUT.write_text(json.dumps(found, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

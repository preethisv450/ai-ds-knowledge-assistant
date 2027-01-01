"""The concept graph, drawn as a mind map.

Nodes are concepts from data/concepts/concepts.csv, edges the relations in
relations.csv. The page turns the selected slice into one centre with branches
either side - programme to subjects to modules to concepts - and hands it to
the renderer in src/ui/assets/. The graph has no edge between two subjects, so
the side panel lists the concepts they share from the lecture notes instead
(src/data/cross_links.py).
"""
import json
import re
from pathlib import Path

import networkx as nx
import streamlit as st

from src.data.offered import hidden_codes
import streamlit.components.v1 as components

from src.data.concepts import load_concepts, load_relations
from src.data.cross_links import load_links, shared_concepts
from src.ui.pages.career_paths import show_career_paths

ROOT = Path(__file__).resolve().parents[3]
CONCEPTS_PATH = ROOT / "data" / "concepts" / "concepts.csv"
RELATIONS_PATH = ROOT / "data" / "concepts" / "relations.csv"
DESCRIPTIONS_PATH = ROOT / "data" / "concepts" / "descriptions.json"
MANIFEST_PATH = ROOT / "data" / "processed" / "documents.json"
PDF_DIR = ROOT / "data" / "pdfs"
LOCATIONS_CACHE = ROOT / "data" / "processed" / "concept_locations.json"

EVERYTHING = "All subjects"
ALL_MODULES = "All modules"
ALL_YEARS = "All years"

ASSETS = Path(__file__).resolve().parents[1] / "assets"
# Mirrored from mindmap.js so the legend beside the canvas shows the same
# colours the branches are drawn in under the default theme.
PALETTE = ["#4C6FBF", "#7C5CC4", "#1F9E8E", "#4F9A3F", "#D98324",
           "#D5635B", "#C4588E", "#B59413", "#3E8FA8", "#8A6BD1",
           "#2F8F5B", "#C06C3E"]


@st.cache_data(show_spinner=False)
def load_graph():
    """Return (bundle, problems). bundle is None when there is no concept data yet."""
    concepts, c_problems = load_concepts(CONCEPTS_PATH)
    relations, r_problems = load_relations(RELATIONS_PATH)
    if not concepts:
        return None, c_problems + r_problems

    graph = nx.DiGraph()
    ids = {c["concept_id"] for c in concepts}
    for c in concepts:
        graph.add_node(
            c["concept_id"],
            label=c["name"],
            module_id=c["module_id"] or "",
            subject_code=c["subject_code"] or "",
        )
    for r in relations:
        if r["source"] in ids and r["target"] in ids:
            graph.add_edge(r["source"], r["target"], relation=r["relation"], weight=r["weight"])

    return {"graph": graph}, c_problems + r_problems


def note_title(file):
    """"23DC4PCOPS_M1_Introduction_to_OS.pdf" as "M1 Introduction to OS"."""
    return Path(file).stem.split("_", 1)[-1].replace("_", " ")


@st.cache_data(show_spinner=False)
def load_shared():
    return load_links()


@st.cache_data(show_spinner=False)
def load_locations():
    """{concept_id: "File.pdf, page 12"} - where to read about each concept.

    Searches the indexed PDFs for the concept's exact wording, preferring the
    lecture notes for its module over the syllabus, which only lists the name.
    Falls back to the first page of the module when the phrase is not found
    verbatim. Cached to disk so the PDFs are read once, not once per session.
    """
    try:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        concepts, _ = load_concepts(CONCEPTS_PATH)
    except Exception:
        return {}
    if not concepts:
        return {}

    newest = max((f.stat().st_mtime for f in (CONCEPTS_PATH, MANIFEST_PATH) if f.exists()),
                 default=0)
    if LOCATIONS_CACHE.exists() and LOCATIONS_CACHE.stat().st_mtime >= newest:
        try:
            return json.loads(LOCATIONS_CACHE.read_text(encoding="utf-8"))
        except Exception:
            pass

    try:
        import pymupdf
    except Exception:
        return {}

    pages, by_module = {}, {}
    for entry in manifest:
        if entry.get("doc_type") != "syllabus":
            continue
        path = PDF_DIR / entry.get("file", "")
        if not path.exists():
            continue
        try:
            doc = pymupdf.open(path)
        except Exception:
            continue
        pages[entry["file"]] = [(n + 1, doc[n].get_text().lower()) for n in range(doc.page_count)]
        for mid in (entry.get("modules") or {}):
            by_module.setdefault(mid, []).append(entry["file"])

    found = {}
    for c in concepts:
        name = re.sub(r"\s+", " ", c["name"]).strip().lower()
        files = by_module.get(c["module_id"], [])
        # Notes first: the syllabus only lists the phrase, the notes explain it.
        ordered = sorted(files, key=lambda f: (len(pages.get(f, [])) < 60, f))
        where = None
        for f in ordered:
            for number, text in pages.get(f, []):
                if name and name in text:
                    where = f"{f}, page {number}"
                    break
            if where:
                break
        if not where:
            for f in ordered:
                entry = next((e for e in manifest if e.get("file") == f), None)
                span = (entry or {}).get("modules", {}).get(c["module_id"])
                if span:
                    where = f"{f}, from page {span[0]}"
                    break
        if where:
            found[c["concept_id"]] = where

    try:
        LOCATIONS_CACHE.write_text(json.dumps(found, indent=2, sort_keys=True) + "\n",
                                   encoding="utf-8")
    except Exception:
        pass
    return found


@st.cache_data(show_spinner=False)
def load_descriptions():
    """{concept_id: one or two sentences}. Optional; written by describe_concepts.py."""
    try:
        return json.loads(DESCRIPTIONS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


@st.cache_data(show_spinner=False)
def subject_years():
    """{'23DC3PCDBM': 'Year 2'} - which year each subject is taught in."""
    out = {}
    path = ROOT / "data" / "processed" / "curriculum.json"
    try:
        curriculum = json.loads(path.read_text())
    except Exception:
        return out
    for year in curriculum.get("years", []):
        for sem in year.get("semesters", []):
            for subject in sem.get("subjects", []):
                out[subject.get("code")] = year.get("year", "")
    return out


@st.cache_data(show_spinner=False)
def curriculum_names():
    """{'AI201': 'Artificial Intelligence'}, {'AI201-M1': 'Introduction to AI'}."""
    subjects, modules = {}, {}
    path = ROOT / "data" / "processed" / "curriculum.json"
    try:
        curriculum = json.loads(path.read_text())
    except Exception:
        return subjects, modules
    for year in curriculum.get("years", []):
        for sem in year.get("semesters", []):
            for subject in sem.get("subjects", []):
                subjects[subject.get("code")] = subject.get("name")
                for module in subject.get("modules", []):
                    modules[module.get("id")] = module.get("title")
    return subjects, modules


def _chains(graph, members):
    """Concepts of one module as parent/child trees, following prerequisites.

    An edge source -> target means "learn the source first", so the source is
    the parent. A concept reachable from several parents is attached to the
    first one that claims it: a mind map has one place for each idea, and the
    other links are still listed in the concept's card.
    """
    inside = set(members)

    def children(nid):
        # Only prerequisite edges nest. A related-to edge means two topics are
        # taught together, so making one the parent of the other would invent a
        # hierarchy the syllabus does not state.
        return [t for t in graph.successors(nid)
                if t in inside and graph.edges[nid, t].get("relation") == "prerequisite"]

    parents = {n: 0 for n in inside}
    for n in inside:
        for t in children(n):
            parents[t] += 1
    roots = [n for n in inside if parents[n] == 0]
    if not roots:                      # a cycle with no way in
        roots = [sorted(inside)[0]]

    seen = set()

    def grow(nid):
        seen.add(nid)
        node = {"id": nid, "label": graph.nodes[nid]["label"], "children": []}
        for child in sorted(children(nid), key=lambda n: graph.nodes[n]["label"]):
            if child not in seen:
                node["children"].append(grow(child))
        return node

    tops = [grow(r) for r in sorted(roots, key=lambda n: graph.nodes[n]["label"])]
    # Anything left sat inside a cycle. Hang it off the first root rather than
    # dropping it, so no concept vanishes from the map.
    for nid in sorted(inside - seen):
        tops[0]["children"].append(grow(nid))
    return tops


def _group(graph, key):
    out = {}
    for node, data in graph.nodes(data=True):
        out.setdefault(data.get(key) or "", []).append(node)
    return out


def build_tree(graph, subject_names, module_names, chosen, module_choice, centre="AI & DS"):
    """One centre with branches - never one flat level.

    All subjects  centre = the programme, branches = subjects, then modules.
    One subject   centre = the subject,   branches = its modules.
    One module    centre = the module,    branches = its opening concepts.
    """
    def as_module(mid, members):
        return {"id": "mod:" + mid,
                "label": module_names.get(mid, mid) or "Module",
                "children": _chains(graph, members)}

    if chosen == EVERYTHING:
        branches = []
        for code, members in sorted(_group(graph, "subject_code").items()):
            modules = _group(graph.subgraph(members), "module_id")
            branches.append({
                "id": "sub:" + code,
                "label": subject_names.get(code, code) or code,
                "children": [as_module(m, ns) for m, ns in sorted(modules.items())],
            })
        return {"id": "centre", "label": centre, "children": branches}

    if module_choice in (None, ALL_MODULES):
        modules = _group(graph, "module_id")
        return {"id": "centre",
                "label": subject_names.get(chosen, chosen) or chosen,
                "children": [as_module(m, ns) for m, ns in sorted(modules.items())]}

    tops = _chains(graph, list(graph.nodes))
    # A module with one opening concept would put every branch on one side of a
    # module-titled centre. That concept is what the rest of the unit follows
    # from, so it is the centre, and its concepts spread both ways around it.
    if len(tops) == 1:
        return tops[0]
    return {"id": "centre",
            "label": module_names.get(module_choice, module_choice) or "Module",
            "children": tops}


def branch_labels(tree):
    """(label, colour) per branch off the centre, for the legend panel."""
    return [(child["label"], PALETTE[i % len(PALETTE)])
            for i, child in enumerate(tree.get("children", []))]


def build_html(graph, tree, subject_names, module_names, descriptions, locations):
    """The mind map page: SVG canvas, toolbar, and the concept card."""
    detail = {}
    for node, data in graph.nodes(data=True):
        needs = [graph.nodes[s]["label"] for s, _, d in graph.in_edges(node, data=True)
                 if d.get("relation") == "prerequisite"]
        leads = [graph.nodes[t]["label"] for _, t, d in graph.out_edges(node, data=True)
                 if d.get("relation") == "prerequisite"]
        module = module_names.get(data["module_id"], data["module_id"])
        subject = subject_names.get(data["subject_code"], data["subject_code"])
        written = descriptions.get(node)
        if isinstance(written, dict):          # an older descriptions.json
            written = written.get("what", "")
        detail[node] = {
            "name": data["label"],
            "where": f"{module} \u00b7 {subject}" if module else subject,
            "what": written or _fallback_description(data["label"], module, subject),
            "find": ("Read it in " + locations[node]) if node in locations else "",
            "needs": needs,
            "leads": leads,
        }

    page = (ASSETS / "mindmap.html").read_text(encoding="utf-8")
    engine = (ASSETS / "mindmap.js").read_text(encoding="utf-8")
    # The payload sits inside a <script>; a stray "</" in a label would end it.
    payload = json.dumps({"tree": tree, "detail": detail}).replace("</", "<\\/")
    return page.replace("/*ENGINE*/", engine).replace("/*DATA*/", payload)


def _fallback_description(name, module, subject):
    """All we can say truthfully with no written description on file.

    The syllabus lists topic names and defines none of them, so anything beyond
    this would be invented. Run scripts/describe_concepts.py to replace it.
    """
    where = f"a topic in {module}" if module else "a syllabus topic"
    if subject:
        where += f", part of {subject}"
    return (f"{name} is {where}. No written explanation has been added for it yet "
            "\u2014 run scripts/describe_concepts.py to fill these in.")


def _listed(names, limit=3):
    names = list(names)
    if len(names) <= limit:
        return ", ".join(names)
    return ", ".join(names[:limit]) + f" and {len(names) - limit} more"


def show_knowledge_network():
    bundle, problems = load_graph()

    if not bundle:
        st.info(
            "The knowledge graph needs data/concepts/concepts.csv and relations.csv. "
            "Run `python scripts/extract_concepts.py` for candidate concepts, curate them, "
            "then `python scripts/check_concepts.py` to validate."
        )
        if problems:
            with st.expander("Details"):
                for p in problems:
                    st.caption(p)
        return

    st.session_state["network_bundle"] = bundle
    graph = bundle["graph"]

    # Drop concepts from first-year courses belonging to other branches, so the
    # Year/Subject boxes here match the Notes page (see src/data/offered.py).
    hidden = hidden_codes()
    if hidden:
        keep = [n for n, d in graph.nodes(data=True) if d["subject_code"] not in hidden]
        if len(keep) != graph.number_of_nodes():
            graph = graph.subgraph(keep).copy()

    subject_names, module_names = curriculum_names()

    years = subject_years()
    on_offer = {d["subject_code"] for _, d in graph.nodes(data=True) if d["subject_code"]}
    year_options = [ALL_YEARS] + sorted({years.get(c) for c in on_offer if years.get(c)})

    # Three boxes, narrowing left to right: a year, then one of its subjects,
    # then one of that subject's modules. Fifty subjects in a single list is
    # not something anyone can search by eye.
    year_col, subject_col, module_col = st.columns([1, 2, 2])
    with year_col:
        year = st.selectbox("Year", year_options, key="network_year")

    if year != ALL_YEARS:
        keep = [n for n, d in graph.nodes(data=True) if years.get(d["subject_code"]) == year]
        graph = graph.subgraph(keep).copy()

    codes = sorted({d["subject_code"] for _, d in graph.nodes(data=True) if d["subject_code"]})
    options = codes + [EVERYTHING]
    picked_elsewhere = (st.session_state.get("selection") or {}).get("subject_code")
    default = options.index(picked_elsewhere) if picked_elsewhere in options else 0

    with subject_col:
        chosen = st.selectbox(
            "Subject",
            options,
            index=default,
            format_func=lambda c: EVERYTHING if c == EVERYTHING else f"{subject_names.get(c, c)} ({c})",
            key=f"network_subject|{year}",
        )

    right = module_col
    module_choice = ALL_MODULES
    if chosen != EVERYTHING:
        keep = [n for n, d in graph.nodes(data=True) if d["subject_code"] == chosen]
        graph = graph.subgraph(keep).copy()

        in_subject = sorted({d["module_id"] for _, d in graph.nodes(data=True) if d["module_id"]})
        module_options = [ALL_MODULES] + in_subject
        wanted = (st.session_state.get("selection") or {}).get("module_id")
        with right:
            module_choice = st.selectbox(
                "Module",
                module_options,
                index=module_options.index(wanted) if wanted in module_options else 0,
                format_func=lambda m: ALL_MODULES if m == ALL_MODULES else module_names.get(m, m),
                key=f"network_module|{chosen}",
            )
        if module_choice != ALL_MODULES:
            keep = [n for n, d in graph.nodes(data=True) if d["module_id"] == module_choice]
            graph = graph.subgraph(keep).copy()

    if graph.number_of_nodes() == 0:
        st.info("No concepts recorded for this subject yet.")
        st.session_state["network_legend"] = []
        st.session_state["network_table"] = []
        st.session_state["network_shared"] = {}
        return

    tree = build_tree(graph, subject_names, module_names, chosen, module_choice,
                      centre=(year if year != ALL_YEARS else "AI & DS"))
    st.session_state["network_legend"] = branch_labels(tree)

    # D15: what the side panels show. The table ranks what is on screen by how
    # many links each concept has.
    ranked = sorted(graph.degree, key=lambda kv: (-kv[1], graph.nodes[kv[0]]["label"]))
    st.session_state["network_table"] = [
        (graph.nodes[n]["label"], d) for n, d in ranked[:8]
    ]

    one_subject = chosen != EVERYTHING
    borrowed, lent = shared_concepts(
        load_shared(),
        subject=chosen if one_subject else None,
        module=None if module_choice == ALL_MODULES else module_choice,
        hidden=hidden,
    )

    def rows(links, other):
        return [{
            "concept": x["concept"],
            "subject": subject_names.get(x[other], x[other]),
            "source": f"{note_title(x['first_file'])}, page {x['first_page']}",
            "pages": x["pages"],
        } for x in links[:5]]

    st.session_state["network_shared"] = {
        "one_subject": one_subject,
        "borrowed": rows(borrowed, "home_subject"),
        "lent": rows(lent, "used_subject"),
    }

    components.html(
        build_html(graph, tree, subject_names, module_names,
                   load_descriptions(), load_locations()),
        height=720, scrolling=False,
    )
    st.caption(
        f"{graph.number_of_nodes()} concepts \u00b7 branches run outwards from what to "
        "learn first \u00b7 click a concept to read it"
    )

    st.divider()
    show_career_paths()

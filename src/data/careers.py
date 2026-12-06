"""Career paths: which subjects a student needs for a given profession, and in what order.

Two editable data files drive this, and both are checked against the curriculum:

    data/careers/careers.json              professions -> the subjects they need
    data/careers/subject_prerequisites.csv which subject must come before which

The subjects and modules themselves come from data/processed/curriculum.json, so the
syllabus stays the single source of truth.
"""
import csv
import json
from pathlib import Path

import networkx as nx

ROOT = Path(__file__).resolve().parents[2]

CAREERS_PATH = ROOT / "data" / "careers" / "careers.json"
PREREQ_PATH = ROOT / "data" / "careers" / "subject_prerequisites.csv"
CURRICULUM_PATH = ROOT / "data" / "processed" / "curriculum.json"


def iter_subjects(curriculum):
    """Yield (year, semester, subject) for every subject in the curriculum tree."""
    for year in curriculum.get("years", []):
        for sem in year.get("semesters", []):
            for subject in sem.get("subjects", []):
                yield year.get("year"), sem.get("semester"), subject


def load_curriculum(path=CURRICULUM_PATH):
    return json.loads(Path(path).read_text())


def load_careers(path=CAREERS_PATH):
    """Returns ([career dicts], [problems])."""
    path = Path(path)
    if not path.exists():
        return [], [f"{path} not found"]
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        return [], [f"{path.name} is not valid JSON: {e}"]
    careers, problems, seen = [], [], set()
    for i, c in enumerate(data.get("careers", []), start=1):
        cid = (c.get("id") or "").strip()
        name = (c.get("name") or "").strip()
        if not cid or not name:
            problems.append(f"career #{i}: needs both an id and a name")
            continue
        if cid in seen:
            problems.append(f"career id {cid!r} is used twice")
            continue
        seen.add(cid)
        careers.append({
            "id": cid,
            "name": name,
            "summary": (c.get("summary") or "").strip(),
            "titles": list(c.get("titles") or []),
            "core": [s.strip().upper() for s in c.get("core") or []],
            "supporting": [s.strip().upper() for s in c.get("supporting") or []],
            "focus_modules": dict(c.get("focus_modules") or {}),
            "beyond_syllabus": list(c.get("beyond_syllabus") or []),
        })
    if not careers:
        problems.append("no careers defined")
    return careers, problems


def load_prerequisites(path=PREREQ_PATH):
    """Returns ([{from, to, reason}], [problems])."""
    path = Path(path)
    if not path.exists():
        return [], [f"{path} not found"]
    rows, problems, seen = [], [], set()
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in ("from_code", "to_code") if c not in (reader.fieldnames or [])]
        if missing:
            return [], [f"{path.name}: missing column(s) {', '.join(missing)}"]
        for n, r in enumerate(reader, start=2):
            a = (r.get("from_code") or "").strip().upper()
            b = (r.get("to_code") or "").strip().upper()
            if not a and not b:
                continue
            if not a or not b:
                problems.append(f"line {n}: a prerequisite needs both from_code and to_code")
                continue
            if a == b:
                problems.append(f"line {n}: {a} cannot be its own prerequisite")
                continue
            if (a, b) in seen:
                problems.append(f"line {n}: {a} -> {b} is listed twice")
                continue
            seen.add((a, b))
            rows.append({"from": a, "to": b, "reason": (r.get("reason") or "").strip()})
    return rows, problems


def subject_index(curriculum):
    """code -> {code, name, year, semester, semester_no, modules:[{id,title}], order}."""
    index, order = {}, 0
    for year, semester, subject in iter_subjects(curriculum):
        code = (subject.get("code") or "").upper()
        if not code:
            continue
        order += 1
        digits = "".join(ch for ch in str(semester) if ch.isdigit())
        index[code] = {
            "code": code,
            "name": subject.get("name", ""),
            "year": year,
            "semester": semester,
            "semester_no": int(digits) if digits else None,
            "modules": [{"id": (m.get("id") or "").upper(), "title": m.get("title", "")}
                        for m in subject.get("modules", [])],
            "order": order,
        }
    return index


def build_graph(curriculum, prerequisites):
    """A directed graph of subjects; an edge a -> b means a must be learned before b."""
    index = subject_index(curriculum)
    g = nx.DiGraph()
    for code, info in index.items():
        g.add_node(code, **info)
    for p in prerequisites:
        if p["from"] in index and p["to"] in index:
            g.add_edge(p["from"], p["to"], reason=p["reason"])
    return g


def validate(careers, prerequisites, curriculum):
    """Everything the two files can get wrong, checked against the curriculum."""
    index = subject_index(curriculum)
    problems = []
    module_ids = {m["id"] for info in index.values() for m in info["modules"]}

    for p in prerequisites:
        for end in ("from", "to"):
            if p[end] not in index:
                problems.append(f"prerequisite {p['from']} -> {p['to']}: {p[end]} is not in curriculum.json")

    g = build_graph(curriculum, prerequisites)
    for cycle in nx.simple_cycles(g):
        problems.append("these subjects require each other in a loop: " + " -> ".join(cycle + [cycle[0]]))

    for c in careers:
        if not c["core"]:
            problems.append(f"{c['name']}: no core subjects listed")
        for code in c["core"] + c["supporting"]:
            if code not in index:
                problems.append(f"{c['name']}: subject {code} is not in curriculum.json")
        overlap = set(c["core"]) & set(c["supporting"])
        if overlap:
            problems.append(f"{c['name']}: {', '.join(sorted(overlap))} listed as both core and supporting")
        for mid in c["focus_modules"]:
            if mid.upper() not in module_ids:
                problems.append(f"{c['name']}: focus module {mid} is not in curriculum.json")
    return problems


def required_subjects(career, graph):
    """Core subjects plus everything they depend on, directly or indirectly."""
    needed = set()
    for code in career["core"]:
        if code in graph:
            needed.add(code)
            needed |= nx.ancestors(graph, code)
    return needed


def learning_path(career, curriculum, prerequisites):
    """The subjects this career needs, grouped into stages you can take in order."""
    graph = build_graph(curriculum, prerequisites)
    index = subject_index(curriculum)
    needed = required_subjects(career, graph)
    if not needed:
        return [], graph

    sub = graph.subgraph(needed)
    stages = []
    for generation in nx.topological_generations(sub):
        stage = sorted(generation, key=lambda c: index[c]["order"])
        stages.append([dict(index[c], is_core=c in career["core"]) for c in stage])
    return stages, graph


def unlocks(code, graph):
    """Which subjects this one opens up, directly."""
    return sorted(graph.successors(code)) if code in graph else []


def blocked_by(code, graph):
    """Which subjects must come first, directly."""
    return sorted(graph.predecessors(code)) if code in graph else []


def progress(stages, current_semester_no):
    """Mark each subject done / current / upcoming against the semester the student is in."""
    if current_semester_no is None:
        return stages
    out = []
    for stage in stages:
        marked = []
        for s in stage:
            n = s.get("semester_no")
            state = "upcoming"
            if n is not None:
                state = "done" if n < current_semester_no else ("current" if n == current_semester_no else "upcoming")
            marked.append(dict(s, state=state))
        out.append(marked)
    return out


def next_up(stages):
    """The subjects to start on now: everything current, else the earliest upcoming stage."""
    current = [s for stage in stages for s in stage if s.get("state") == "current"]
    if current:
        return current
    for stage in stages:
        upcoming = [s for s in stage if s.get("state") == "upcoming"]
        if upcoming:
            return upcoming
    return []


def to_dot(career, stages, graph, highlight=None):
    """A Graphviz drawing of this career's path, for st.graphviz_chart."""
    in_path = {s["code"] for stage in stages for s in stage}
    core = set(career["core"])
    lines = ["digraph path {", '  rankdir=LR;', '  bgcolor="transparent";',
             '  node [shape=box style="rounded,filled" fontname="Helvetica" fontsize=10 '
             'color="#CBD5E1" penwidth=1];',
             '  edge [color="#94A3B8" arrowsize=0.7];']
    for stage in stages:
        for s in stage:
            code = s["code"]
            fill = "#E0E7FF" if code in core else "#F1F5F9"
            if s.get("state") == "done":
                fill = "#DCFCE7"
            if highlight and code == highlight:
                fill = "#FDE68A"
            label = f'{code}\\n{s["name"]}'
            lines.append(f'  "{code}" [label="{label}" fillcolor="{fill}"];')
    for a, b in graph.edges():
        if a in in_path and b in in_path:
            lines.append(f'  "{a}" -> "{b}";')
    lines.append("}")
    return "\n".join(lines)


def careers_for_subject(code, careers):
    """Which professions use this subject."""
    code = (code or "").upper()
    return [c for c in careers if code in c["core"] or code in c["supporting"]]

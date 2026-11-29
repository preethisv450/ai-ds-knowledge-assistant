"""Seed concepts.csv and relations.csv from the headings in curriculum.json.

A syllabus unit reads "Heading: item, item, item. Next Heading: ...", so each
unit already has two levels in it. The importer records them as `sections`, and
this turns them into concepts: a heading becomes a topic, the phrases under it
become its subtopics, and the units of a subject are chained in syllabus order.

The result is a starting graph grounded in the real syllabus, meant to be
corrected by hand and checked by a teacher, not a finished claim about the
curriculum.

    python scripts/concepts_from_curriculum.py            preview
    python scripts/concepts_from_curriculum.py --write    save the two CSV files
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data.schema import iter_subjects

ROOT = Path(__file__).resolve().parents[1]
CURRICULUM = ROOT / "data" / "processed" / "curriculum.json"
NOTE_OUTLINES = ROOT / "data" / "processed" / "note_outlines.json"
CONCEPTS = ROOT / "data" / "concepts" / "concepts.csv"
RELATIONS = ROOT / "data" / "concepts" / "relations.csv"

MAX_TOPICS = 6          # headings kept per module
MAX_SUBTOPICS = 5       # subtopics kept under each heading

# Headings and filler that are not concepts in their own right.
FILLER = {
    "introduction", "an example", "overview", "background", "definitions",
    "definition", "general", "basic concept", "basic concepts", "basics",
    "some fundamental concepts", "unit", "module", "course content", "etc",
    "operations", "concepts", "topics", "contents",
}
# Lines that leak in from the page footer or the prescribed-textbook table.
NOISE = re.compile(
    r"prescribed text|book title|publisher|edition|college of engineering|b\.m\.s"
    r"|course title|course code|contact hours|total credits|l-t-p|semester [ivx]+"
    r"|^\d+\s*hours|^\d-\d-\d", re.I)
# A fragment starting with one of these is the tail of the previous phrase.
LEAD = re.compile(r"^(and|or|when|its|the|a|an)\b", re.I)


def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-{2,}", "-", s)[:48]


def usable(name, limit_words=8, min_words=2):
    """The phrase, if it reads like a concept name; otherwise "".

    Headings may be a single word - SQL, Normalization - but a one-word item
    inside a list is nearly always a fragment, so items need two.
    """
    name = re.sub(r"\s{2,}", " ", name or "").strip(" ,.;:-–")
    words = name.split()
    if not (min_words <= len(words) <= limit_words):
        return ""
    if len(words) == 1 and len(name) < 3:
        return ""
    if not words[0][:1].isalpha():
        return ""
    if name.lower() in FILLER or NOISE.search(name) or LEAD.match(name):
        return ""
    return name


def main():
    curriculum = json.loads(CURRICULUM.read_text(encoding="utf-8"))
    # Where a lecture deck carries its own section structure, it beats the
    # syllabus: the syllabus lists topics, the deck shows how they are taught.
    try:
        outlines = json.loads(NOTE_OUTLINES.read_text(encoding="utf-8"))
    except Exception:
        outlines = {}
    concepts, relations, seen = [], [], set()

    def add(name, code, module_id):
        cid = slug(f"{code}-{name}")
        if cid in seen:
            return None
        seen.add(cid)
        concepts.append({"concept_id": cid, "name": name, "subject_code": code,
                         "module_id": module_id, "aliases": ""})
        return cid

    for _, _, subject in iter_subjects(curriculum):
        code = subject["code"]
        previous_lead = None
        for module in subject.get("modules", []):
            mid = module["id"]
            title = (module.get("title") or "").strip().lower()
            tops = []

            sections = outlines.get(mid) or module.get("sections", []) or []
            for section in sections[:MAX_TOPICS]:
                head = usable(section.get("heading", ""), min_words=1)
                # A heading that repeats the module's own title would add a
                # node duplicating its parent, so its subtopics attach directly.
                parent = None
                if head and head.lower() != title:
                    parent = add(head, code, mid)
                    if parent:
                        tops.append(parent)
                kept = 0
                for item in section.get("items", []) or []:
                    name = usable(item, limit_words=9)
                    if not name or name.lower() == title:
                        continue
                    cid = add(name, code, mid)
                    if not cid:
                        continue
                    if parent:
                        relations.append({
                            "source": parent, "target": cid, "relation": "prerequisite",
                            "weight": 2, "note": f"subtopic of {head}"})
                    else:
                        tops.append(cid)
                    kept += 1
                    if kept >= MAX_SUBTOPICS:
                        break

            if not tops:
                fallback = usable(module.get("title", "")) or module.get("title", mid)
                cid = add(fallback, code, mid)
                if cid:
                    tops.append(cid)
            if not tops:
                continue

            # The unit's topics are taught together. This is a related-to star,
            # not a prerequisite chain: it keeps them connected in the graph
            # without claiming an order the syllabus does not state, and the
            # mind map ignores it so they stay siblings rather than a queue.
            for other in tops[1:]:
                relations.append({
                    "source": tops[0], "target": other, "relation": "related-to",
                    "weight": 1, "note": f"taught together in {mid}"})

            # Units run in syllabus order: the previous unit leads into this one.
            if previous_lead:
                relations.append({
                    "source": previous_lead, "target": tops[0], "relation": "prerequisite",
                    "weight": 3, "note": f"unit order in {code}"})
            previous_lead = tops[0]

    print(f"{len(concepts)} concepts, {len(relations)} relations, "
          f"{len({c['subject_code'] for c in concepts})} subjects, "
          f"{len({c['module_id'] for c in concepts})} modules")
    for c in concepts[:6]:
        print(f"  {c['module_id']:<18} {c['name']}")
    if "--write" not in sys.argv:
        print("\nNothing written. Re-run with --write to save.")
        return 0

    with open(CONCEPTS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["concept_id", "name", "subject_code", "module_id", "aliases"])
        w.writeheader()
        w.writerows(concepts)
    with open(RELATIONS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["source", "target", "relation", "weight", "note"])
        w.writeheader()
        w.writerows(relations)
    print(f"\nWrote {CONCEPTS}\nWrote {RELATIONS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Seed concepts.csv and relations.csv from the topics in curriculum.json.

Each unit's topic list becomes a few concepts, and the syllabus order becomes
the prerequisite edges: within a unit the first topic leads to the others, and
each unit leads into the next. The result is a starting graph grounded in the
real syllabus, meant to be corrected by hand and checked by a teacher, not a
finished claim about the curriculum.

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
CONCEPTS = ROOT / "data" / "concepts" / "concepts.csv"
RELATIONS = ROOT / "data" / "concepts" / "relations.csv"
PER_MODULE = 10
# Headings and filler that are not concepts in their own right.
FILLER = {
    "introduction", "an example", "overview", "background", "definitions",
    "definition", "general", "basic concept", "basic concepts", "basics",
    "some fundamental concepts", "unit", "course content", "etc",
    "operations", "concepts",
}
# Lines that leak in from the page footer or the prescribed-textbook table.
NOISE = re.compile(
    r"prescribed text|book title|publisher|edition|college of engineering|b\.m\.s"
    r"|course title|course code|contact hours|total credits|l-t-p|semester [ivx]+"
    r"|^\d+\s*hours|^\d-\d-\d", re.I)
# A fragment that starts with one of these is the tail of the previous phrase.
LEAD = re.compile(r"^(and|or|when|its|the|a|an)\b", re.I)


def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-{2,}", "-", s)[:48]


def pick(topics, module_title=""):
    """The topic phrases that read like concept names."""
    out = []
    title_key = (module_title or "").strip().lower()
    for t in topics or []:
        t = re.sub(r"\s{2,}", " ", t).strip(" ,.;:-–")
        key = t.lower()
        words = t.split()
        if not (2 <= len(words) <= 7):
            continue
        if not words[0][:1].isalpha():
            continue
        # The first topic of a unit repeats the unit heading; it is already the
        # module, so it would add a node that duplicates the module itself.
        if key in FILLER or key == title_key:
            continue
        if NOISE.search(t) or LEAD.match(t):
            continue
        if any(key == o.lower() for o in out):
            continue
        out.append(t)
        if len(out) >= PER_MODULE:
            break
    return out


def main():
    curriculum = json.loads(CURRICULUM.read_text(encoding="utf-8"))
    concepts, relations, seen = [], [], set()

    for _, _, subject in iter_subjects(curriculum):
        code = subject["code"]
        previous_lead = None
        for module in subject.get("modules", []):
            names = pick(module.get("topics"), module.get("title", ""))
            if not names:
                names = [module.get("title", module["id"])]
            ids = []
            for name in names:
                cid = slug(f"{code}-{name}")
                if cid in seen:
                    continue
                seen.add(cid)
                ids.append(cid)
                concepts.append({
                    "concept_id": cid, "name": name, "subject_code": code,
                    "module_id": module["id"], "aliases": "",
                })
            if not ids:
                continue
            lead = ids[0]
            for other in ids[1:]:
                relations.append({
                    "source": lead, "target": other, "relation": "prerequisite",
                    "weight": 2, "note": f"taught together in {module['id']}",
                })
            if previous_lead:
                relations.append({
                    "source": previous_lead, "target": lead, "relation": "prerequisite",
                    "weight": 3, "note": f"unit order in {code}",
                })
            previous_lead = lead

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

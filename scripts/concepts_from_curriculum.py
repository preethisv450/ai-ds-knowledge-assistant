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
PER_MODULE = 3
STOP = {"introduction", "overview", "basics", "general", "unit", "course content", "etc"}


def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-{2,}", "-", s)[:48]


def pick(topics):
    """The topic phrases that read like concept names."""
    out = []
    for t in topics or []:
        t = re.sub(r"\s{2,}", " ", t).strip(" ,.;:-–")
        words = t.split()
        if not (2 <= len(words) <= 5):
            continue
        if not words[0][:1].isalpha() or t.lower() in STOP:
            continue
        if any(t.lower() == o.lower() for o in out):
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
            names = pick(module.get("topics"))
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

"""Write a definition for each concept, shown when you click it in the Knowledge Network.

The syllabus lists topic names but never defines them, so without this the page
can only say where a concept sits. This asks Gemini to define each one and saves
the results to

  data/concepts/descriptions.json      {concept_id: "the definition"}

One request per module (about 52 in total), not one per concept, so it is cheap.
The file is written after every module, so an interrupted run loses nothing and
re-running it only fills in what is still missing.

    python scripts/describe_concepts.py --dry-run     print what would be asked
    python scripts/describe_concepts.py --limit 3     do three modules, then stop
    python scripts/describe_concepts.py               do the rest
    python scripts/describe_concepts.py --redo        rewrite ones already done
"""
import json
import sys
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.backend.gemini_client import GeminiError, generate_json
from src.data.concepts import load_concepts

ROOT = Path(__file__).resolve().parents[1]
CONCEPTS_PATH = ROOT / "data" / "concepts" / "concepts.csv"
CURRICULUM = ROOT / "data" / "processed" / "curriculum.json"
OUT = ROOT / "data" / "concepts" / "descriptions.json"

SYSTEM = (
    "You define university syllabus topics for a second-year engineering student "
    "who has not studied the topic yet. For each topic write four or five "
    "sentences, 70 to 110 words: what the thing IS in plain words, how it works "
    "or what it is made of, its main kinds or parts if it has any, and one "
    "concrete example or real use. Write a definition someone could revise from. "
    "Never restate the topic name as its own definition, never write 'this topic "
    "covers', 'is an important concept' or 'plays a key role', and do not mention "
    "the module, the syllabus, or the other topics in the list. No markdown.\n"
    "Return ONLY a JSON object mapping each given topic name to its definition "
    "string, with no other text."
)


def names_from_curriculum():
    subjects, modules = {}, {}
    try:
        curriculum = json.loads(CURRICULUM.read_text(encoding="utf-8"))
    except Exception:
        return subjects, modules
    for year in curriculum.get("years", []):
        for sem in year.get("semesters", []):
            for subject in sem.get("subjects", []):
                subjects[subject.get("code")] = subject.get("name")
                for module in subject.get("modules", []):
                    modules[module.get("id")] = module.get("title")
    return subjects, modules


def group_by_module(concepts):
    groups = OrderedDict()
    for c in concepts:
        groups.setdefault(c["module_id"] or "", []).append(c)
    return groups


def _indent(text, pad="      "):
    return "\n".join(pad + line for line in text.splitlines())


def prompt_for(module_title, subject_name, concepts):
    listing = "\n".join(f"- {c['name']}" for c in concepts)
    return (
        f"Subject: {subject_name}\nModule: {module_title}\n\n"
        f"Define each of these topics:\n{listing}\n\n"
        "JSON object, keys exactly the topic names as written above, each value "
        "the definition string:"
    )


def ask(module_title, subject_name, concepts):
    return generate_json(prompt_for(module_title, subject_name, concepts), system=SYSTEM)


def main():
    argv = sys.argv[1:]
    dry = "--dry-run" in argv
    redo = "--redo" in argv
    limit = None
    if "--limit" in argv:
        limit = int(argv[argv.index("--limit") + 1])

    concepts, problems = load_concepts(CONCEPTS_PATH)
    if not concepts:
        sys.exit("No concepts found. Run scripts/concepts_from_curriculum.py first.\n"
                 + "\n".join(problems))

    done = {}
    if OUT.exists() and not redo:
        done = json.loads(OUT.read_text(encoding="utf-8"))
        # Earlier versions stored {"what": ..., "connects": ...}; keep the definition.
        done = {k: (v.get("what", "") if isinstance(v, dict) else v) for k, v in done.items()}
        done = {k: v for k, v in done.items() if v}

    subject_names, module_names = names_from_curriculum()
    groups = group_by_module(concepts)
    todo = [(mid, cs) for mid, cs in groups.items()
            if any(c["concept_id"] not in done for c in cs)]
    print(f"{len(concepts)} concepts in {len(groups)} modules; "
          f"{len(done)} already defined; {len(todo)} modules to do")

    if limit is not None:
        todo = todo[:limit]

    failures = 0
    for n, (mid, cs) in enumerate(todo, start=1):
        module_title = module_names.get(mid, mid or "this module")
        subject_name = subject_names.get(cs[0]["subject_code"], cs[0]["subject_code"])
        wanted = [c for c in cs if redo or c["concept_id"] not in done]
        print(f"[{n}/{len(todo)}] {mid or '(no module)'}  {len(wanted)} concepts")

        if dry:
            print(_indent(prompt_for(module_title, subject_name, wanted)))
            continue

        try:
            answer = ask(module_title, subject_name, wanted)
        except GeminiError as e:
            failures += 1
            print(f"      skipped: {e}")
            if e.kind == "quota":
                print("      quota reached -- run this again later to continue")
                break
            continue
        except ValueError as e:
            failures += 1
            print(f"      skipped: model did not return valid JSON ({e})")
            continue

        if not isinstance(answer, dict):
            failures += 1
            print("      skipped: expected a JSON object")
            continue

        # Match by name, case-insensitively, so small differences do not lose a concept.
        lowered = {str(k).strip().lower(): v for k, v in answer.items()}
        added = 0
        for c in wanted:
            value = lowered.get(c["name"].strip().lower())
            if isinstance(value, dict):          # tolerate an object with a text field
                value = value.get("what") or value.get("definition") or ""
            if not isinstance(value, str) or not value.strip():
                continue
            done[c["concept_id"]] = " ".join(value.split())
            added += 1
        print(f"      wrote {added}")
        OUT.write_text(json.dumps(done, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    if dry:
        print("\nDry run. Nothing written.")
        return 0
    print(f"\n{len(done)} definitions in {OUT}")
    if failures:
        print(f"{failures} module(s) were skipped; run the command again to retry them")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

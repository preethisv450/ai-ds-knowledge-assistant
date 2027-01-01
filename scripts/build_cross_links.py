"""Find concepts that one subject's syllabus lists and another's notes use.

Reads curriculum.json and the lecture notes in data/pdfs, and writes
data/processed/cross_subject_links.csv for the Knowledge Network page.

Some matches are only matching words ("one variable" in a grammar is not
calculus). List those in data/concepts/cross_link_rejects.csv and run this
again. Run it again too when notes or the syllabus change.

    python scripts/build_cross_links.py
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data.cross_links import LINKS_HEADER, LINKS_PATH, find_links, load_rejects
from src.data.schema import iter_subjects

ROOT = Path(__file__).resolve().parents[1]
NOTE_NAME = re.compile(r"^([A-Z0-9]+)_(M\d+)_")


def main():
    import pymupdf

    curriculum = json.loads((ROOT / "data" / "processed" / "curriculum.json").read_text(encoding="utf-8"))
    notes = {}
    for path in sorted((ROOT / "data" / "pdfs").glob("*.pdf")):
        named = NOTE_NAME.match(path.name)
        if named:
            with pymupdf.open(path) as doc:
                notes[(f"{named[1]}-{named[2]}", path.name)] = [page.get_text() for page in doc]
    if not notes:
        print("No lecture notes found in data/pdfs.")
        return 1

    rejects = load_rejects()
    links = find_links([s for _, _, s in iter_subjects(curriculum)], notes, rejects)
    with open(LINKS_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LINKS_HEADER)
        writer.writeheader()
        writer.writerows(links)

    pairs = {(x["phrase"], x["used_subject"]) for x in links}
    arcs = {(x["home_subject"], x["used_subject"]) for x in links}
    print(f"Notes read      : {len(notes)}")
    print(f"Shared concepts : {len(pairs)} ({len(rejects)} rejected by hand)")
    print(f"Subject links   : {len(arcs)}")
    print(f"Saved {LINKS_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Which first-year subjects the AI & DS programme actually offers.

The first-year syllabus PDF is published once for the whole college, so it
carries 37 subjects and most of them belong to other branches. The two lists in
data/processed/first_year_cycles.json name the ones an AI & DS student really
takes; everything else in that year is somebody else's course and should not
appear anywhere in the app. Later years come from the AI & DS syllabus alone,
so nothing there is ever hidden.

Without the cycles file this module hides nothing, which is how the app
behaved before the file existed.
"""

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CURRICULUM_PATH = ROOT / "data" / "processed" / "curriculum.json"
CYCLES_PATH = ROOT / "data" / "processed" / "first_year_cycles.json"
FIRST_YEAR = "Year 1"


def _read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


@lru_cache(maxsize=1)
def hidden_codes():
    """Subject codes to leave out of every page, as a frozenset."""
    cycles = _read(CYCLES_PATH)
    curriculum = _read(CURRICULUM_PATH)
    if not isinstance(cycles, dict) or not isinstance(curriculum, dict):
        return frozenset()

    taken = {code for codes in cycles.values() for code in codes}
    out = set()
    for year in curriculum.get("years", []):
        if year.get("year") != FIRST_YEAR:
            continue
        for sem in year.get("semesters", []):
            for subject in sem.get("subjects", []):
                code = subject.get("code")
                if code and code not in taken:
                    out.add(code)
    return frozenset(out)


def is_offered(code):
    """False for a first-year subject that belongs to another branch."""
    return code not in hidden_codes()

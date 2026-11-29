"""Build curriculum.json and the document manifest from a real syllabus PDF.

Reads a BMS-style syllabus where each course page carries a Course Title and a
Course Code, and splits each course into modules however that syllabus marks
them - a numbered Unit / No. / Topics table, or Module-1 headings. Writes:

  data/processed/curriculum.json   year -> semester -> subject -> module
  data/processed/documents.json    manifest entry with page ranges per module

Several PDFs make one curriculum: each run merges its courses into what is
already there, replacing only the courses that came from the same file.

Courses with no module markers (labs, drawing, project work) get one module
covering the whole course rather than invented units.

    python scripts/import_syllabus_pdf.py data/pdfs/AIDS_UG_Syllabus.pdf
    python scripts/import_syllabus_pdf.py data/pdfs/AIDS_UG_Syllabus.pdf --write
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pymupdf

from src.data.schema import SUBJECT_CODE, module_id_for

ROOT = Path(__file__).resolve().parents[1]
CURRICULUM = ROOT / "data" / "processed" / "curriculum.json"
MANIFEST = ROOT / "data" / "processed" / "documents.json"
MAX_UNITS = 5
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8}


def value_after(lines, label):
    for i, line in enumerate(lines):
        if line.lower().startswith(label.lower()):
            rest = line[len(label):].strip(" :\t")
            if rest:
                return rest
            for nxt in lines[i + 1:]:
                if nxt.strip():
                    return nxt.strip()
    return None


def semester_of(code, lines):
    """Prefer the digit inside the code (23AI*3*PCIAI); fall back to the page."""
    m = re.match(r"^\d{2}[A-Z]{2,4}(\d)", code or "")
    if m:
        return int(m.group(1))
    roman = value_after(lines, "Semester")
    return ROMAN.get((roman or "").strip().upper())


def find_courses(doc):
    found = []
    for n, page in enumerate(doc):
        lines = [l.strip() for l in page.get_text().splitlines()]
        code = value_after(lines, "Course Code")
        title = value_after(lines, "Course Title")
        if not code or not title:
            continue
        # A course taught in both semesters is printed as "25CS1ESEIT/25CS2ESEIT".
        # Take the first code; the semester digit inside it is the one that counts.
        code = code.split()[0].split("/")[0].strip().upper()
        if not SUBJECT_CODE.match(code):
            continue
        found.append({
            "code": code,
            "name": re.sub(r"\s{2,}", " ", title).strip(),
            "semester": semester_of(code, lines),
            "first_page": n + 1,
        })
    for i, c in enumerate(found):
        c["last_page"] = found[i + 1]["first_page"] - 1 if i + 1 < len(found) else doc.page_count
    return found


# Where a module's content stops and the course's apparatus begins. Without
# this the last module swallows the textbook table and the assessment plan.
TAIL = re.compile(
    r"^(suggested learning|teaching[- ]learning|assessment|course outcomes?|"
    r"prescribed text|text ?books?|reference books?|web links|self[- ]learning|"
    r"proposed assessment|co[- ]po mapping|list of experiments)", re.I)

# Newer BMSCE syllabi head each module "Module-1:" instead of numbering a table.
HEADING = re.compile(
    r"^(?:module|unit)\s*[-\u2013 ]?\s*(\d{1,2})\s*[:.\u2013-]?\s*(.*)$", re.I)


def _by_heading(lines):
    """Split on Module-1 / Unit 2 headings.

    Returns nothing unless the headings run 1, 2, 3... in order. A loose match
    would otherwise fire on a sentence beginning "Unit" inside a numbered table
    and shred a syllabus that the other strategy reads correctly.
    """
    blocks, current, nums = [], None, []
    for line in lines:
        m = HEADING.match(line)
        if m and int(m.group(1)) == len(nums) + 1 and int(m.group(1)) <= MAX_UNITS:
            nums.append(int(m.group(1)))
            if current is not None:
                blocks.append(current)
            # Some syllabi put the module's title on the heading line itself
            # ("Module-5: Structures, Unions..."); that title is its first line.
            rest = m.group(2).strip()
            current = [rest] if rest else []
            continue
        if current is None:
            continue
        if TAIL.match(line):
            blocks.append(current)
            current = None
            continue
        if line and not re.fullmatch(r"\d{1,2}", line) and not re.fullmatch(r"\d{1,2}\s*hours", line, re.I):
            current.append(line)
    if current is not None:
        blocks.append(current)
    return blocks if len(blocks) >= 2 else []


def _by_number(lines):
    """Split on a bare unit number in a Unit / No. / Topics table."""
    blocks, expect, current = [], 1, None
    for line in lines:
        if expect <= MAX_UNITS and line == str(expect):
            if current is not None:
                blocks.append(current)
            current = []
            expect += 1
        elif current is not None and line and not re.fullmatch(r"\d{1,2}", line):
            current.append(line)
    if current is not None:
        blocks.append(current)
    return blocks


def unit_blocks(doc, course):
    """A course's modules, however this syllabus chooses to mark them."""
    lines = []
    for n in range(course["first_page"] - 1, course["last_page"]):
        lines += [l.strip() for l in doc[n].get_text().splitlines()]

    by_heading = _by_heading(lines)
    by_number = _by_number(lines)
    # More modules wins. On a tie, take the one carrying more text: both styles
    # can match the SEE question-paper boilerplate, but only the real one holds
    # the syllabus content.
    def weight(blocks):
        return (len(blocks), sum(len(" ".join(b)) for b in blocks))
    best = by_heading if weight(by_heading) > weight(by_number) else by_number
    return best[:MAX_UNITS]


def unit_title(block, n):
    text = " ".join(block).strip()
    head = re.split(r"[:–]", text, maxsplit=1)[0]
    head = re.sub(r"\s*\(.*$", "", head).strip(" ,.;-")
    words = head.split()
    ok = words and words[0][:1].isalpha() and len(words[0]) > 2 and len(words) <= 10
    return head[:70] if ok else f"Unit {n}"


# A syllabus unit is written as "Heading: item, item, item. Next Heading: ...".
# That colon is the only structure in the document, and it is what turns a flat
# list of phrases into a module with topics and subtopics under them.
# A heading may follow a full stop, a comma or a semicolon: syllabi punctuate
# "Arrays: representation, Operations on arrays, Stacks: push, pop" freely, and
# insisting on a full stop loses most of the inner headings.
SECTION = re.compile(r"(?:(?<=[.,;])\s+|^)([A-Z][A-Za-z0-9&/()'\-\. ]{2,55}?)\s*:\s+")
MAX_SECTIONS = 8
MAX_ITEMS = 6


def _phrases(text, limit):
    out = []
    for p in re.split(r"[,;]\s+|\.\s+", text):
        p = p.strip(" ,.;:-–")
        if 3 <= len(p) <= 70 and any(ch.isalpha() for ch in p) and not p.isdigit():
            out.append(p)
        if len(out) >= limit:
            break
    return out


def sections_of(block):
    """A unit's headings with the subtopics listed under each one."""
    text = re.sub(r"\s{2,}", " ", " ".join(block)).strip()
    cuts = [(m.start(), m.end(), m.group(1).strip(" .")) for m in SECTION.finditer(text)]
    out = []
    if not cuts:
        # No headings in this unit: its phrases are the topics, with no depth.
        items = _phrases(text, MAX_SECTIONS * 2)
        return [{"heading": "", "items": items}] if items else []
    for i, (begin, after, head) in enumerate(cuts):
        stop = cuts[i + 1][0] if i + 1 < len(cuts) else len(text)
        if len(head.split()) > 9:
            continue
        out.append({"heading": head, "items": _phrases(text[after:stop], MAX_ITEMS)})
        if len(out) >= MAX_SECTIONS:
            break
    return out


def topics_of(block, limit=16):
    """The unit's phrases, flattened. Kept for anything that reads `topics`."""
    out = []
    for section in sections_of(block):
        if section["heading"]:
            out.append(section["heading"])
        out.extend(section["items"])
        if len(out) >= limit:
            break
    return out[:limit]


def existing_subjects(exclude_file):
    """Subjects already in curriculum.json that came from other PDFs.

    One file rarely covers a whole programme - first year and the later
    semesters are published separately - so importing a second PDF adds to the
    curriculum rather than replacing it. Subjects from the same file are
    dropped first, so re-importing one file refreshes just its own courses.
    """
    kept = {}
    try:
        current = json.loads(CURRICULUM.read_text(encoding="utf-8"))
    except Exception:
        return kept
    for year in current.get("years", []):
        for sem in year.get("semesters", []):
            number = int(re.sub(r"\D", "", sem.get("semester", "0")) or 0)
            for subject in sem.get("subjects", []):
                if subject.get("source_file") == exclude_file:
                    continue
                kept.setdefault(number, []).append(subject)
    return kept


def build(pdf_path):
    doc = pymupdf.open(pdf_path)
    courses = find_courses(doc)
    if not courses:
        sys.exit(f"No course pages found in {pdf_path}")

    by_semester, manifest_modules, notes = {}, {}, []
    for c in courses:
        blocks = unit_blocks(doc, c)
        titles = [unit_title(b, i) for i, b in enumerate(blocks, start=1)]
        generic = sum(1 for t in titles if t.startswith("Unit "))
        if not titles or generic >= 2:
            titles = ["Course content"]
            notes.append(f"{c['code']}: no unit table found, using one module")

        modules = []
        for i, title in enumerate(titles, start=1):
            module = {"id": module_id_for(c["code"], i), "title": title}
            if i <= len(blocks):
                module["sections"] = sections_of(blocks[i - 1])
                module["topics"] = topics_of(blocks[i - 1])
            modules.append(module)
        if c["semester"] is None:
            notes.append(f"{c['code']}: semester unknown, put in Semester 0")
        sem = c["semester"] or 0
        by_semester.setdefault(sem, []).append(
            {"code": c["code"], "name": c["name"], "modules": modules,
             "source_file": Path(pdf_path).name})
        for m in modules:
            manifest_modules[m["id"]] = [c["first_page"], c["last_page"]]

    for number, subjects in existing_subjects(Path(pdf_path).name).items():
        mine = {s["code"] for s in by_semester.get(number, [])}
        by_semester.setdefault(number, []).extend(
            s for s in subjects if s["code"] not in mine)

    for subjects in by_semester.values():
        subjects.sort(key=lambda s: s["code"])

    years = {}
    for sem in sorted(by_semester):
        years.setdefault((sem + 1) // 2 if sem else 0, []).append(
            {"semester": f"Semester {sem}", "subjects": by_semester[sem]})

    curriculum = {
        "schema_version": 2,
        "programme": "AI & DS",
        "years": [{"year": f"Year {y}", "semesters": sems} for y, sems in sorted(years.items())],
    }
    entry = {
        "file": Path(pdf_path).name,
        "doc_type": "syllabus",
        "modules": manifest_modules,
    }
    return curriculum, entry, courses, notes


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit("Usage: python scripts/import_syllabus_pdf.py <syllabus.pdf> [--write]")
    curriculum, entry, courses, notes = build(args[0])

    for c in courses:
        sem = c["semester"] or "?"
        print(f"  {c['code']:<12} sem {sem}  p{c['first_page']}-{c['last_page']}  {c['name'][:46]}")
    total_modules = sum(len(s["modules"])
                        for y in curriculum["years"] for sem in y["semesters"] for s in sem["subjects"])
    print(f"\n{len(courses)} courses, {total_modules} modules, "
          f"{sum(len(y['semesters']) for y in curriculum['years'])} semesters")
    for n in notes:
        print(f"  note: {n}")

    if "--write" not in sys.argv:
        print("\nNothing written. Re-run with --write to save.")
        return 0

    CURRICULUM.write_text(json.dumps(curriculum, indent=2) + "\n", encoding="utf-8")
    existing = []
    if MANIFEST.exists():
        loaded = json.loads(MANIFEST.read_text(encoding="utf-8"))
        existing = loaded.get("documents", loaded) if isinstance(loaded, dict) else loaded
    pdf_dir = ROOT / "data" / "pdfs"
    kept = []
    for d in existing:
        if d.get("file") == entry["file"]:
            continue
        if not (pdf_dir / d.get("file", "")).exists():
            print(f"  dropped manifest entry for missing file: {d.get('file')}")
            continue
        kept.append(d)
    MANIFEST.write_text(json.dumps(kept + [entry], indent=2) + "\n", encoding="utf-8")
    print(f"\nWrote {CURRICULUM}")
    print(f"Wrote {MANIFEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

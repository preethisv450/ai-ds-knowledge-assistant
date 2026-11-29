"""Build curriculum.json and the document manifest from a real syllabus PDF.

Reads a BMS-style syllabus where each course has a page beginning

    Semester / III / Course Title: / <title> / Course Code: / <code>

followed by a Unit / No. / Topics table numbered 1..5. Writes:

  data/processed/curriculum.json   year -> semester -> subject -> module
  data/processed/documents.json    manifest entry with page ranges per module

Courses with no unit table (project and lab courses) get one module covering
the whole course rather than invented units.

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
        code = code.split()[0].strip().upper()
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


def unit_blocks(doc, course):
    lines = []
    for n in range(course["first_page"] - 1, course["last_page"]):
        lines += [l.strip() for l in doc[n].get_text().splitlines()]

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
    return blocks[:MAX_UNITS]


def unit_title(block, n):
    text = " ".join(block).strip()
    head = re.split(r"[:–]", text, maxsplit=1)[0]
    head = re.sub(r"\s*\(.*$", "", head).strip(" ,.;-")
    words = head.split()
    ok = words and words[0][:1].isalpha() and len(words[0]) > 2 and len(words) <= 10
    return head[:70] if ok else f"Unit {n}"


def topics_of(block, limit=12):
    """The comma- and semicolon-separated phrases inside a unit block."""
    text = re.sub(r"\s{2,}", " ", " ".join(block))
    parts = re.split(r"[,;.]\s+|:\s+", text)
    out = []
    for p in parts:
        p = p.strip(" ,.;:-–")
        if 3 <= len(p) <= 70 and any(ch.isalpha() for ch in p) and not p.isdigit():
            out.append(p)
        if len(out) >= limit:
            break
    return out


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

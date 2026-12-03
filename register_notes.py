"""Register the first-year note PDFs in data/processed/documents.json.

Each entry maps a PDF (or a page range of it) to one module id from
curriculum.json, so module-scoped search and the Notes page find it.
Safe to re-run: it rewrites its own entries and leaves the syllabus and
regulation documents alone.

    python register_notes.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
from src.backend.ingest import extract_pages

# file -> {module id: [first page, last page]}; None = the whole document
NOTES = {
    # Mathematical Foundation for Computer Science Stream - 1
    "25MA1BSMCS_M1_Matrices_and_System_of_Equations.pdf": {"25MA1BSMCS-M1": None},
    "25MA1BSMCS_M2_Calculus_of_One_Variable.pdf":         {"25MA1BSMCS-M2": None},
    "25MA1BSMCS_M3_Multivariable_Calculus.pdf":           {"25MA1BSMCS-M3": None},
    "25MA1BSMCS_M4_ODE_First_Order.pdf":                  {"25MA1BSMCS-M4": None},
    # Quantum Physics and Computation for Computer Science Engineering Stream
    "25PH1BSPCS_M1_Quantum_Mechanics.pdf":                {"25PH1BSPCS-M1": None},
    "25PH1BSPCS_M2_Electrical_Properties_of_Solids.pdf":  {"25PH1BSPCS-M2": None},
    "25PH1BSPCS_M2_Semiconductors.pdf":                   {"25PH1BSPCS-M2": None},
    "25PH1BSPCS_M4_Photonics_Laser_and_Optical_Fibre.pdf":{"25PH1BSPCS-M4": None},
    "25PH1BSPCS_M5_Quantum_Computation.pdf":              {"25PH1BSPCS-M5": None},
    # Structured Programming in C
    "25CS1PSSPC_M1_Overview_of_C.pdf":                    {"25CS1PSSPC-M1": None},
    "25CS1PSSPC_M2_Decision_Control_and_Looping.pdf":     {"25CS1PSSPC-M2": None},
    "25CS1PSSPC_M3_Arrays.pdf":                           {"25CS1PSSPC-M3": None},
    "25CS1PSSPC_M4_Functions.pdf":                        {"25CS1PSSPC-M4": None},
    # one deck, two modules: strings first, then structures
    "25CS1PSSPC_M3_M5_Strings_and_Structures.pdf":        {"25CS1PSSPC-M3": [1, 24],
                                                           "25CS1PSSPC-M5": [25, None]},
    # pointers only; the files half of the deck is in no module of this scheme
    "25CS1PSSPC_M3_Pointers_and_Files.pdf":               {"25CS1PSSPC-M3": [1, 32]},
}

path = Path("data/processed/documents.json")
docs = [d for d in json.loads(path.read_text(encoding="utf-8")) if d["file"] not in NOTES]

for name, modules in NOTES.items():
    pdf = Path("data/pdfs") / name
    if not pdf.exists():
        print("missing, skipped:", name)
        continue
    last_page = max(p for p, _ in extract_pages(pdf))
    ranges = {}
    for module_id, span in modules.items():
        first, last = (1, last_page) if span is None else span
        ranges[module_id] = [first, min(last or last_page, last_page)]
    docs.append({"file": name, "doc_type": "syllabus",
                 "subject_code": name.split("_")[0], "modules": ranges})

path.write_text(json.dumps(docs, indent=2), encoding="utf-8")
print(f"registered {len(NOTES)} note PDFs; {len(docs)} documents in total")

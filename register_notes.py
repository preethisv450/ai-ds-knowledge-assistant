"""Register the ten Year 2 Sem 3 note PDFs in data/processed/documents.json.
Run from the repo root AFTER taking main's documents.json:  python register_notes.py"""
import json, sys
from pathlib import Path
sys.path.insert(0, ".")
from src.backend.ingest import extract_pages

# file -> (subject code from curriculum.json, module number)
NOTES = {
 "ADS301_Unit1_Part1.pdf": ("23DS3PCFDS", 1),
 "ADS301_Unit1_Part2.pdf": ("23DS3PCFDS", 1),
 "ADS301_Module2_Statistics_Probability.pdf": ("23DS3PCFDS", 2),
 "ADS301_Module2_Part1_Sampling.pdf": ("23DS3PCFDS", 2),
 "ADS301_Module2_Lecture06_Continuous_RV.pdf": ("23DS3PCFDS", 2),
 "ADS301_Module2_Probability_Problems.pdf": ("23DS3PCFDS", 2),
 "DLC302_Module3_Computer_Structure.pdf": ("23DC3ESCOA", 1),
 "DBM303_Module1_Intro_Database_Systems.pdf": ("23DC3PCDBM", 1),
 "DBM303_Module1_SQL.pdf": ("23DC3PCDBM", 1),
 "DBM303_Module2_ER_Diagram.pdf": ("23DC3PCDBM", 2),
}
path = Path("data/processed/documents.json")
docs = json.loads(path.read_text(encoding="utf-8"))
docs = [d for d in docs if d["file"] not in NOTES]          # safe to re-run
for name, (code, mod) in NOTES.items():
    last = max(p for p, _ in extract_pages(Path("data/pdfs") / name))
    docs.append({"file": name, "doc_type": "syllabus", "subject_code": code,
                 "modules": {f"{code}-M{mod}": [1, last]}})
path.write_text(json.dumps(docs, indent=2), encoding="utf-8")
print(f"registered {len(NOTES)} files")

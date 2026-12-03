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
    # Applied Chemistry for Smart Systems
    "25CY1BSCCS_M1_Electrochemistry_and_Corrosion.pdf":     {"25CY1BSCCS-M1": None},
    "25CY1BSCCS_M2_Chemical_Fuels_and_Energy_Systems.pdf":  {"25CY1BSCCS-M2": None},
    "25CY1BSCCS_M3_Polymers_for_Engineering_Applications.pdf": {"25CY1BSCCS-M3": None},
    "25CY1BSCCS_M4_Memory_and_Display_Systems.pdf":         {"25CY1BSCCS-M4": None},
    "25CY1BSCCS_M5_Sensors_Water_Treatment_and_E_Waste.pdf":{"25CY1BSCCS-M5": None},
    # Waste Management (not in the 2025 scheme; local code)
    "WMG101_M1_Introduction_to_Solid_Waste_Management.pdf": {"WMG101-M1": None},
    "WMG101_M2_Waste_Generation_and_Composition.pdf":       {"WMG101-M2": None},
    "WMG101_M3_Collection_Storage_Transport_Disposal.pdf":  {"WMG101-M3": None},
    "WMG101_M4_Waste_Processing_Techniques.pdf":            {"WMG101-M4": None},
    "WMG101_M5_Hazardous_Waste_Management.pdf":             {"WMG101-M5": None},
    # Renewable Energy Sources (not in the 2025 scheme; local code)
    "RES101_M1_Energy_Sources_and_Power_Plants.pdf":        {"RES101-M1": None},
    "RES101_M2_Solar_Radiation.pdf":                        {"RES101-M2": None},
    "RES101_M3_Wind_Energy.pdf":                            {"RES101-M3": None},
    "RES101_M4_Tidal_and_Ocean_Thermal_Energy.pdf":         {"RES101-M4": None},
    "RES101_M5_Biomass_Energy.pdf":                         {"RES101-M5": None},
    # Scientific Foundations of Health (not in the 2025 scheme; local code)
    "SFH101_M1_Good_Health_and_Positive_Mindset.pdf":       {"SFH101-M1": None},
    "SFH101_M2_Building_Healthy_Lifestyles.pdf":            {"SFH101-M2": None},
    "SFH101_M3_Healthy_and_Caring_Relationships.pdf":       {"SFH101-M3": None},
    "SFH101_M4_Avoiding_Risk_and_Harmful_Habits.pdf":       {"SFH101-M4": None},
    "SFH101_M5_Preventing_and_Fighting_Diseases.pdf":       {"SFH101-M5": None},
    # Computer-Aided Engineering Drawing
    "25ME1ESCED_M1_Projections_of_Points_and_Lines.pdf":   {"25ME1ESCED-M1": None},
    "25ME1ESCED_M1_Projections_of_Planes.pdf":             {"25ME1ESCED-M1": None},
    "25ME1ESCED_M2_Projections_of_Solids.pdf":             {"25ME1ESCED-M2": None},
    "25ME1ESCED_M3_Isometric_Projection.pdf":              {"25ME1ESCED-M3": None},
    "25ME1ESCED_M4_Development_of_Lateral_Surfaces.pdf":   {"25ME1ESCED-M4": None},
    # Building Science and Mechanics
    "25CV1ESBSM_M1_Introduction_to_Building_Science.pdf":  {"25CV1ESBSM-M1": None},
    "25CV1ESBSM_M2_Sustainable_Construction_Practices.pdf":{"25CV1ESBSM-M2": None},
    # one deck: resultant of forces, then equilibrium
    "25CV1ESBSM_M3_M4_Force_Systems.pdf":                  {"25CV1ESBSM-M3": [1, 35],
                                                            "25CV1ESBSM-M4": [36, None]},
    "25CV1ESBSM_M5_Centroid.pdf":                          {"25CV1ESBSM-M5": None},
    "25CV1ESBSM_M5_Moment_of_Inertia.pdf":                 {"25CV1ESBSM-M5": None},
    # Introduction to Electrical Engineering
    "25EE1ESIEE_M1_Power_Generation_and_DC_Circuits.pdf":  {"25EE1ESIEE-M1": None},
    "25EE1ESIEE_M2_AC_Circuits.pdf":                       {"25EE1ESIEE-M2": None},
    "25EE1ESIEE_M3_Circuit_Theorems_and_Electromagnetism.pdf": {"25EE1ESIEE-M3": None},
    "25EE1ESIEE_M4_Transformers.pdf":                      {"25EE1ESIEE-M4": None},
    "25EE1ESIEE_M5_Transmission_and_Electricity_Bill.pdf": {"25EE1ESIEE-M5": None},
    # Introduction to Mechanical Engineering
    "25ME1ESIME_M1_Introduction_to_Mechanical_Engineering.pdf": {"25ME1ESIME-M1": None},
    "25ME1ESIME_M2_Machine_Tools_and_Operations.pdf":      {"25ME1ESIME-M2": None},
    "25ME1ESIME_M3_IC_Engines.pdf":                        {"25ME1ESIME-M3": None},
    "25ME1ESIME_M4_Materials_and_Applications.pdf":        {"25ME1ESIME-M4": None},
    "25ME1ESIME_M5_Robotics_and_Mechatronics.pdf":         {"25ME1ESIME-M5": None},
    # Introduction to PYTHON Programming
    "25CS1ESIPP_M1_Python_Basics.pdf":                     {"25CS1ESIPP-M1": None},
    "25CS1ESIPP_M2_Strings_and_Lists.pdf":                 {"25CS1ESIPP-M2": None},
    "25CS1ESIPP_M4_Object_Oriented_Programming.pdf":       {"25CS1ESIPP-M4": None},
    "25CS1ESIPP_M4_Python_Objects.pdf":                    {"25CS1ESIPP-M4": None},
    "25CS1ESIPP_M4_Exceptions.pdf":                        {"25CS1ESIPP-M4": None},
    "25CS1ESIPP_M5_Regular_Expressions.pdf":               {"25CS1ESIPP-M5": None},
    "25CS1ESIPP_M5_Regular_Expressions_Part2.pdf":         {"25CS1ESIPP-M5": None},
    "25CS1ESIPP_M5_Files.pdf":                             {"25CS1ESIPP-M5": None},
    "25CS1ESIPP_M5_Reading_Files.pdf":                     {"25CS1ESIPP-M5": None},
    # Green Building (not in the 2025 scheme; local code)
    "GRB101_M1_Global_Warming_and_Green_Buildings.pdf":    {"GRB101-M1": None},
    "GRB101_M2_Green_Building_Materials.pdf":              {"GRB101-M2": None},
    "GRB101_M3_Cost_Effective_Construction.pdf":           {"GRB101-M3": None},
    "GRB101_M4_Efficiency_in_Buildings.pdf":               {"GRB101-M4": None},

    # ---- Year 2, Semester 3 ----
    # Computer Organization and Architecture
    "23DC3ESCOA_M1_Basic_Structure_and_ISA.pdf":          {"23DC3ESCOA-M1": None},
    "23DC3ESCOA_M2_Assembly_Language_and_IO.pdf":         {"23DC3ESCOA-M2": None},
    "23DC3ESCOA_M3_Memory_System.pdf":                    {"23DC3ESCOA-M3": None},
    "23DC3ESCOA_M4_Arithmetic.pdf":                       {"23DC3ESCOA-M4": None},
    "23DC3ESCOA_M5_Basic_Processing_Unit.pdf":            {"23DC3ESCOA-M5": None},
    # Data Structures (note unit numbers differ from module numbers)
    "23DC3PCDSC_M1_Introduction_to_Data_Structures.pdf":  {"23DC3PCDSC-M1": None},
    "23DC3PCDSC_M2_Linked_Lists.pdf":                     {"23DC3PCDSC-M2": None},
    "23DC3PCDSC_M3_Stacks_and_Queues.pdf":                {"23DC3PCDSC-M3": None},
    "23DC3PCDSC_M4_Trees_and_Hashing.pdf":                {"23DC3PCDSC-M4": None},
    # Database Management Systems
    "23DC3PCDBM_M1_Introduction_and_SQL.pdf":             {"23DC3PCDBM-M1": None},
    "23DC3PCDBM_M2_Entity_Relationship_Model.pdf":        {"23DC3PCDBM-M2": None},
    "23DC3PCDBM_M3_Normalization.pdf":                    {"23DC3PCDBM-M3": None},
    "23DC3PCDBM_M4_Transaction_Processing.pdf":           {"23DC3PCDBM-M4": None},
    "23DC3PCDBM_M5_NoSQL.pdf":                            {"23DC3PCDBM-M5": None},
    # Foundations of Data Science
    "23DS3PCFDS_M1_Introduction_to_Data_Science.pdf":     {"23DS3PCFDS-M1": None},
    "23DS3PCFDS_M2_Statistics_and_Probability.pdf":       {"23DS3PCFDS-M2": None},
    "23DS3PCFDS_M2_Continuous_Random_Variables.pdf":      {"23DS3PCFDS-M2": None},
    "23DS3PCFDS_M2_Sampling_and_Random_Variables.pdf":    {"23DS3PCFDS-M2": None},

    # ---- Year 2, Semester 4 ----
    # Computer Networks
    "23DS4PCCON_M1_Introduction.pdf":                     {"23DS4PCCON-M1": None},
    "23DS4PCCON_M2_Data_Link_Layer.pdf":                  {"23DS4PCCON-M2": None},
    "23DS4PCCON_M3_Network_Layer.pdf":                    {"23DS4PCCON-M3": None},
    "23DS4PCCON_M4_Transport_Layer.pdf":                  {"23DS4PCCON-M4": None},
    "23DS4PCCON_M5_Application_Layer.pdf":                {"23DS4PCCON-M5": None},
    # Machine Learning
    "23DS4PCMLG_M1_Machine_Learning_Landscape.pdf":       {"23DS4PCMLG-M1": None},
    "23DS4PCMLG_M2_Support_Vector_Machines.pdf":          {"23DS4PCMLG-M2": None},
    "23DS4PCMLG_M3_Bayesian_Learning.pdf":                {"23DS4PCMLG-M3": None},
    "23DS4PCMLG_M4_Ensemble_Learning_and_Random_Forests.pdf": {"23DS4PCMLG-M4": None},
    "23DS4PCMLG_M5_Unsupervised_Learning.pdf":            {"23DS4PCMLG-M5": None},
    # Operating Systems
    "23DC4PCOPS_M1_Introduction_to_Operating_Systems.pdf":{"23DC4PCOPS-M1": None},
    "23DC4PCOPS_M2_Processes_and_Threads.pdf":            {"23DC4PCOPS-M2": None},
    "23DC4PCOPS_M3_CPU_Scheduling_and_Deadlocks.pdf":     {"23DC4PCOPS-M3": None},
    "23DC4PCOPS_M4_Memory_Management.pdf":                {"23DC4PCOPS-M4": None},
    "23DC4PCOPS_M5_File_Systems_and_Virtual_Machines.pdf":{"23DC4PCOPS-M5": None},
    # Design and Analysis of Algorithms
    "23DC4PCDAA_M1_Introduction_and_Efficiency_Analysis.pdf": {"23DC4PCDAA-M1": None},
    "23DC4PCDAA_M2_Brute_Force.pdf":                      {"23DC4PCDAA-M2": None},
    "23DC4PCDAA_M3_Divide_and_Conquer.pdf":               {"23DC4PCDAA-M3": None},
    "23DC4PCDAA_M4_Dynamic_Programming_and_Greedy.pdf":   {"23DC4PCDAA-M4": None},
    "23DC4PCDAA_M5_Backtracking_and_Branch_and_Bound.pdf":{"23DC4PCDAA-M5": None},
    # Theory of Computation
    "23DC4ESTOC_M1_Introduction_to_Finite_Automata.pdf":  {"23DC4ESTOC-M1": None},
    "23DC4ESTOC_M2_Regular_Expressions_and_Languages.pdf":{"23DC4ESTOC-M2": None},
    "23DC4ESTOC_M3_Context_Free_Grammars.pdf":            {"23DC4ESTOC-M3": None},
    "23DC4ESTOC_M4_Pushdown_Automata.pdf":                {"23DC4ESTOC-M4": None},
    "23DC4ESTOC_M5_Turing_Machines.pdf":                  {"23DC4ESTOC-M5": None},
    # Statistics and Discrete Mathematics (Sem III)
    "23MA3BSSDM_M1_Graph_Theory.pdf":                     {"23MA3BSSDM-M1": None},
    "23MA3BSSDM_M1_Graph_Theory_Problems.pdf":            {"23MA3BSSDM-M1": None},
    "23MA3BSSDM_M2_Combinatorics.pdf":                    {"23MA3BSSDM-M2": None},
    "23MA3BSSDM_M3_Random_Variables_and_Distributions.pdf":{"23MA3BSSDM-M3": None},
    "23MA3BSSDM_M4_Testing_of_Hypothesis.pdf":            {"23MA3BSSDM-M4": None},
    "23MA3BSSDM_M5_Markov_Chains.pdf":                    {"23MA3BSSDM-M5": None},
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

# Concept centrality — D12

Graph: 406 concepts, 394 relations, built by `scripts/build_concept_graph.py`.
Measures are Freeman's degree and betweenness centrality, both normalised, computed with NetworkX on the directed graph.

- **prerequisites** — concepts that must come first (in-degree)
- **leads_to** — concepts that build on it (out-degree)
- **betweenness** — how often it sits on the shortest path between two other concepts; the bridge measure

## Bridge concepts

These carry the most traffic between topics. Skipping one blocks the largest number of later concepts, so they are the ones to teach and revise first.

| Rank | Concept | Subject | Module | Betweenness | Leads to |
|---|---|---|---|---|---|
| 1 | Addition and Subtraction of Signed Numbers | 23DC3ESCOA | 23DC3ESCOA-M4 | 0.0003 | 10 |
| 2 | Types of correlation | 23DS3PCFDS | 23DS3PCFDS-M3 | 0.0003 | 10 |
| 3 | Unary Relational Operations | 23DC3PCDBM | 23DC3PCDBM-M3 | 0.0003 | 10 |
| 4 | Semiconductor RAM Memories | 23DC3ESCOA | 23DC3ESCOA-M3 | 0.0003 | 7 |
| 5 | single and multiple data imputation | 23DS3PCFDS | 23DS3PCFDS-M4 | 0.0003 | 10 |
| 6 | Introduction to Transaction Processing | 23DC3PCDBM | 23DC3PCDBM-M4 | 0.0003 | 7 |
| 7 | CPU Scheduling- Basic concepts | 23DC4PCOPS | 23DC4PCOPS-M3 | 0.0003 | 10 |
| 8 | Context Free Grammars | 23DC4ESTOC | 23DC4ESTOC-M3 | 0.0003 | 10 |
| 9 | array representations of stacks | 23DC3PCDSC | 23DC3PCDSC-M3 | 0.0003 | 9 |
| 10 | tree representation | 23DC3PCDSC | 23DC3PCDSC-M4 | 0.0003 | 9 |

## Top 20 by degree centrality

Degree centrality counts direct connections, so this is a measure of how densely a concept sits in the syllabus rather than how much depends on it.

| Concept | Subject | Prerequisites | Leads to | Degree |
|---|---|---|---|---|
| Addition and Subtraction of Signed Numbers | 23DC3ESCOA | 1 | 10 | 0.0272 |
| CPU Scheduling- Basic concepts | 23DC4PCOPS | 1 | 10 | 0.0272 |
| Context Free Grammars | 23DC4ESTOC | 1 | 10 | 0.0272 |
| Entity types | 23DC3PCDBM | 1 | 10 | 0.0272 |
| Obtaining data | 23DS3PCFDS | 1 | 10 | 0.0272 |
| Process Concept | 23DC4PCOPS | 1 | 10 | 0.0272 |
| String Matching | 23DC4PCDAA | 1 | 10 | 0.0272 |
| Types of correlation | 23DS3PCFDS | 1 | 10 | 0.0272 |
| Unary Relational Operations | 23DC3PCDBM | 1 | 10 | 0.0272 |
| single and multiple data imputation | 23DS3PCFDS | 1 | 10 | 0.0272 |
| Foundations of Artificial Intelligence | 23AI3PCIAI | 0 | 10 | 0.0247 |
| Instruction Execution | 23DC3ESCOA | 1 | 9 | 0.0247 |
| Network Layer Services | 23DS4PCCON | 1 | 9 | 0.0247 |
| Overview of Physical Storage Media | 23DC3PCDBM | 1 | 9 | 0.0247 |
| Problems That Computers Cannot Solve | 23DC4ESTOC | 1 | 9 | 0.0247 |
| What operating systems do | 23DC4PCOPS | 0 | 10 | 0.0247 |
| array representations of stacks | 23DC3PCDSC | 1 | 9 | 0.0247 |
| tree representation | 23DC3PCDSC | 1 | 9 | 0.0247 |
| Bayes Theorem and Concept Learning | 23DS4PCMLG | 1 | 8 | 0.0222 |
| Benefits and features | 23DC4PCOPS | 1 | 8 | 0.0222 |

## Starting points

Concepts with no prerequisites, ranked by how much follows from them. These are where a student with no background should begin.

| Concept | Subject | Module | Leads to |
|---|---|---|---|
| Foundations of Artificial Intelligence | 23AI3PCIAI | 23AI3PCIAI-M1 | 10 |
| What operating systems do | 23DC4PCOPS | 23DC4PCOPS-M1 | 10 |
| Characteristics of Database approach | 23DC3PCDBM | 23DC3PCDBM-M1 | 9 |
| Data Communications | 23DS4PCCON | 23DS4PCCON-M1 | 9 |
| Describing Data science | 23DS3PCFDS | 23DS3PCFDS-M1 | 9 |
| Types of Machine Learning | 23DS4PCMLG | 23DS4PCMLG-M1 | 9 |
| During Cycle 1 | 23DS4AEDVZ | 23DS4AEDVZ-M1 | 8 |
| Data Management concepts | 23DC3PCDSC | 23DC3PCDSC-M1 | 7 |
| Functional Units | 23DC3ESCOA | 23DC3ESCOA-M1 | 7 |
| Central Concepts of Automata Theory | 23DC4ESTOC | 23DC4ESTOC-M1 | 6 |

## Links that cross subjects

0 relations connect one subject to another. These are why the bridge scores above are not simply the busiest concept inside each module.

_None._

Full table for all 406 concepts: `data/processed/centrality.csv`.

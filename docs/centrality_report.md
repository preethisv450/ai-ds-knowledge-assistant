# Concept centrality — D12

Graph: 155 concepts, 143 relations, built by `scripts/build_concept_graph.py`.
Measures are Freeman's degree and betweenness centrality, both normalised, computed with NetworkX on the directed graph.

- **prerequisites** — concepts that must come first (in-degree)
- **leads_to** — concepts that build on it (out-degree)
- **betweenness** — how often it sits on the shortest path between two other concepts; the bridge measure

## Bridge concepts

These carry the most traffic between topics. Skipping one blocks the largest number of later concepts, so they are the ones to teach and revise first.

| Rank | Concept | Subject | Module | Betweenness | Leads to |
|---|---|---|---|---|---|
| 1 | CPU Scheduling- Basic concepts | 23DC4PCOPS | 23DC4PCOPS-M3 | 0.0007 | 3 |
| 2 | Constraint propagation | 23AI3PCIAI | 23AI3PCIAI-M3 | 0.0007 | 3 |
| 3 | Context Free Grammars | 23DC4ESTOC | 23DC4ESTOC-M3 | 0.0007 | 3 |
| 4 | Correlation Analysis | 23DS3PCFDS | 23DS3PCFDS-M3 | 0.0007 | 3 |
| 5 | Memory System | 23DC3ESCOA | 23DC3ESCOA-M3 | 0.0007 | 3 |
| 6 | Network Layer | 23DS4PCCON | 23DS4PCCON-M3 | 0.0007 | 3 |
| 7 | Probabilistic Learning Bayesian Learning | 23DS4PCMLG | 23DS4PCMLG-M3 | 0.0007 | 3 |
| 8 | Relation Algebra | 23DC3PCDBM | 23DC3PCDBM-M3 | 0.0007 | 3 |
| 9 | array representations of stacks | 23DC3PCDSC | 23DC3PCDSC-M3 | 0.0007 | 3 |
| 10 | Dealing with missing data | 23DS3PCFDS | 23DS3PCFDS-M4 | 0.0006 | 3 |

## Top 20 by degree centrality

Degree centrality counts direct connections, so this is a measure of how densely a concept sits in the syllabus rather than how much depends on it.

| Concept | Subject | Prerequisites | Leads to | Degree |
|---|---|---|---|---|
| CPU Scheduling- Basic concepts | 23DC4PCOPS | 1 | 3 | 0.0260 |
| Constraint propagation | 23AI3PCIAI | 1 | 3 | 0.0260 |
| Context Free Grammars | 23DC4ESTOC | 1 | 3 | 0.0260 |
| Correlation Analysis | 23DS3PCFDS | 1 | 3 | 0.0260 |
| Data Link Layer | 23DS4PCCON | 1 | 3 | 0.0260 |
| Dealing with missing data | 23DS3PCFDS | 1 | 3 | 0.0260 |
| Design of Fast Adders | 23DC3ESCOA | 1 | 3 | 0.0260 |
| Dynamic Programming | 23DC4PCDAA | 1 | 3 | 0.0260 |
| Ensemble Learning and Random Forests | 23DS4PCMLG | 1 | 3 | 0.0260 |
| Entity Relation Model | 23DC3PCDBM | 1 | 3 | 0.0260 |
| Heuristic Search Strategies | 23AI3PCIAI | 1 | 3 | 0.0260 |
| Introduction to Assembly Language Concepts | 23DC3ESCOA | 1 | 3 | 0.0260 |
| Linear list | 23DC3PCDSC | 1 | 3 | 0.0260 |
| Logical Agents - Knowledge–based agents | 23AI3PCIAI | 1 | 3 | 0.0260 |
| Memory Management Strategies | 23DC4PCOPS | 1 | 3 | 0.0260 |
| Memory System | 23DC3ESCOA | 1 | 3 | 0.0260 |
| Merge sort | 23DC4PCDAA | 1 | 3 | 0.0260 |
| Network Layer | 23DS4PCCON | 1 | 3 | 0.0260 |
| Probabilistic Learning Bayesian Learning | 23DS4PCMLG | 1 | 3 | 0.0260 |
| Process Concept | 23DC4PCOPS | 1 | 3 | 0.0260 |

## Starting points

Concepts with no prerequisites, ranked by how much follows from them. These are where a student with no background should begin.

| Concept | Subject | Module | Leads to |
|---|---|---|---|
| Data Communications | 23DS4PCCON | 23DS4PCCON-M1 | 3 |
| Functional Units | 23DC3ESCOA | 23DC3ESCOA-M1 | 3 |
| Introduction To Data Structure | 23DC3PCDSC | 23DC3PCDSC-M1 | 3 |
| Introduction to AI | 23AI3PCIAI | 23AI3PCIAI-M1 | 3 |
| Introduction to Algorithm | 23DC4PCDAA | 23DC4PCDAA-M1 | 3 |
| Introduction to Data Science | 23DS3PCFDS | 23DS3PCFDS-M1 | 3 |
| Introduction to Database Systems | 23DC3PCDBM | 23DC3PCDBM-M1 | 3 |
| Introduction to Finite Automata | 23DC4ESTOC | 23DC4ESTOC-M1 | 3 |
| Introduction to Operating Systems | 23DC4PCOPS | 23DC4PCOPS-M1 | 3 |
| Machine Learning Landscape | 23DS4PCMLG | 23DS4PCMLG-M1 | 3 |

## Links that cross subjects

0 relations connect one subject to another. These are why the bridge scores above are not simply the busiest concept inside each module.

_None._

Full table for all 155 concepts: `data/processed/centrality.csv`.

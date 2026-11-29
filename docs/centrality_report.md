# Concept centrality — D12

Graph: 1788 concepts, 1711 relations, built by `scripts/build_concept_graph.py`.
Measures are Freeman's degree and betweenness centrality, both normalised, computed with NetworkX on the directed graph.

- **prerequisites** — concepts that must come first (in-degree)
- **leads_to** — concepts that build on it (out-degree)
- **betweenness** — how often it sits on the shortest path between two other concepts; the bridge measure

## Bridge concepts

These carry the most traffic between topics. Skipping one blocks the largest number of later concepts, so they are the ones to teach and revise first.

| Rank | Concept | Subject | Module | Betweenness | Leads to |
|---|---|---|---|---|---|
| 1 | Overview of Physical Storage Media | 23DC3PCDBM | 23DC3PCDBM-M5 | 0.0000 | 9 |
| 2 | bar plot | 23DS5PCPWR | 23DS5PCPWR-M5 | 0.0000 | 8 |
| 3 | Introduction to Transaction Processing | 23DC3PCDBM | 23DC3PCDBM-M4 | 0.0000 | 5 |
| 4 | perform some basic cleaning (such as removing NA values) | 23DS5PCPWR | 23DS5PCPWR-M4 | 0.0000 | 2 |
| 5 | Cloud security risks | 23DS6PCCCT | 23DS6PCCCT-M5 | 0.0000 | 9 |
| 6 | Project Organization | 23AI7PCRPA | 23AI7PCRPA-M5 | 0.0000 | 9 |
| 7 | Machine Learning Foundations | 25CS1ETIAA | 25CS1ETIAA-M4 | 0.0000 | 8 |
| 8 | Algebraic and transcendental functions | 25MA2BSCEM | 25MA2BSCEM-M4 | 0.0000 | 6 |
| 9 | Finding and attaching windows | 23AI7PCRPA | 23AI7PCRPA-M3 | 0.0000 | 6 |
| 10 | Principles of Public-Key Cryptosystems – Public-Key Cryptosystems | 23DS5PECNS | 23DS5PECNS-M3 | 0.0000 | 6 |

## Top 20 by degree centrality

Degree centrality counts direct connections, so this is a measure of how densely a concept sits in the syllabus rather than how much depends on it.

| Concept | Subject | Prerequisites | Leads to | Degree |
|---|---|---|---|---|
| Cloud security risks | 23DS6PCCCT | 1 | 9 | 0.0056 |
| Overview of Physical Storage Media | 23DC3PCDBM | 1 | 9 | 0.0056 |
| Project Organization | 23AI7PCRPA | 1 | 9 | 0.0056 |
| About the course | 23DS4AEDVZ | 0 | 9 | 0.0050 |
| Higher-order derivatives | 25MA1BSCEM | 1 | 8 | 0.0050 |
| Machine Learning Foundations | 25CS1ETIAA | 1 | 8 | 0.0050 |
| Oscillations Theory of free vibrations | 25PH1BSPCV | 0 | 9 | 0.0050 |
| Oscillations Theory of free vibrations | 25PH2BSPME | 0 | 9 | 0.0050 |
| bar plot | 23DS5PCPWR | 1 | 8 | 0.0050 |
| Algebraic and transcendental functions | 25MA2BSMCS | 1 | 7 | 0.0045 |
| Calorific values | 25CY2BSCCV | 1 | 7 | 0.0045 |
| Electrochemistry | 25CY1BSCCS | 0 | 8 | 0.0045 |
| Energy Storage Devices | 25CY1BSCEE | 1 | 7 | 0.0045 |
| Green Materials | 25CV1ESBSM | 1 | 7 | 0.0045 |
| Speaking: Role Play Exercises Based on Workplace Contexts | 25MA1AECEN | 1 | 7 | 0.0045 |
| Trigonometric functions and identities | 25MA1BSCEM | 1 | 7 | 0.0045 |
| vectors and its operations | 25MA2BSCEM | 1 | 7 | 0.0045 |
| AVL Trees | 23DC3PCDSC | 1 | 6 | 0.0039 |
| Algebraic and transcendental functions | 25MA2BSCEM | 1 | 6 | 0.0039 |
| Binary operations | 25MA2BSMCS | 1 | 6 | 0.0039 |

## Starting points

Concepts with no prerequisites, ranked by how much follows from them. These are where a student with no background should begin.

| Concept | Subject | Module | Leads to |
|---|---|---|---|
| About the course | 23DS4AEDVZ | 23DS4AEDVZ-M1 | 9 |
| Oscillations Theory of free vibrations | 25PH1BSPCV | 25PH1BSPCV-M1 | 9 |
| Oscillations Theory of free vibrations | 25PH2BSPME | 25PH2BSPME-M1 | 9 |
| Electrochemistry | 25CY1BSCCS | 25CY1BSCCS-M1 | 8 |
| DC circuits | 25EE1PSBEE | 25EE1PSBEE-M1 | 7 |
| Describing Data science | 23DS3PCFDS | 23DS3PCFDS-M1 | 7 |
| Basic Materials of Construction | 25CV1ESBSM | 25CV1ESBSM-M1 | 6 |
| Bits and Their Storage | 25CS1ESEIT | 25CS1ESEIT-M1 | 6 |
| Classes of Computers | 23DC3ESCOA | 23DC3ESCOA-M1 | 6 |
| Corrosion | 25CY2BSCCV | 25CY2BSCCV-M1 | 6 |

## Links that cross subjects

0 relations connect one subject to another. These are why the bridge scores above are not simply the busiest concept inside each module.

_None._

Full table for all 1788 concepts: `data/processed/centrality.csv`.

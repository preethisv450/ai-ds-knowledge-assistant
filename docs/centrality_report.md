# Concept centrality — D12

Graph: 2033 concepts, 1957 relations, built by `scripts/build_concept_graph.py`.
Measures are Freeman's degree and betweenness centrality, both normalised, computed with NetworkX on the directed graph.

- **prerequisites** — concepts that must come first (in-degree)
- **leads_to** — concepts that build on it (out-degree)
- **betweenness** — how often it sits on the shortest path between two other concepts; the bridge measure

## Bridge concepts

These carry the most traffic between topics. Skipping one blocks the largest number of later concepts, so they are the ones to teach and revise first.

| Rank | Concept | Subject | Module | Betweenness | Leads to |
|---|---|---|---|---|---|
| 1 | Addition and Subtraction of Signed Numbers | 23DC3ESCOA | 23DC3ESCOA-M4 | 0.0000 | 10 |
| 2 | Algebraic and transcendental functions | 25MA2BSCEM | 25MA2BSCEM-M4 | 0.0000 | 10 |
| 3 | Algebraic and transcendental functions | 25MA2BSMCS | 25MA2BSMCS-M4 | 0.0000 | 10 |
| 4 | Application Paradigms | 23DS6PCCCT | 23DS6PCCCT-M2 | 0.0000 | 10 |
| 5 | Binary operations | 25MA2BSMCS | 25MA2BSMCS-M2 | 0.0000 | 10 |
| 6 | CPU Scheduling- Basic concepts | 23DC4PCOPS | 23DC4PCOPS-M3 | 0.0000 | 10 |
| 7 | Calorific values | 25CY2BSCCV | 25CY2BSCCV-M2 | 0.0000 | 10 |
| 8 | Context Free Grammars | 23DC4ESTOC | 23DC4ESTOC-M3 | 0.0000 | 10 |
| 9 | Cryptographic primitives- Hash function | 23DS8PEBCT | 23DS8PEBCT-M2 | 0.0000 | 10 |
| 10 | Data Store and Characteristic features | 23DS5PCBDA | 23DS5PCBDA-M2 | 0.0000 | 10 |

## Top 20 by degree centrality

Degree centrality counts direct connections, so this is a measure of how densely a concept sits in the syllabus rather than how much depends on it.

| Concept | Subject | Prerequisites | Leads to | Degree |
|---|---|---|---|---|
| Addition and Subtraction of Signed Numbers | 23DC3ESCOA | 1 | 10 | 0.0054 |
| Algebraic and transcendental functions | 25MA2BSCEM | 1 | 10 | 0.0054 |
| Algebraic and transcendental functions | 25MA2BSMCS | 1 | 10 | 0.0054 |
| Application Paradigms | 23DS6PCCCT | 1 | 10 | 0.0054 |
| Binary operations | 25MA2BSMCS | 1 | 10 | 0.0054 |
| CPU Scheduling- Basic concepts | 23DC4PCOPS | 1 | 10 | 0.0054 |
| Calorific values | 25CY2BSCCV | 1 | 10 | 0.0054 |
| Context Free Grammars | 23DC4ESTOC | 1 | 10 | 0.0054 |
| Cryptographic primitives- Hash function | 23DS8PEBCT | 1 | 10 | 0.0054 |
| Data Store and Characteristic features | 23DS5PCBDA | 1 | 10 | 0.0054 |
| Designing a Document Editor- Design Problems | 23AI8PEDPT | 1 | 10 | 0.0054 |
| Dictionary as a set of counters | 25CS1ESIPP | 1 | 10 | 0.0054 |
| Embedded Computing Basics - Microcontrollers | 23DS5PEIOT | 1 | 10 | 0.0054 |
| English Word Classes | 23DS6PCNLP | 1 | 10 | 0.0054 |
| Entity types | 23DC3PCDBM | 1 | 10 | 0.0054 |
| Erosion / Dilation | 23AI6PEVAL | 1 | 10 | 0.0054 |
| Generation of sinusoidal voltage | 25EE1PSBEE | 1 | 10 | 0.0054 |
| Generation of three-phase system | 25EE1PSBEE | 1 | 10 | 0.0054 |
| Green Buildings- Features | 25CV1ESBSM | 1 | 10 | 0.0054 |
| Hough Transforms | 23AI6PEVAL | 1 | 10 | 0.0054 |

## Starting points

Concepts with no prerequisites, ranked by how much follows from them. These are where a student with no background should begin.

| Concept | Subject | Module | Leads to |
|---|---|---|---|
| Bits and Their Storage | 25CS1ESEIT | 25CS1ESEIT-M1 | 10 |
| Cloud Infrastructure | 23DS6PCCCT | 23DS6PCCCT-M1 | 10 |
| Computer Security Concepts | 23DS5PECNS | 23DS5PECNS-M1 | 10 |
| DC circuits | 25EE1PSBEE | 25EE1PSBEE-M1 | 10 |
| Definite and indefinite integrals of single-variable functions | 25MA2BSCEM | 25MA2BSCEM-M1 | 10 |
| Definite and indefinite integrals of single-variable functions | 25MA2BSMCS | 25MA2BSMCS-M1 | 10 |
| Definition and Characteristics of IoT | 23DS5PEIOT | 23DS5PEIOT-M1 | 10 |
| Definition of AI | 25CS1ETIAA | 25CS1ETIAA-M1 | 10 |
| Electrochemistry of corrosion and sensors Smart systems-introduction | 25CY1BSCCS | 25CY1BSCCS-M1 | 10 |
| Foundations of Artificial Intelligence | 23AI3PCIAI | 23AI3PCIAI-M1 | 10 |

## Links that cross subjects

0 relations connect one subject to another. These are why the bridge scores above are not simply the busiest concept inside each module.

_None._

Full table for all 2033 concepts: `data/processed/centrality.csv`.

# Concept communities — D13

Method: Louvain (Blondel et al. 2008), run with `networkx.community.louvain_communities` on the undirected form of the concept graph, weighted by relation strength, seed 42, resolution 1.0.

- Communities found: **12**
- Modularity: **0.905**
- Concepts: 155 across 143 relations

Modularity above about 0.3 means the clustering found real structure rather than splitting an evenly connected graph at random.

## Communities

### 1. Computer Organization and Architecture — core

15 concepts · 100% from its dominant module or subject · subjects: 23DC3ESCOA

Design of Fast Adders, Introduction to Assembly Language Concepts, Memory System, Basic Processing Unit, Functional Units, Additional Instructions, Basic Concepts, Basic Input/Output, and 7 more

### 2. Data Structures — core

15 concepts · 100% from its dominant module or subject · subjects: 23DC3PCDSC

Linear list, array representations of stacks, tree representation, Balanced Trees, Introduction To Data Structure, AVL Trees, Binary tree, Data Management concepts, and 7 more

### 3. Database Management Systems — core

15 concepts · 100% from its dominant module or subject · subjects: 23DC3PCDBM

Entity Relation Model, Relation Algebra, Transaction Processing Concepts, Introduction to Database Systems, Storage Systems, An Example, Characteristics of Database approach, Entity types, and 7 more

### 4. Introduction to Artificial Intelligence — core

15 concepts · 100% from its dominant module or subject · subjects: 23AI3PCIAI

Constraint propagation, Heuristic Search Strategies, Logical Agents - Knowledge–based agents, Basic Probability Notation, Introduction to AI, A* algorithm, Alpha-Beta Search, Back tracking search for CSPs, and 7 more

### 5. Foundations of Data Science — core

15 concepts · 100% from its dominant module or subject · subjects: 23DS3PCFDS

Correlation Analysis, Dealing with missing data, Statistics & Probability, Data Analytics on Text, Introduction to Data Science, Cleaning and Parsing, Describing Data science, Entropy based techniques, and 7 more

### 6. Theory of Computation — core

15 concepts · 100% from its dominant module or subject · subjects: 23DC4ESTOC

Context Free Grammars, Pushdown Automata, Regular Expressions and Languages, Introduction to Finite Automata, Introduction to Turing Machine, Applications of Context Free Grammars, Central Concepts of Automata Theory, Definition of the Pushdown Automaton, and 7 more

### 7. Operating Systems — core

15 concepts · 100% from its dominant module or subject · subjects: 23DC4PCOPS

CPU Scheduling- Basic concepts, Memory Management Strategies, Process Concept, Introduction to Operating Systems, Virtual Machines, Benefits and features, Building Blocks, Contiguous memory allocation, and 7 more

### 8. Computer Networks — core

15 concepts · 100% from its dominant module or subject · subjects: 23DS4PCCON

Data Link Layer, Network Layer, Transport Layer, Application Layer, Data Communications, DNS— The Internet’s Directory Service, Error Detection and Correction, Link Layer Addressing, and 7 more

### 9. Machine Learning — core

15 concepts · 100% from its dominant module or subject · subjects: 23DS4PCMLG

Ensemble Learning and Random Forests, Probabilistic Learning Bayesian Learning, Support Vector Machines, Machine Learning Landscape, Other Clustering Algorithms, Bagging and Pasting, Bayes Theorem and Concept Learning, Challenges of Machine Learning, and 7 more

### 10. Design and Analysis of Algorithms — core

14 concepts · 100% from its dominant module or subject · subjects: 23DC4PCDAA

Dynamic Programming, Merge sort, String Matching, Introduction to Algorithm, n-Queens Problem, Analysis of Algorithm Efficiency, Coin Problem, Exhaustive Search, and 6 more

### 11. Course content

3 concepts · 100% from its dominant module or subject · subjects: 22CS3AEFWD

A Introduction, Node JS, Under this project work

### 12. About the course

3 concepts · 100% from its dominant module or subject · subjects: 23DS4AEDVZ

About the course, During Cycle 1, Seaborn etc

## Do the clusters make sense?

- **Alignment with the syllabus.** 12 of 12 communities are at least 60% one module or subject, which is what you would expect if the hand-written relations follow the teaching order.
- **Communities spanning subjects:** 0. None, so every cluster sits inside one subject.
- **Single-concept communities:** 0. None, so every concept belongs to a group.

Re-run with `--resolution=0.8` for fewer, larger communities or `--resolution=1.4` for more, smaller ones, and `--seed=` to confirm the grouping is stable.

Full assignment for all 155 concepts: `data/processed/communities.csv`.

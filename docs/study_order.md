# What to study first — D14

Written from the concept graph, not from opinion. Every claim below comes from `data/processed/graph_export.json`: how many concepts depend on each one, and where it sits on the paths between topics.

## Start with these

They need nothing before them, and the most other concepts follow from them. If you are starting a subject cold, start here.

- **Data Communications** (Computer Networks) — 3 concepts build on it
- **Functional Units** (Computer Organization and Architecture) — 3 concepts build on it
- **Introduction To Data Structure** (Data Structures) — 3 concepts build on it
- **Introduction to AI** (Introduction to Artificial Intelligence) — 3 concepts build on it
- **Introduction to Algorithm** (Design and Analysis of Algorithms) — 3 concepts build on it
- **Introduction to Data Science** (Foundations of Data Science) — 3 concepts build on it
- **Introduction to Database Systems** (Database Management Systems) — 3 concepts build on it
- **Introduction to Finite Automata** (Theory of Computation) — 3 concepts build on it

## Do not skip these

These sit on the paths between topics. Miss one and the concepts beyond it stop making sense, even if the syllabus treats it as a small item.

- **CPU Scheduling- Basic concepts** (Operating Systems) — bridge score 0.0007, 3 concepts beyond it
- **Constraint propagation** (Introduction to Artificial Intelligence) — bridge score 0.0007, 3 concepts beyond it
- **Context Free Grammars** (Theory of Computation) — bridge score 0.0007, 3 concepts beyond it
- **Correlation Analysis** (Foundations of Data Science) — bridge score 0.0007, 3 concepts beyond it
- **Memory System** (Computer Organization and Architecture) — bridge score 0.0007, 3 concepts beyond it
- **Network Layer** (Computer Networks) — bridge score 0.0007, 3 concepts beyond it
- **Probabilistic Learning Bayesian Learning** (Machine Learning) — bridge score 0.0007, 3 concepts beyond it
- **Relation Algebra** (Database Management Systems) — bridge score 0.0007, 3 concepts beyond it

## Where one subject depends on another

These are easy to miss because they cross a timetable boundary: the concept you need was taught in a different subject.


## Order within each subject

Each step only needs the steps above it. Concepts on the same line can be learnt in any order.

### Full Stack Web development (22CS3AEFWD)

1. A Introduction
2. Node JS, Under this project work

### Introduction to Artificial Intelligence (23AI3PCIAI)

1. Introduction to AI
2. Foundations of Artificial Intelligence, Heuristic Search Strategies, History of Artificial Intelligence
3. A* algorithm, Best-first Search, Constraint propagation
4. Alpha-Beta Search, Back tracking search for CSPs, Logical Agents - Knowledge–based agents
5. Basic Probability Notation, Propositional logic, The Wumpus world
6. Baye’s Rule and its use, Inference using Full Joint Distributions

### Computer Organization and Architecture (23DC3ESCOA)

1. Functional Units
2. Basic Operational Concepts, Introduction to Assembly Language Concepts, Number Representation and Arithmetic Operations
3. Additional Instructions, Basic Input/Output, Memory System
4. Basic Concepts, Design of Fast Adders, Semiconductor RAM Memories
5. Basic Processing Unit, Bit-Pair Recoding of Multipliers, Multiplication of Unsigned Numbers
6. Instruction Execution, Some Fundamental Concepts

### Database Management Systems (23DC3PCDBM)

1. Introduction to Database Systems
2. An Example, Characteristics of Database approach, Entity Relation Model
3. Entity types, Relation Algebra, a sample Database Application
4. SELECT and PROJECT, Transaction Processing Concepts, Unary Relational Operations
5. Introduction to Transaction Processing, Storage Systems, Transaction and System Concepts
6. Overview of Physical Storage Media, Storage Interfaces

### Data Structures (23DC3PCDSC)

1. Introduction To Data Structure
2. Data Management concepts, Linear list, allocating a block of memory
3. Singly linked list implementation, array representations of stacks, circularly linked lists- insertion
4. and function call tracing, postfix expression evaluation, tree representation
5. Balanced Trees, Binary tree, properties of trees
6. AVL Trees, Splay trees

### Theory of Computation (23DC4ESTOC)

1. Introduction to Finite Automata
2. Central Concepts of Automata Theory, Deterministic Finite Automata (DFA), Regular Expressions and Languages
3. Context Free Grammars, Finite Automata and Regular Expressions, Regular Expressions
4. Applications of Context Free Grammars, Parse trees, Pushdown Automata
5. Definition of the Pushdown Automaton, Introduction to Turing Machine, The Languages of a PDA
6. Problems That Computers Cannot Solve, The Turing Machine

### Design and Analysis of Algorithms (23DC4PCDAA)

1. Introduction to Algorithm
2. Analysis of Algorithm Efficiency, Fundamentals of Algorithmic Problem Solving, String Matching
3. Exhaustive Search, Knapsack Problem, Merge sort
4. Dynamic Programming, Heaps and Heap sort, Horner’s Rule
5. Coin Problem, The Knapsack Problem, n-Queens Problem
6. Subset-Sum Problem

### Operating Systems (23DC4PCOPS)

1. Introduction to Operating Systems
2. Operating System operations, Process Concept, What operating systems do
3. CPU Scheduling- Basic concepts, Operations on Processes, Process Scheduling
4. Memory Management Strategies, Scheduling algorithms, Scheduling criteria
5. Contiguous memory allocation, Structure of page table, Virtual Machines
6. Benefits and features, Building Blocks

### Foundations of Data Science (23DS3PCFDS)

1. Introduction to Data Science
2. Describing Data science, Statistics & Probability, The data science Venn diagram
3. Correlation Analysis, Obtaining data, Sampling Data
4. Dealing with missing data, Types of correlation, correlation coefficient
5. Data Analytics on Text, Entropy based techniques, single and multiple data imputation
6. Cleaning and Parsing, Text Mining

### Data Visualization using Tools (23DS4AEDVZ)

1. About the course
2. During Cycle 1, Seaborn etc

### Computer Networks (23DS4PCCON)

1. Data Communications
2. Data Link Layer, Network Models, Network Types
3. Error Detection and Correction, Link Layer Addressing, Network Layer
4. Network Layer Services, Packet Switching, Transport Layer
5. Application Layer, Transport Layer Protocols, User Datagram Protocol
6. DNS— The Internet’s Directory Service, Standard Client Server Protocols

### Machine Learning (23DS4PCMLG)

1. Machine Learning Landscape
2. Challenges of Machine Learning, Support Vector Machines, Types of Machine Learning
3. Linear SVM, Non Linear SVM, Probabilistic Learning Bayesian Learning
4. Bayes Theorem and Concept Learning, Ensemble Learning and Random Forests, Maximum Likelihood
5. Bagging and Pasting, Other Clustering Algorithms, Voting Classifiers
6. Gaussian Mixtures – Anomaly Detection, Selecting Clustering

## How to read this

**Bridge score** is betweenness centrality: how often a concept lies on the shortest path between two others. A high score means it carries traffic between topics rather than just having many neighbours.

**A caution.** Only Artificial Intelligence and Machine Learning have concepts drawn from the syllabus PDFs. The relations for the other eight subjects were written by hand from standard course content, so the ordering there is a reasonable default rather than a finding. Check it against the real syllabus before quoting it.

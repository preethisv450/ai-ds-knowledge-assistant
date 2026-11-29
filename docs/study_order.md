# What to study first — D14

Written from the concept graph, not from opinion. Every claim below comes from `data/processed/graph_export.json`: how many concepts depend on each one, and where it sits on the paths between topics.

## Start with these

They need nothing before them, and the most other concepts follow from them. If you are starting a subject cold, start here.

- **Foundations of Artificial Intelligence** (Introduction to Artificial Intelligence) — 10 concepts build on it
- **What operating systems do** (Operating Systems) — 10 concepts build on it
- **Characteristics of Database approach** (Database Management Systems) — 9 concepts build on it
- **Data Communications** (Computer Networks) — 9 concepts build on it
- **Describing Data science** (Foundations of Data Science) — 9 concepts build on it
- **Types of Machine Learning** (Machine Learning) — 9 concepts build on it
- **During Cycle 1** (Data Visualization using Tools) — 8 concepts build on it
- **Data Management concepts** (Data Structures) — 7 concepts build on it

## Do not skip these

These sit on the paths between topics. Miss one and the concepts beyond it stop making sense, even if the syllabus treats it as a small item.

- **Addition and Subtraction of Signed Numbers** (Computer Organization and Architecture) — bridge score 0.0003, 10 concepts beyond it
- **Semiconductor RAM Memories** (Computer Organization and Architecture) — bridge score 0.0003, 7 concepts beyond it
- **Types of correlation** (Foundations of Data Science) — bridge score 0.0003, 10 concepts beyond it
- **Unary Relational Operations** (Database Management Systems) — bridge score 0.0003, 10 concepts beyond it
- **Introduction to Transaction Processing** (Database Management Systems) — bridge score 0.0003, 7 concepts beyond it
- **single and multiple data imputation** (Foundations of Data Science) — bridge score 0.0003, 10 concepts beyond it
- **CPU Scheduling- Basic concepts** (Operating Systems) — bridge score 0.0003, 10 concepts beyond it
- **Context Free Grammars** (Theory of Computation) — bridge score 0.0003, 10 concepts beyond it

## Where one subject depends on another

These are easy to miss because they cross a timetable boundary: the concept you need was taught in a different subject.


## Order within each subject

Each step only needs the steps above it. Concepts on the same line can be learnt in any order.

### Full Stack Web development (22CS3AEFWD)

1. integrate with databases and external services
2. BENGALURU-19 Autonomous Institute, Node JS, Under this project work, during Class/Lab hours as per the allotment, innovative solutions

### Introduction to Artificial Intelligence (23AI3PCIAI)

1. Foundations of Artificial Intelligence
2. Best-first Search, Breadth First Search, Concept of rationality, Depth First Search, Example problems, History of Artificial Intelligence, Intelligent Agents – Agents and Environments, Problems solving Agents, Searching for solutions, Uniformed Search strategies – Uniform cost search
3. Constraint propagation, Genetic Algorithms, Heuristic Functions Local Search & Optimization, Hill Climbing
4. Alpha-Beta Search, Back tracking search for CSPs, Logical Agents - Knowledge–based agents, Partially observable games, Stochastic games
5. Backward Chaining, First Order Logic - Representation Revisited, Forward Chaining, Propositional logic, Quantifying Uncertainty - Acting under Uncertainty, Reasoning patterns in Propositional Logic, Syntax and Semantics of First Order logic, Using First Order logic
6. Artificial Intelligence Stuart J, BENGALURU-19 Autonomous Institute, Basic Probability Notation, Baye’s Rule and its use, Inference using Full Joint Distributions, Wumpus World Revisited

### Computer Organization and Architecture (23DC3ESCOA)

1. Functional Units
2. Addressing Modes, Basic Operational Concepts, Introduction to Assembly Language Concepts, Memory Locations and Addresses, Memory Operations, Number Representation and Arithmetic Operations, Stored program concept
3. Accessing I/O Devices, Additional Instructions, Basic Input/Output, Bus Operation, Bus Structure, Semiconductor RAM Memories
4. Addition and Subtraction of Signed Numbers, Cache Memories, Direct Memory Access, Mapping Functions, Memory Hierarchy, Read- only Memories, Virtual Memory
5. Arithmetic Operations on Floating- Point Numbers, Bit-Pair Recoding of Multipliers, Carry-Save Addition of Summands, Design of Fast Adders, Floating- Point Numbers and Operations, Instruction Execution, Integer Division, Multiplication of Signed Numbers Fast Multiplication, Multiplication of Unsigned Numbers, Summand Addition Tree using 3-2 Reducers
6. Computers with Distributed Memory Organization, Computers with Shared Memory Organization, Flynn’s Taxonomy of Parallel Architectures, Hardware Components, Hardwired Control Parallel Computer Architecture, Instruction Fetch and Execution Steps, Memory Organization of Parallel Computers, Processor Architecture and Technology Trends, Thread-Level Parallelism

### Database Management Systems (23DC3PCDBM)

1. Characteristics of Database approach
2. Additional features of SQL, Advantages of using DBMS approach, Basic retrieval queries in SQL, Data models, Database System Concepts and Architecture, Delete and Update statements in SQL, Entity types, Schemas and instances, Three schema architecture
3. Attributes and Keys, ER Diagrams, Entity Sets, Refining the ER Design, Relationship Sets, Relationship Types, Relationship Types of Degree Higher than two, Roles and Structural Constraints, Unary Relational Operations, Weak Entity types
4. Additional Relational Operations, Binary Relational Operations, Examples of Queries in Relational Algebra, Functional Dependencies, Informal Design Guidelines for Relation Schemas, Introduction to Transaction Processing, JOIN and DIVISION, Normal Forms Based on Primary Keys, Relational Algebra Operations from Set Theory, SELECT and PROJECT
5. Characterizing Schedules Based on Recoverability, Characterizing Schedules Based on Serializability, Desirable Properties of Transactions, Overview of Physical Storage Media, Transaction Support in SQL, Transaction and System Concepts, Two-Phase Locking Techniques for Concurrency Control
6. B+-Tree Extensions, B+-Tree Index Files, Disk-Block Access, Flash Memory, Hash Indices, Magnetic Disks, Multiple-Key Access, Ordered Indices, Storage Interfaces

### Data Structures (23DC3PCDSC)

1. Data Management concepts
2. Data types – primitive and non-primitive, Free Altering the size of memory, Releasing the used space, Singly linked list implementation, Structures and pointers Dynamic memory allocation, allocating a block of memory, allocating multiple blocks of memory
3. Manipulation of polynomials (addition), array representations of stacks, circularly linked lists- insertion, deletion and searching operations, deletion and searching operations on linear list, doubly linked list implementation, maintaining directory of names, representing sparse matrices
4. Applications of Queues, Stack and queue implementation using linked lists, circular queue, double ended queues, linear queue operations, postfix expression evaluation, priority queues, stack applications - infix to postfix conversion, tree representation
5. AVL Trees, Binary Search Tree operations and its implementation, Binary tree, Binary tree representation, applications of trees, binary tree implementation, binary tree properties, binary tree traversals, properties of trees
6. BENGALURU-19 Autonomous Institute, Fundamentals of Data Structures in C Horowitz, Red- Black Trees – Definitions, Rotation and other basic operations, Splay trees

### Theory of Computation (23DC4ESTOC)

1. Central Concepts of Automata Theory
2. Deterministic Finite Automata (DFA), Finite Automata with Epsilon Transition, NP Problems solvable in Polynomial Time, Nondeterministic Finite Automata (NFA), Regular Expressions, Satisfiability Problem
3. Applications of Regular Expressions, Closure Properties of Regular Languages, Context Free Grammars, Equivalence and Minimization of Automata, Finite Automata and Regular Expressions, Proving Languages Not to Be Regular
4. Ambiguity in Grammars and Languages, Applications of Context Free Grammars, Chomsky Normal Form, Computing the Generating and Reachable Symbols, Definition of the Pushdown Automaton, Eliminating Epsilon Productions, Eliminating Unit Productions, Eliminating Useless Symbols, Greibach Normal form, Parse trees
5. Closure Properties of Context Free Languages, Deterministic Pushdown Automata, Equivalence of PDA’s and CFG’s, Problems That Computers Cannot Solve
6. Definition of Post Correspondence Problem, Extensions to the Basic Turing Machine, Hop croft, Introduction to Automata Theory, Languages and Computation John E, Programming Techniques for Turing Machines, Rajeev Motwani, Restricted Turing Machines, Turing Machines and Computers

### Design and Analysis of Algorithms (23DC4PCDAA)

1. Introduction to Algorithm
2. Analysis of Algorithm Efficiency, Asymptotic Notations and Basic Efficiency Classes, Fundamentals of Algorithmic Problem Solving, Mathematical Analysis of Non Recursive Algorithm, Mathematical Analysis of Recursive Algorithms, String Matching
3. Algorithms for Generating Combinatorial Objects, Assignment Problem, Binary Search, Decrease by-a- Constant-Factor Algorithms, Depth-First Search and Breadth- FirstSearch, Exhaustive Search, Generating Permutations, Knapsack Problem, Merge sort, Topological Sorting
4. Boyer-Moore Algorithm, Coin Problem, Heaps and Heap sort, Horner’s Rule, Horspool Algorithm, Space and Time Tradeoffs
5. Dijkstra’s Algorithm, Greedy Technique, Huffman Trees, Prim’s Algorithm, Warshall’s and Floyd’s Algorithms, n-Queens Problem
6. Approximation Algorithms, NP- completeness and reducibility, NP-Complete Problems, Polynomial time, Polynomial-time verification, Subset-Sum Problem, Traveling Salesman Problem

### Operating Systems (23DC4PCOPS)

1. What operating systems do
2. Memory management, Operating System Services, Operating System design and implementation, Operating System operations, Operating System structure, Process Concept, Process management, Protection and security System Structures, Storage management, System calls
3. CPU Scheduling- Basic concepts, Implicit Threading, Inter-process Communication, Multi-core Programming, Multithreading Models, Operations on Processes, Process Scheduling, Process Synchronization-Background, Synchronization hardware, Threading Issues
4. Contiguous memory allocation, Deadlock avoidance, Deadlock characterization, Deadlock detection and recovery from deadlock, Deadlock prevention, Methods for handling deadlocks, Multiple-Processor scheduling, Scheduling algorithms, Scheduling criteria, System Model
5. Benefits and features, Demand paging, Page replacement, Structure of page table, Virtual Memory Management- Background
6. BENGALURU-19 Autonomous Institute, Building Blocks, Greg Gagne 2, Operating System, Operating System Concepts Abraham Silberschatz, Protection Rings Case Study, Types of Virtual Machines and their implementations, Virtualization and Operating System Components

### Foundations of Data Science (23DS3PCFDS)

1. Describing Data science
2. Bonferroni’s Principle, Data science case studies Types of Data, Defining research goals, Obtaining data, Python for Data Science, Rhine’s paradox, interval and ratio Total information awareness, quantitative versus qualitative data, structured versus unstructured data
3. Conducting a hypothesis test, Confidence intervals, Hypothesis Tests, One sample t-tests, Points estimates, Sampling Data, Sampling distributions, Statistical measures, Types of correlation, empirical rule
4. Linear Regression, Logistic Regression, Multilinear Regression,p-values, Multinomial logistic regression, Receiver Operating Characteristic, Regression Analysis, Simple Linear Regression, Time-Series Model, correlation coefficient, single and multiple data imputation
5. Cleaning and Parsing, Computing Eigenvalues and Eigenvectors, Correcting inconsistent data, Eigenvalues and Eigenvectors of Symmetric Matrices:Definitions, Entity resolution, Entropy based techniques, Fellegi-Sunter Model Dimensionality Reduction, Finding Eigenpairs by Power Iteration, Monte Carlo and MCMC simulations, Pairwise Matching
6. BENGALURU-19 Autonomous Institute, Major components of NLP, Part-of-Speech Tagging, Text Analytics Pipeline, Text Mining, stages of NLP

### Data Visualization using Tools (23DS4AEDVZ)

1. During Cycle 1
2. Data Analysis and Visualization Using Python, Dimitry Foures, Google Data Studio etc, In Cycle 2, Pro Tableau, Python Data Visualization Cookbook Igor Milovanović, Seaborn etc, Sossama Embarak Apress 2018 2

### Computer Networks (23DS4PCCON)

1. Data Communications
2. Circuit Switched Networks, Data and signals Digital Transmission, Link Layer Addressing, Network Models, Network Types, Packet Switching, Physical Layer, Protocol Layering, Reference Models
3. Block Coding, Cyclic Codes, DLC Services, Data Link Control, Data-Link Layer Protocols, Error Detection and Correction, Media Access Control, Network Layer Services
4. IPV4 Addresses, Internet Protocol, Internet Structure, Network Layer Performance, Network Layer Protocols, Routing algorithms, Transport Layer Protocols, Unicast Routing, Unicast routing protocols
5. Standard Client Server Protocols, Transmission Control Protocol, User Datagram Protocol
6. Computer Networks Andrew S, DNS— The Internet’s Directory Service, David J, Peterson and Bruce S

### Machine Learning (23DS4PCMLG)

1. Types of Machine Learning
2. Appropriate problems for decision tree learning, Basic decision tree learning algorithm, CART Training algorithm, Challenges of Machine Learning, Decision tree representation, Issues in Decision tree learning, Linear SVM, Supervised Learning Decision Tree Learning, Testing and Validating
3. Bayes Theorem and Concept Learning, Instance Based Learning, Non Linear SVM, SVM Regression, Under the Hood, k-Nearest Neighbor learning
4. Bayes Optimal Classifier, Bayesian Belief Network, EM Algorithm, Gibbs Algorithm, Maximum Likelihood, Minimum Description Length Principle, Naïve Bayes Classifier, Voting Classifiers
5. Bagging and Pasting, Random Forests, Random Patches and Random Subspaces, Unsupervised Learning Techniques Clustering – Kmeans
6. BENGALURU-19 Autonomous Institute, Bayesian Gaussian Mixture Models, Gaussian Mixtures – Anomaly Detection, Learning Task, Machine Learning Tom M, Markov Decision Process, Other Clustering Algorithms, Selecting Clustering

## How to read this

**Bridge score** is betweenness centrality: how often a concept lies on the shortest path between two others. A high score means it carries traffic between topics rather than just having many neighbours.

**A caution.** Only Artificial Intelligence and Machine Learning have concepts drawn from the syllabus PDFs. The relations for the other eight subjects were written by hand from standard course content, so the ordering there is a reasonable default rather than a finding. Check it against the real syllabus before quoting it.

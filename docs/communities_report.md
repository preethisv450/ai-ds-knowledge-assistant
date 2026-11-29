# Concept communities — D13

Method: Louvain (Blondel et al. 2008), run with `networkx.community.louvain_communities` on the undirected form of the concept graph, weighted by relation strength, seed 42, resolution 1.0.

- Communities found: **19**
- Modularity: **0.915**
- Concepts: 406 across 394 relations

Modularity above about 0.3 means the clustering found real structure rather than splitting an evenly connected graph at random.

## Communities

### 1. Theory of Computation — core

36 concepts · 100% from its dominant module or subject · subjects: 23DC4ESTOC

Context Free Grammars, Problems That Computers Cannot Solve, Regular Expressions, Central Concepts of Automata Theory, Definition of the Pushdown Automaton, Ambiguity in Grammars and Languages, Applications of Context Free Grammars, Applications of Regular Expressions, and 28 more

### 2. Introduction to Artificial Intelligence — core

34 concepts · 100% from its dominant module or subject · subjects: 23AI3PCIAI

Foundations of Artificial Intelligence, Logical Agents - Knowledge–based agents, Quantifying Uncertainty - Acting under Uncertainty, Constraint propagation, Best-first Search, Alpha-Beta Search, Artificial Intelligence Stuart J, BENGALURU-19 Autonomous Institute, and 26 more

### 3. Computer Networks — core

34 concepts · 100% from its dominant module or subject · subjects: 23DS4PCCON

Network Layer Services, Data Communications, Link Layer Addressing, Standard Client Server Protocols, Transport Layer Protocols, Block Coding, Circuit Switched Networks, Computer Networks Andrew S, and 26 more

### 4. Database Management Systems — core

27 concepts · 100% from its dominant module or subject · subjects: 23DC3PCDBM

Unary Relational Operations, Overview of Physical Storage Media, Introduction to Transaction Processing, Additional Relational Operations, B+-Tree Extensions, B+-Tree Index Files, Binary Relational Operations, Characterizing Schedules Based on Recoverability, and 19 more

### 5. Foundations of Data Science — core

27 concepts · 100% from its dominant module or subject · subjects: 23DS3PCFDS

Types of correlation, single and multiple data imputation, Cleaning and Parsing, BENGALURU-19 Autonomous Institute, Computing Eigenvalues and Eigenvectors, Correcting inconsistent data, Eigenvalues and Eigenvectors of Symmetric Matrices:Definitions, Entity resolution, and 19 more

### 6. Data Structures — core

24 concepts · 100% from its dominant module or subject · subjects: 23DC3PCDSC

array representations of stacks, Singly linked list implementation, Data Management concepts, Applications of Queues, Data types – primitive and non-primitive, Free Altering the size of memory, Manipulation of polynomials (addition), Releasing the used space, and 16 more

### 7. Operating Systems — core

24 concepts · 100% from its dominant module or subject · subjects: 23DC4PCOPS

CPU Scheduling- Basic concepts, Benefits and features, Contiguous memory allocation, BENGALURU-19 Autonomous Institute, Building Blocks, Deadlock avoidance, Deadlock characterization, Deadlock detection and recovery from deadlock, and 16 more

### 8. Machine Learning — core

21 concepts · 100% from its dominant module or subject · subjects: 23DS4PCMLG

Bayes Theorem and Concept Learning, Unsupervised Learning Techniques Clustering – Kmeans, Voting Classifiers, BENGALURU-19 Autonomous Institute, Bagging and Pasting, Bayes Optimal Classifier, Bayesian Belief Network, Bayesian Gaussian Mixture Models, and 13 more

### 9. Computer Organization and Architecture — core

20 concepts · 100% from its dominant module or subject · subjects: 23DC3ESCOA

Semiconductor RAM Memories, Functional Units, Introduction to Assembly Language Concepts, Accessing I/O Devices, Additional Instructions, Addressing Modes, Basic Input/Output, Basic Operational Concepts, and 12 more

### 10. Computer Organization and Architecture — core

20 concepts · 100% from its dominant module or subject · subjects: 23DC3ESCOA

Addition and Subtraction of Signed Numbers, Instruction Execution, Arithmetic Operations on Floating- Point Numbers, Bit-Pair Recoding of Multipliers, Carry-Save Addition of Summands, Computers with Distributed Memory Organization, Computers with Shared Memory Organization, Design of Fast Adders, and 12 more

### 11. Operating Systems — core

20 concepts · 100% from its dominant module or subject · subjects: 23DC4PCOPS

Process Concept, What operating systems do, Implicit Threading, Inter-process Communication, Memory management, Multi-core Programming, Multithreading Models, Operating System Services, and 12 more

### 12. Design and Analysis of Algorithms — core

20 concepts · 100% from its dominant module or subject · subjects: 23DC4PCDAA

n-Queens Problem, Coin Problem, Merge sort, Approximation Algorithms, Boyer-Moore Algorithm, Dijkstra’s Algorithm, Greedy Technique, Heaps and Heap sort, and 12 more

### 13. Database Management Systems — core

19 concepts · 100% from its dominant module or subject · subjects: 23DC3PCDBM

Entity types, Characteristics of Database approach, Additional features of SQL, Advantages of using DBMS approach, Attributes and Keys, Basic retrieval queries in SQL, Data models, Database System Concepts and Architecture, and 11 more

### 14. Foundations of Data Science — core

19 concepts · 100% from its dominant module or subject · subjects: 23DS3PCFDS

Obtaining data, Describing Data science, Bonferroni’s Principle, Conducting a hypothesis test, Confidence intervals, Data science case studies Types of Data, Defining research goals, Hypothesis Tests, and 11 more

### 15. Brute-Force

16 concepts · 62% from its dominant module or subject · subjects: 23DC4PCDAA

String Matching, Introduction to Algorithm, Algorithms for Generating Combinatorial Objects, Analysis of Algorithm Efficiency, Assignment Problem, Asymptotic Notations and Basic Efficiency Classes, Binary Search, Decrease by-a- Constant-Factor Algorithms, and 8 more

### 16. Trees

15 concepts · 60% from its dominant module or subject · subjects: 23DC3PCDSC

tree representation, AVL Trees, BENGALURU-19 Autonomous Institute, Binary Search Tree operations and its implementation, Binary tree, Binary tree representation, Fundamentals of Data Structures in C Horowitz, Red- Black Trees – Definitions, and 7 more

### 17. Machine Learning Landscape

15 concepts · 60% from its dominant module or subject · subjects: 23DS4PCMLG

Types of Machine Learning, Linear SVM, Appropriate problems for decision tree learning, Basic decision tree learning algorithm, CART Training algorithm, Challenges of Machine Learning, Decision tree representation, Instance Based Learning, and 7 more

### 18. About the course

9 concepts · 100% from its dominant module or subject · subjects: 23DS4AEDVZ

During Cycle 1, Data Analysis and Visualization Using Python, Dimitry Foures, Google Data Studio etc, In Cycle 2, Pro Tableau, Python Data Visualization Cookbook Igor Milovanović, Seaborn etc, and 1 more

### 19. Course content

6 concepts · 100% from its dominant module or subject · subjects: 22CS3AEFWD

integrate with databases and external services, BENGALURU-19 Autonomous Institute, Node JS, Under this project work, during Class/Lab hours as per the allotment, innovative solutions

## Do the clusters make sense?

- **Alignment with the syllabus.** 19 of 19 communities are at least 60% one module or subject, which is what you would expect if the hand-written relations follow the teaching order.
- **Communities spanning subjects:** 0. None, so every cluster sits inside one subject.
- **Single-concept communities:** 0. None, so every concept belongs to a group.

Re-run with `--resolution=0.8` for fewer, larger communities or `--resolution=1.4` for more, smaller ones, and `--seed=` to confirm the grouping is stable.

Full assignment for all 406 concepts: `data/processed/communities.csv`.

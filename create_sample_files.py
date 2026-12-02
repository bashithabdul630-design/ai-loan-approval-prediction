import os

os.makedirs("data/sample_documents", exist_ok=True)

# 1. DBMS Notes TXT
dbms_content = """=====================================================
SUBJECT: DATABASE MANAGEMENT SYSTEMS (DBMS)
UNIT 2: RELATIONAL DATABASE NORMALIZATION & TRANSACTIONS
=====================================================

1. DATABASE NORMALIZATION OVERVIEW
Normalization is a systematic technique of decomposing database tables to eliminate data redundancy and prevent insertion, update, and deletion anomalies.

Normal Forms Hierarchy:
- First Normal Form (1NF): Eliminates repeating groups and multi-valued attributes; ensures all domain values are atomic.
- Second Normal Form (2NF): Must be in 1NF. Eliminates partial functional dependencies; every non-prime attribute must depend fully on the primary key.
- Third Normal Form (3NF): Must be in 2NF. Eliminates transitive dependencies; no non-prime attribute should depend on another non-prime attribute.
- Boyce-Codd Normal Form (BCNF): A stricter variant of 3NF. For every functional dependency X -> Y, X must be a super key.

2. TRANSACTION ACID PROPERTIES
A transaction is a logical unit of work in a DBMS. It must satisfy ACID properties:
- Atomicity: All operations in a transaction execute completely or none execute.
- Consistency: The database transforms from one valid consistent state to another.
- Isolation: Concurrent transactions execute independently without interfering with each other.
- Durability: Committed transactions persist permanently in storage even during hardware failures.
"""

with open("data/sample_documents/DBMS_Notes.txt", "w", encoding="utf-8") as f:
    f.write(dbms_content)

# 2. Operating Systems Notes TXT
os_content = """=====================================================
SUBJECT: OPERATING SYSTEMS (OS)
UNIT 3: PROCESS SCHEDULING & DEADLOCK MANAGEMENT
=====================================================

1. CPU SCHEDULING ALGORITHMS
Process scheduling is an essential OS function that allocates CPU time among competing processes:

- First-Come, First-Served (FCFS): Non-preemptive scheduling in order of process arrival time. Simple but suffers from Convoy Effect.
- Shortest Job First (SJF): Selects process with shortest burst time. Optimal minimum average waiting time, but can cause starvation of long processes.
- Round Robin (RR): Preemptive scheduling using fixed time quantum slices. Fair and suitable for time-sharing systems.
- Priority Scheduling: CPU is allocated to highest priority process. Aging technique prevents starvation.

2. DEADLOCK CONDITIONS
A deadlock occurs when processes are blocked waiting for resources held by each other. Four Coffman conditions must hold simultaneously:
1. Mutual Exclusion: At least one resource must be held in a non-shareable mode.
2. Hold and Wait: A process holding a resource can request additional resources held by others.
3. No Preemption: Resources cannot be forcibly taken from a process.
4. Circular Wait: A closed chain of processes exists where each process waits for a resource held by the next process.
"""

with open("data/sample_documents/Operating_Systems_Notes.txt", "w", encoding="utf-8") as f:
    f.write(os_content)

print("Sample educational notes created successfully in data/sample_documents/")

---
title: Database Transactions
tags: [concept, cs, databases]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Database Transactions

A transaction groups several reads and writes into a logical unit that either succeeds completely or fails completely. Transactions simplify error handling and concurrency control, at a cost in performance and scalability.

## ACID

**Atomicity**: either all writes in a transaction happen, or none. Not about concurrency (that's isolation). Better term: "abortability" - if transaction fails partway through, all partial changes are rolled back.

**Consistency**: the database is always in a "valid state" (satisfying application-defined invariants). Actually a property of the application, not the database. C in ACID was added to make the acronym work.

**Isolation**: concurrently executing transactions are isolated from each other - each transaction appears to run as if it's the only one. "Serializability" is the strongest form. Often relaxed for performance.

**Durability**: once a transaction has committed, its data will not be lost even if hardware fails. Requires write to non-volatile storage (disk). In a replicated system: data copied to multiple nodes before commit acknowledged.

## Weak Isolation Levels

True serializability is expensive. In practice, databases offer weaker levels:

### Read Committed (Most Common Default)

Guarantees:
1. No dirty reads: only see data that has been committed (not in-flight writes from other transactions)
2. No dirty writes: only overwrite data that has been committed

Implementation: row-level locks for writes (hold until commit). For reads: keep old committed value + new value being written; readers see old value until write commits.

### Snapshot Isolation / Repeatable Read

Each transaction sees a consistent snapshot of the database as of when the transaction started. Used by PostgreSQL, MySQL InnoDB, Oracle, SQL Server. Often called "repeatable read" by vendors.

Prevents: read skew (reading different rows at different points in time within a transaction and seeing inconsistent state). Important for long-running transactions (analytics queries, backups).

Implementation: MVCC (Multi-Version Concurrency Control). Each row can have multiple versions tagged with the transaction ID that wrote them. A transaction sees the version that was committed before its start time and not yet deleted.

Writers never block readers; readers never block writers. Write-write conflicts still use locks.

### Preventing Lost Updates

Two transactions read a value, modify it, write it back. The second write loses the first's changes.

Solutions:
- **Atomic operations**: `UPDATE counter SET value = value + 1` - executed atomically by the database (acquire lock, read, modify, write, release)
- **Explicit locking**: `SELECT ... FOR UPDATE`
- **Compare-and-set (CAS)**: `UPDATE ... WHERE value = old_value` - fails if value changed
- **Automatic detection**: database detects lost updates during concurrent execution and aborts one transaction (PostgreSQL does this in snapshot isolation)

### Write Skew and Phantoms

**Write skew**: two transactions read the same objects, each makes a decision based on the read, and each writes to *different* objects. Isolated, each write seems fine; together they violate a constraint.

Example: two doctors on call. Both check (read) that at least 2 are on call. Both decide to go off call (write). End state: 0 doctors on call. Neither modified the same row, so no "lost update" - but the application invariant is violated.

**Phantom**: a write in one transaction changes the result of a search query in another. Write skew with phantoms is the hardest problem in isolation. Fixing it requires either serializable isolation or materializing conflicts (adding lock rows for not-yet-existing objects).

## Serializability

The strongest isolation: transactions appear to execute in some serial order (one after another, no overlap), even if they actually execute concurrently.

### Actual Serial Execution

Just run one transaction at a time in a single thread. Possible if transactions are fast and dataset fits in memory. Redis uses this model. To handle multiple clients: stored procedures (entire transaction sent to DB as a stored proc; no client round-trips during execution).

Good for: high contention, simple key-value workloads. Bad for: long transactions, transactions that need to wait for I/O.

### Two-Phase Locking (2PL)

Classic algorithm (used by MySQL InnoDB, older PostgreSQL). Two phases:
1. **Growing phase**: transaction acquires locks (shared lock for reads, exclusive lock for writes)
2. **Shrinking phase**: after any lock is released, no new locks can be acquired

Readers and writers can block each other (unlike snapshot isolation where readers don't block). Prevents all write skew. High overhead from lock management.

**Predicate locks**: lock on all objects matching a condition (e.g., all bookings in meeting room X between 12:00 and 13:00) - even objects that don't exist yet (prevents phantoms). Expensive; databases use **index-range locks** (approximate predicate lock on a range of an index).

**Deadlocks**: two transactions each waiting for the other's lock. Detected automatically; one transaction aborted and retried.

### Serializable Snapshot Isolation (SSI)

Optimistic concurrency: let transactions proceed without blocking; detect and abort conflicting transactions at commit time.

Based on snapshot isolation + tracking of potentially dangerous patterns:
- Detecting reads of stale MVCC data (write happened after transaction's snapshot)
- Detecting reads that are premises for writes (if the premise changes after the read, the write may be invalid)

Used by PostgreSQL (since 9.1), FoundationDB, CockroachDB. Better performance than 2PL under low contention; higher abort rate under high contention.

## Distributed Transactions

Two-phase commit (2PC) extends atomicity to multiple nodes. See [[Distributed Systems Fundamentals]] for 2PC details and its failure modes (coordinator crash creating in-doubt transactions).

**XA Transactions**: cross-platform standard for 2PC across heterogeneous systems (different databases, message queues). Widely supported but limited in practice (coordinator is a single point of failure, performance overhead).

## Connections
- [[Distributed Systems Fundamentals]] - 2PC, consensus, linearizability
- [[Data Replication]] - replication interacts with transactions (multi-leader conflict resolution vs transactions)
- [[Storage Engines]] - MVCC is implemented at the storage engine level
- [[Source: Designing Data-Intensive Applications]] - primary source

---
title: Distributed Systems Fundamentals
tags: [concept, cs, databases, distributed-systems]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Distributed Systems Fundamentals

The hard problems that arise when moving from a single machine to multiple machines: unreliable networks, unreliable clocks, partial failures, and the fundamental limits of what can be known in a distributed system.

## Partial Failures

In a single machine, a failure is total: the machine either works or it doesn't. In a distributed system, a subset of components can fail while others continue - **partial failure**. This is nondeterministic: you cannot tell from the outside whether a request succeeded (network dropped the response), is still processing (slow), or the node failed.

This is the fundamental difficulty of distributed computing. A message sent over a network may: arrive, be lost, arrive delayed, arrive multiple times (retried), arrive but response is lost, arrive but node is slow.

## Unreliable Networks

Standard IP networks provide **no guarantees** about delivery or timing (asynchronous packet networks). Packet may be lost; router queue may overflow; server may be paused by GC or preemption; response may be delayed indefinitely.

The only way to detect a failure is a **timeout** - but a timeout only tells you "I didn't hear back within time T." It doesn't tell you what happened:
- Node crashed
- Node is live but slow (GC pause, system overloaded)
- Network failed in one direction only (request arrived, response lost)
- Request never arrived

**Detecting failures**: some feedback (TCP RST/FIN, icmp port unreachable) can confirm a process is dead, but not always available. Service-level heartbeats + timeouts are the universal mechanism.

**Synchronous vs asynchronous networks**: telephone circuit switching gives bounded latency (guaranteed bandwidth). TCP/IP packet switching shares bandwidth opportunistically - better for burst traffic, but no latency guarantees. The internet's design choice means distributed systems cannot assume bounded delays.

## Unreliable Clocks

Distributed systems need clocks for: timeouts, log ordering, cache expiry, metrics, and business logic (event ordering).

**Time-of-day clocks** (NTP-synchronized wall clock): return current datetime. NTP sync can jump forward or backward. On Google's systems, NTP keeps clocks to within ~10ms on same datacenter; GPS to ~1ms. Not monotonic.

**Monotonic clocks**: always move forward; measure elapsed duration. Not comparable across machines. Use these for measuring durations (timeouts, performance).

**Problems with synchronized clocks**:
- NTP sync can be off by tens of milliseconds or more
- Leap seconds can cause time jumps
- If you use timestamps to order events across machines, events can appear in wrong order due to clock skew
- Last-write-wins (LWW) conflict resolution using timestamps is unreliable

**Google Spanner's TrueTime**: exposes clock uncertainty as a range [earliest, latest]. Spanner waits out the uncertainty window before committing, ensuring global causality. Requires GPS/atomic clock hardware.

**Process pauses**: a thread can be paused for arbitrary duration by: OS scheduling, GC stop-the-world, VM migration, disk I/O, paging. During a pause, the node doesn't know time has passed - it wakes up and acts on stale information.

Consequence: a leader holding a lease must check the lease hasn't expired *after* checking the clock, but between those two instructions a pause could occur. **Fencing tokens** (monotonically increasing token from lock service) are the safe solution: storage server rejects writes with older tokens.

## The Truth Is Defined by Majority

A node cannot trust its own judgment about being alive or leader - its network might be faulty, causing others to declare it dead. In distributed systems, **truth is determined by quorum** (majority vote).

**Split brain**: two nodes both believe they are leader. Must prevent this. Solutions:
- Paxos/Raft consensus ensures only one leader at a time
- STONITH (Shoot The Other Node In The Head): power off other potential leader

**Byzantine faults**: nodes that lie (send incorrect/malicious data), not just crash. Byzantine-fault-tolerant (BFT) consensus requires 3f+1 nodes to tolerate f faulty nodes. Generally not needed in datacenter environments (trust the hardware). Relevant in blockchain/peer-to-peer systems.

**Byzantine generals problem**: n generals must agree on an attack/retreat plan, but some may be traitors sending conflicting messages. Solvable only if fewer than 1/3 of nodes are traitors.

## Consistency Models

A consistency model specifies what an application can expect from a database's behavior across concurrent reads and writes.

### Linearizability (Strong Consistency)

The strongest consistency model for single-object operations. Linearizability makes a distributed system **appear as if there's only one copy of the data and all operations are atomic**.

Formally: every operation appears to take effect instantaneously at some point between its invocation and response. Once a write completes, all subsequent reads must return the new value (or a newer one).

**What it requires**: if operation A completes before operation B starts, B must see the result of A. No "going back in time."

**What it enables**: safe for locks, leader election, uniqueness constraints, cross-channel coordination.

**Cost**: must coordinate with all replicas. Involves network round-trips. **CAP theorem**: consistent + available under network partition is impossible - must choose CP (linearizable + partition tolerant = less available) or AP (available + partition tolerant = non-linearizable).

**When required**: distributed locks (ZooKeeper, etcd), leader election, unique username registration, atomic increment-and-get operations.

Systems providing linearizability: single-copy databases (all reads/writes through one node), sync replication with quorums, multi-phase protocols.

### Causal Consistency

Weaker than linearizability but stronger than eventual consistency. Preserves the **happened-before** relationship: operations that are causally related appear in the correct order to all observers. Concurrent operations (not causally related) can appear in any order.

Causal consistency is the **strongest consistency model that does not require coordination** (can remain available under partition). This is why databases gravitate toward it.

**Sequence numbers / Lamport timestamps**: assign monotonically increasing integers to operations, consistent with causality. Lamport timestamp = max(local counter, received counter) + 1. Problem: cannot detect concurrency from timestamps alone without knowing total event count.

**Vector clocks**: track per-node counters to detect concurrency (see [[Data Replication]]). Can determine whether A happened before B, B before A, or concurrent.

**Total order broadcast**: all nodes deliver the same messages in the same order. Equivalent to consensus. Stronger than causal ordering but still weaker than linearizability in the general case.

### Snapshot Isolation / MVCC

Multi-Version Concurrency Control: each transaction sees a **consistent snapshot** of the database taken at the transaction's start time. Old versions of rows are retained for ongoing transactions. Used by PostgreSQL, MySQL InnoDB, Oracle.

A transaction never sees uncommitted data from other transactions (prevents dirty reads). Two concurrent write transactions see each other's pre-transaction state, not mid-transaction writes.

Implemented with transaction IDs: each row tagged with when it was created/deleted. A transaction sees rows created before its start and not yet deleted.

## CAP Theorem

In the presence of a **network partition** (P), a system must choose between:
- **Consistency** (C = linearizability): all nodes see same data
- **Availability** (A): every request gets a response

This is often misunderstood. CAP does not mean C or A always trade off - only during partition. When there's no partition, a system can be both consistent and available. Better framing: during partition, pick whether to return stale data or return an error.

Real systems don't simply choose CP or AP - the design space is much richer. Many systems provide tunable consistency (e.g., Cassandra: you choose quorum size).

## PACELC

Extension of CAP: even without partitions (E - else), latency (L) and consistency (C) trade off. More useful for system design. Cassandra = PA/EL (available under partition, low-latency otherwise). CRDB / Spanner = PC/EC (consistent always, higher latency).

## Consensus

Getting multiple nodes to agree on a single value. Required for: leader election, atomic commit, distributed locks, total order broadcast.

**Two-Phase Commit (2PC)**: atomic commit protocol for distributed transactions.
1. Coordinator asks all participants to prepare (can they commit?)
2. If all say yes, coordinator writes COMMIT decision to WAL, sends commit to all
3. If any says no, coordinator sends abort to all

2PC is **not fault-tolerant**: if coordinator crashes after phase 1 but before phase 2, participants are stuck in the "prepared" state waiting for coordinator to recover (in-doubt transaction). They hold locks during this time.

Three-phase commit (3PC) attempts to solve this but requires bounded network delays (impossible in practice).

**Paxos**: foundational consensus algorithm (Lamport 1989). Proved difficult to implement correctly. Used in Chubby (Google), Zab (ZooKeeper).

**Raft**: consensus algorithm designed for understandability (Ongaro 2014). Single leader elected via randomized timeouts; leader replicates log entries; entry committed when majority of nodes have it. Strong consistency: reads from leader. Used in etcd (Kubernetes), CockroachDB, TiKV.

**Total Order Broadcast**: all nodes receive all messages in the same order. Equivalent to consensus. Can be used to implement state machine replication (database replication log is a total order broadcast).

**ZooKeeper / etcd**: provide linearizable reads/writes, total order broadcasts, distributed locks, leader election. Applications use them as a coordination primitive, not as general-purpose data stores.

**Distributed Transactions in Practice**: XA transactions (2PC across heterogeneous systems) work, but coordinator failure creates in-doubt transactions that hold locks indefinitely. Google Spanner uses Paxos per shard + TrueTime for external consistency across shards.

## Partitioning (Sharding)

Breaking a dataset across multiple nodes so each node handles a subset of the data (and queries).

**By key range**: e.g., keys A-G on node 1, H-P on node 2. Enables range queries. Hot spots if access pattern is skewed to one range.

**By hash of key**: distribute keys uniformly. Consistent hashing (variant) minimizes rebalancing when nodes are added/removed. Loses ability to do range queries efficiently.

**Secondary indexes with partitioning**:
- Document-partitioned (local) index: each partition maintains its own secondary index. Reads scatter across all partitions (scatter/gather).
- Term-partitioned (global) index: secondary index itself is partitioned. Reads only need to read relevant partition. But writes are more complex (must update indexes on multiple partitions).

**Rebalancing**: moving data between nodes when adding/removing nodes. Strategies: fixed number of partitions (create many more partitions than nodes upfront; when node added, move some partitions over - used by Riak, Elasticsearch). Dynamic partitioning (HBase, MongoDB).

**Request routing**: clients must find which node handles which key. Solutions: all-to-all (each node knows the partition assignment, forward requests), routing tier (dedicated router), ZooKeeper/etcd coordination (clients subscribe to partition assignment).

## Connections
- [[Data Replication]] - replication strategies and consistency guarantees
- [[Storage Engines]] - WAL, crash recovery, concurrent access
- [[Stream and Batch Processing]] - fault tolerance in batch/stream systems
- [[Distributed Training]] - 5D parallelism also deals with consistency and fault tolerance
- [[Source: Designing Data-Intensive Applications]] - primary source

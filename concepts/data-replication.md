---
title: Data Replication
tags: [concept, cs, databases, distributed-systems]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Data Replication

Keeping copies of the same data on multiple machines. Reasons: fault tolerance (one machine fails, data still available), scalability (spread read load), latency (geographically local replicas).

The difficulty is **handling changes**. Three main architectures: single-leader, multi-leader, leaderless.

## Single-Leader (Active/Passive, Primary/Replica)

One node is the **leader**; all writes go through it. The leader sends a **replication log** to **followers**; followers apply changes in the same order.

Reads can go to any replica (for read scaling), but may return stale data. Writes always go to leader.

### Sync vs Async Replication

**Synchronous**: leader waits for follower to confirm before acknowledging write to client. Durability guarantee: if leader crashes, follower has up-to-date data. Cost: unavailability if any synchronous follower is unresponsive. **Semi-synchronous**: one follower is synchronous, rest are async (one guaranteed up-to-date copy without blocking all writes).

**Asynchronous**: leader sends replication event and moves on. Write is durable only on the leader before ACK. If leader crashes before followers catch up, committed writes can be lost. Used by most setups because it allows leader to continue even if all followers are slow.

### Replication Logs

- **Statement-based**: write the SQL statement to the log. Problems: non-deterministic functions (`NOW()`, `RAND()`), auto-increment columns depending on insertion order, side effects of triggers/stored procs.
- **Write-ahead log (WAL) shipping**: ship the actual WAL bytes. Very low level - couples to storage engine internals. Used by PostgreSQL, Oracle.
- **Logical (row-based) log**: log the changed rows at the logical level (inserted row: all column values; updated row: primary key + new values of changed columns). Decoupled from storage engine. MySQL binlog in row format. Easier to parse by external systems (CDC).
- **Trigger-based**: application-level replication via DB triggers. More flexible but more overhead and error-prone.

### Replication Lag Problems

With async replication, followers can lag behind the leader. This causes three classes of issues:

**Read-your-own-writes consistency**: user writes something, immediately reads it back, but reads from a lagging replica. Solutions: read from leader for 1 minute after any write; track replication lag; remember last write timestamp, ensure replica is up-to-date before reading.

**Monotonic reads**: user reads newer data, then reads older data from a more-lagged replica, appearing to go back in time. Solution: route a user's reads to the same replica (based on hash of user ID).

**Consistent prefix reads**: a sequence of causally related writes must be read in order. In a sharded database, different partitions have independent replication; an observer can see answers before questions. Solution: causally related writes go to the same partition; or use causality-tracking algorithms.

These issues are inherent to eventual consistency. "Transactions are the answer" - many of these problems disappear with strong transaction semantics, but distributed transactions are expensive.

### Handling Node Outages

**Follower failure (catch-up recovery)**: follower knows the last transaction it processed from its log; reconnects and requests all changes since then.

**Leader failure (failover)**: detect failure (timeout), elect new leader (usually most up-to-date follower; requires consensus), reconfigure clients and followers to use new leader. Pitfalls:
- In async replication, new leader may be missing writes that old leader had ACKed - typically these writes are discarded (durability violation)
- Split-brain: two nodes both believe they are leader; both accept writes - data corruption. Need to kill one (STONITH / shoot the other node in the head)
- Timeout: too short causes unnecessary failovers during slow nodes; too long means longer outage

Failover is surprisingly dangerous; some teams prefer to do it manually.

## Multi-Leader Replication

Each leader also acts as a follower to the other leaders. Use cases:
- **Multi-datacenter**: one leader per datacenter; writes go to local leader and are replicated asynchronously to other datacenters. Better write latency, datacenter isolation. More complex conflict handling.
- **Collaborative editing** (e.g., Google Docs): each client is effectively a leader; changes are merged.
- **Offline operation** (e.g., calendar apps syncing): each device is a leader when offline.

### Conflict Resolution

Write conflicts are the core problem. If two users update the same record on different leaders concurrently, both writes are "valid" according to each leader, but they conflict when replicated.

**Conflict avoidance** (best approach): route all writes for a given record through the same leader. Breaks when you need to re-route (datacenter failure, user moved location).

**Convergence** (all replicas must reach the same final value):
- **Last write wins (LWW)**: each write gets a UUID/timestamp; on conflict, highest wins. Achieves convergence, but discards data. Prone to data loss. Default in many multi-leader and leaderless systems. Use only if data loss is acceptable.
- **Replica ID precedence**: writes from higher-ID replicas win. Also data loss.
- **Merge values**: concatenate (e.g., "B/C").
- **Record conflict, resolve later**: preserve both values (siblings); present conflict to user or application for resolution (CouchDB, Riak approach).

**CRDTs** (Conflict-free Replicated Data Types): data structures that support concurrent writes and always converge to the same result (sets, counters, registers). Application must use CRDTs instead of raw values.

**Operational transformation**: algorithm behind Google Docs - tracks edit position after prior edits, enabling correct merging of concurrent inserts/deletes in ordered sequences.

## Leaderless Replication (Dynamo-style)

No designated leader. Client sends writes to several replicas directly (or via a coordinator node). Used by: Dynamo (Amazon internal), Cassandra, Riak, Voldemort.

### Quorums

With n replicas, if writes require w confirmations and reads query r replicas:
- If w + r > n, reads and writes always overlap - you always read at least one up-to-date value
- Common: n=3, w=2, r=2 (tolerates 1 unavailable node for both reads and writes)
- n=5, w=3, r=3: tolerates 2 failures
- w=n, r=1: fast reads, writes need all nodes (any failure blocks writes)
- w=1, r=n: fast writes, reads need all nodes

Quorum reads return the most recent value (using version numbers). **Read repair**: client sees stale value from one replica, writes the up-to-date value back. **Anti-entropy process**: background process that detects and fixes divergence between replicas.

### Limitations of Quorum Consistency

Despite w + r > n, edge cases violate "strong consistency":
- Sloppy quorums and hinted handoff (see below) mean writes go to different nodes than reads
- Concurrent writes: who wins if two writes arrive simultaneously?
- Read/write concurrent: write is counted in quorum but hasn't been applied yet
- Failed writes: wrote to some replicas, then coordinator fails - partial write persists

Leaderless systems with quorums provide **eventual consistency**, not linearizability. Monitor replication lag.

### Sloppy Quorums and Hinted Handoff

Network partition isolates client from its usual quorum nodes. Should the client:
- Return error (strict quorum)?
- Accept writes to other reachable nodes, even if they're not in the usual quorum (**sloppy quorum**)?

Sloppy quorum improves write availability during network interruptions. The extra nodes store the writes with a "hint" to forward to the home node when network is restored (**hinted handoff**). After handoff, home nodes are up to date.

Sloppy quorum is **not a quorum in the traditional sense** - w + r > n does not guarantee you'll read the latest value (the latest write may be on the hinted nodes, not in the regular quorum).

### Concurrent Write Detection

Without a total ordering of writes, clients can write concurrently to the same key. Must detect and resolve.

**Version numbers**: server increments version for each write. Client reads (gets version), then sends write with the version it based its write on. Server merges values written with same version number (both are "concurrent" - neither knew about the other). Client must merge siblings.

**Vector clocks**: extend version numbers to multi-replica. Each replica maintains its own version counter. Vector clock = [server, version] pairs. If clock A is strictly greater in all dimensions than clock B, B is an ancestor of A (not concurrent). If neither dominates, they're concurrent.

Riak uses **dotted version vectors** (refinement of vector clocks).

## Connections
- [[Distributed Systems Fundamentals]] - CAP theorem, consistency models, consensus (leader election)
- [[Storage Engines]] - replication is built on top of the storage layer's WAL
- [[Stream and Batch Processing]] - Kafka uses ISR-based replication, similar quorum concepts
- [[Source: Designing Data-Intensive Applications]] - primary source

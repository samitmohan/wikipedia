---
title: CAP Theorem and Consistency Models
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# CAP Theorem and Consistency Models

## CAP Theorem

In any distributed data system, you can guarantee at most two of three properties simultaneously:

- **Consistency (C)**: every node returns the same, most recent data for every read.
- **Availability (A)**: every request receives a response (not an error), even if it may not be the most recent data.
- **Partition Tolerance (P)**: the system continues operating even when network failures split nodes into isolated groups.

The practical consequence: **network partitions are inevitable in real systems**. Therefore every real system must choose between C and A when a partition occurs. The choice is not made at design time in the abstract - it is made implicitly every time you introduce replication, distributed caches, or multi-region deployments.

## The Practical Trade-off

A single-server database provides both C and A (no partition to tolerate). As soon as you introduce [[Database Replication|read replicas]], you have chosen **AP**: the system remains available (the replica always accepts reads) but may not reflect the latest write (eventual consistency).

Banking software chooses **CP**: if a partition occurs, the system may become unavailable rather than risk returning inconsistent balance data.

## Consistency Models

Distributed systems exist along a spectrum of consistency guarantees. The three most relevant models in practice:

### Strong Consistency
Every read, regardless of which server it hits, reflects the most recent write.

- Easiest to reason about and build applications on.
- Requires coordination before acknowledging writes (e.g., two-phase commit, synchronous replication).
- Reduces availability and throughput; the system can stall during partitions or high write latency.
- **Examples**: single-node databases, Google Spanner (via TrueTime), synchronous PostgreSQL replication.

### Eventual Consistency
The system guarantees that if no new updates are made, all copies of the data will *eventually* converge to the same value. No guarantee on *when*.

- High availability and throughput: writes are acknowledged immediately and propagated asynchronously.
- Applications must tolerate reading stale data.
- **Examples**: PostgreSQL streaming replication (read replicas), DynamoDB in default mode, DNS.
- Practical consequence: a user who just saved a change may see the old value if their next read hits a replica that hasn't caught up.

### Causal Consistency
Guarantees that if operation B causally depends on operation A, any process that observes B will also observe A.

- Protects the user who made a change: they will always see their own writes.
- Other users may still see older data until the change propagates.
- Middle ground between strong and eventual: high performance with intuitive user-facing behavior.
- **Examples**: MongoDB causal sessions, CockroachDB causal reads.
- Implementation in practice: the "read-after-write" pattern (route reads to primary for 60s after a write) is a pragmatic approximation of causal consistency in application-level code.

## Choosing the Model

| Scenario | Preferred Model | Rationale |
|---|---|---|
| Financial transactions, inventory | Strong | Inconsistency causes direct harm |
| Social media feeds, analytics | Eventual | Lag of seconds is invisible to users |
| User-facing writes (seller dashboard) | Causal | User must see their own changes immediately |
| Search index | Eventual | Slight lag in search results is acceptable |

## BASE vs. ACID

**ACID** (Atomicity, Consistency, Isolation, Durability): the properties of a strongly consistent transactional database. Guarantees that a transaction either fully completes or has no effect.

**BASE** (Basically Available, Soft state, Eventual consistency): the properties of a highly available distributed system that sacrifices strict consistency for availability and performance. Soft state means data may change over time even without new writes (as replicas converge).

SQL databases default to ACID. NoSQL databases (Cassandra, DynamoDB) default to BASE, though many allow tunable consistency.

## Related Concepts

- [[Database Replication]] - the practical context where CAP choices manifest
- [[Caching Strategies]] - caches introduce a separate eventual consistency surface
- [[Message Queues and Kafka]] - Kafka's durable log enables reliable eventual consistency across services

## Sources

- [[Source: The Accidental CTO]] - Ch. 5: CAP theorem introduced when Dukaan added read replicas; consistency models illustrated with Priya's price update story

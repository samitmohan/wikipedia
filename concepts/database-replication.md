---
title: Database Replication
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Database Replication

Replication is the process of maintaining multiple synchronized copies of the same database. The primary motivation is separating read and write workloads, which typically follow a highly skewed ratio (95% reads / 5% writes in e-commerce).

## The Read/Write Split Problem

A single database treats reads and writes with equal priority in the same queue. Under heavy load, the flood of `SELECT` queries from customers browsing delays the time-sensitive `INSERT`/`UPDATE` queries from sellers saving changes. Separating them eliminates this contention.

## Master-Replica Architecture

**Primary (Master)**: receives all write operations (`INSERT`, `UPDATE`, `DELETE`). Enforces data integrity. Single source of truth.

**Read Replica (Slave/Standby)**: receives a real-time stream of all changes from the primary and applies them in order. Serves only `SELECT` queries. Can be scaled horizontally - add more replicas to handle more read traffic. Multiple replicas can fan out from one primary.

## WAL-Based Streaming Replication (PostgreSQL)

PostgreSQL implements replication via the **Write-Ahead Log (WAL)**: an ordered, durable log of every change made to the database.

- The replica connects to the primary and subscribes to the WAL stream.
- The primary streams each new WAL entry to the replica in real time.
- The replica applies the entries in the same order, maintaining an identical copy.

The replica is always a near-perfect, near-real-time mirror of the primary. The tiny delay between them is **replication lag**.

## Application Routing

The application must be made "replication-aware". In Django:

```python
class PrimaryReplicaRouter:
    def db_for_read(self, model, **hints):
        return 'read_replica'

    def db_for_write(self, model, **hints):
        return 'default'  # primary
```

All `SELECT` queries route to the replica automatically. All writes route to the primary.

## Replication Lag and Eventual Consistency

Streaming replication is fast but not instantaneous. Under heavy load, lag can spike to 1-2 seconds. This means the replica shows slightly stale data - a seller updates a price, immediately views their store, and sees the old price. This is [[CAP Theorem and Consistency Models|eventual consistency]] in practice.

### Read-After-Write Pattern

When a user performs a write, temporarily route their subsequent reads to the primary for a short window (e.g., 60 seconds). This is implemented as a session flag ("VIP window") that the database router checks before deciding where to send each query. After the window expires, reads go back to the replica as normal.

This provides the *illusion* of strong consistency for the user making changes, without sacrificing read scalability for the general public.

## Database Sharding (Write Scaling)

Read replicas scale reads. To scale writes, you need **sharding**: partitioning the data across multiple independent primary databases.

A shard router in the application inspects the tenant/store ID and dispatches each query to the appropriate shard. This isolates high-volume tenants ("enterprise shards") from the general population, preventing the **noisy neighbor problem** where one large customer's write traffic degrades everyone else's experience.

## Connection Pooling (PgBouncer)

Establishing a new TCP connection to PostgreSQL for every request is expensive. **PgBouncer** maintains a pool of pre-established connections. The application requests a connection from the pool, uses it, and returns it. This dramatically reduces connection overhead and the latency for short-lived queries.

## Related Concepts

- [[CAP Theorem and Consistency Models]] - the fundamental trade-off introduced by replication
- [[Caching Strategies]] - Redis caching reduces read load on replicas further
- [[Load Balancing]] - the scaling problem that precedes and motivates database replication
- [[Message Queues and Kafka]] - Kafka replaces fragile LISTEN/NOTIFY for cross-service cache invalidation
- [[Edge Computing and Anycast]] - global replicas at edge locations eliminate cross-continental DB latency

## Sources

- [[Source: The Accidental CTO]] - Ch. 5: Dukaan's read replica setup, replication lag, read-after-write pattern, Ch. 16: sharding for enterprise clients

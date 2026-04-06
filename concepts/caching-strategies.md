---
title: Caching Strategies
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Caching Strategies

Caching stores the result of an expensive computation in a faster, temporary location so that repeated requests can be served without repeating the computation. The principle: identify an operation that is expensive, frequently requested, and produces the same result; perform it once and store the result.

## Redis

**Redis** (Remote Dictionary Server) is the dominant in-memory cache. All data lives in RAM, making reads thousands of times faster than even NVMe SSDs.

**Key-value model**: data is stored as a dictionary: unique key -> value. No query language; just `GET key` and `SET key value`. This simplicity is a primary reason for its speed.

**Volatility**: RAM is lost on restart. Redis is not a database for permanent records - it is a cache for temporary, recomputable data. (Redis does offer optional disk persistence, but the primary use case is ephemeral fast storage.)

**Typical use cases**: page/object caching, session storage, rate limiting counters, pub/sub messaging, distributed locks.

## Read-Through Caching Pattern

```
cache_key = f"store_catalog:{store_slug}"
cached = redis.get(cache_key)
if cached:
    return json.loads(cached)        # cache hit: fast path

data = expensive_db_query()          # cache miss: slow path
redis.set(cache_key, json.dumps(data), ex=3600)  # populate cache
return data
```

The first request (cache miss) is slow. Every subsequent request (cache hit) is served from Redis in milliseconds. For a page that makes 100+ database queries per load, this collapses thousands of milliseconds to ~10ms.

## TTL (Time-To-Live)

Setting an expiration on cached entries (`ex=3600` = 1 hour) ensures stale data is eventually evicted. But TTL-based invalidation is crude:

- **Too long**: users see stale data for extended periods after underlying data changes.
- **Too short**: high cache miss rate defeats the purpose; the database is hammered on every short cycle.

TTL is a reasonable default but should not be the primary invalidation mechanism for data that changes unpredictably.

## Event-Driven Cache Invalidation

The superior approach: **delete the cache entry the moment the underlying data changes**, rather than waiting for the TTL to expire.

**PostgreSQL LISTEN/NOTIFY approach** (simple but fragile):
- A database trigger on the `products` table fires a `NOTIFY` on a channel whenever a row changes.
- A standalone "cache invalidator" service LISTENs on that channel and issues `DEL key` to Redis when a message arrives.
- Fragile: if the listener crashes, messages are lost forever (no persistence).

**Kafka-based approach** (production-grade):
- Debezium (Change Data Capture) watches the PostgreSQL WAL and publishes every change to a Kafka topic.
- The cache invalidator subscribes to the Kafka topic. If it crashes, it resumes from where it left off - no messages lost.
- Multiple consumers can subscribe to the same topic independently (cache invalidator, search indexer, analytics service).

The full flow for event-driven invalidation:
```
Seller updates price -> Master DB (WAL changes)
  -> Debezium captures WAL entry
  -> Kafka topic: "product_updates"
  -> Consumer 1 (cache invalidator): DEL store_catalog:456 in Redis
  -> Consumer 2 (search indexer): re-index product in Elasticsearch
```

## Cache Invalidation as the Hard Problem

"Cache invalidation and naming things" are the two hardest problems in computer science. The difficulty is that invalidation must happen atomically with the write, at the right granularity, across potentially distributed consumers. Event-driven invalidation via a durable message log (Kafka) is the cleanest solution in microservices architectures.

## Cache Coherence in Distributed Systems

In a [[Edge Computing and Anycast|global edge network]] with regional caches, invalidation must propagate to all edge locations. The same Kafka fan-out pattern works: one write event triggers cache invalidation in all nine regions simultaneously.

## Related Concepts

- [[Database Replication]] - caching reduces read load on replicas; both address the read scaling problem
- [[Message Queues and Kafka]] - Kafka enables reliable event-driven invalidation at scale
- [[CAP Theorem and Consistency Models]] - caches introduce an eventual consistency surface between application and DB
- [[Edge Computing and Anycast]] - edge caches at regional locations eliminate cross-continental latency

## Sources

- [[Source: The Accidental CTO]] - Ch. 7: Redis caching, read-through pattern, TTL vs. event-driven invalidation with Postgres LISTEN/NOTIFY; Ch. 9: migrating to Kafka-based invalidation

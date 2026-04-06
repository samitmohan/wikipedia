---
title: Message Queues and Kafka
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Message Queues and Kafka

Asynchronous messaging systems decouple producers from consumers: the producer does not wait for the consumer to process a message before continuing. This enables fan-out (one event triggers many independent reactions), fault isolation, and traffic smoothing.

## Two Philosophies

### Message Queue (e.g., RabbitMQ): The Postal Service
- A producer drops a message in a queue; a consumer picks it up and processes it.
- **Once consumed, the message is deleted.** The queue is a task list, not a log.
- Guarantees that each task is processed by exactly one worker.
- Scales by adding more workers to the same queue.
- Fragile for multi-consumer fan-out: you need a separate queue per consumer, and if a consumer is down, messages in its queue can pile up or be lost.

### Distributed Log (e.g., Apache Kafka): The Newspaper
- A producer publishes a message to a named **topic** (a category/feed).
- Messages are **retained** in the topic log after being consumed. Multiple independent consumer groups can each read the full log at their own pace.
- Consumers track their position (offset) in the log. If a consumer crashes and restarts, it resumes from its last committed offset - no messages lost.
- The log is ordered and durable (replicated across brokers for fault tolerance).

**When to choose Kafka**: one-to-many (fan-out) patterns, event sourcing, audit trails, stream processing, or any case where message durability and replay are required. **When to choose a queue**: point-to-point task distribution where each task should be processed by exactly one worker and the message can be discarded after processing.

## Kafka Core Components

**Producer**: publishes messages to a topic. In Dukaan's case, Debezium acts as the producer by reading the PostgreSQL WAL.

**Topic**: a named, ordered, durable log. Messages are appended. Multiple partitions allow parallel production and consumption.

**Consumer / Consumer Group**: subscribes to one or more topics. A consumer group is a set of consumers that collectively read a topic - each partition is assigned to one consumer in the group. This allows parallel consumption at scale. Multiple independent consumer groups can read the same topic simultaneously without interfering.

**Broker**: a single Kafka server. A cluster of brokers provides fault tolerance and horizontal scale. If one broker fails, its partitions are served by replicas on other brokers.

**Offset**: the position of a consumer in a topic's log. Consumers commit their offset after processing each message. On restart, they resume from the last committed offset.

## Change Data Capture (CDC) with Debezium

**Debezium** is a CDC platform that monitors a database's transaction log (PostgreSQL's WAL) and publishes every row-level change as a structured Kafka message.

This is architecturally superior to sprinkling `kafka_producer.send()` calls throughout application code:
- The application does not need to know Kafka exists.
- No risk of a developer forgetting to publish an event in a new code path.
- Works for any change, regardless of how it originated (ORM, raw SQL, migrations).
- The data captured is the exact before/after state of each changed row.

## Fan-Out Pattern

With Kafka as a central event bus, a single write triggers multiple independent downstream reactions:

```
Seller updates product
  -> Master DB (WAL)
  -> Debezium
  -> Kafka topic: "product_updates"
     -> Consumer: Cache Invalidator  (deletes Redis key)
     -> Consumer: Search Indexer     (re-indexes in Elasticsearch)
     -> Consumer: Analytics Service  (updates metrics)
     -> Consumer: Global Sync        (propagates to edge DB replicas)
```

New consumers can be added without touching the application code. This is the defining architectural advantage of an event-driven system.

## Global Data Synchronization

At Dukaan's edge network scale, Kafka served as the global nervous system:
- A central Kafka cluster in Mumbai received all change events from the master DB.
- Consumer services in nine global regions (Frankfurt, Ohio, Singapore, etc.) subscribed to this cluster.
- When a seller updated a product, all nine regional database replicas were updated within seconds.
- If a region went offline, its consumer simply fell behind; on reconnect, it caught up from its saved offset.

This push model ensured edge databases were always nearly current without requiring complex multi-master replication or distributed transactions.

## Operational Complexity

Kafka introduces significant operational overhead: broker health, partition rebalancing, consumer lag monitoring, disk usage. In the early stages, managed Kafka services (Confluent Cloud, Aiven, AWS MSK) allow teams to use Kafka without managing it, at the cost of a monthly fee.

## Related Concepts

- [[Caching Strategies]] - Kafka enables event-driven cache invalidation
- [[Microservices Architecture]] - Kafka is the backbone for reliable inter-service communication
- [[Database Replication]] - Kafka propagates changes to global read replicas
- [[Elasticsearch and Search]] - Kafka syncs the search index with the primary database
- [[Edge Computing and Anycast]] - Kafka used for global DB synchronization across nine regions

## Sources

- [[Source: The Accidental CTO]] - Ch. 9: replacing Postgres LISTEN/NOTIFY with Kafka; CDC with Debezium; Ch. 11: Kafka powering search index sync; Ch. 15: global data synchronization across edge regions

---
title: Stream and Batch Processing
tags: [concept, cs, databases, distributed-systems, data-engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Stream and Batch Processing

Two complementary paradigms for processing large amounts of data: batch (bounded input, runs to completion) and stream (unbounded input, runs continuously). Together they form the "derived data" layer - systems that compute views, indexes, and aggregations from raw event data.

## Batch Processing

Input: a bounded, finite dataset (e.g., a day's worth of log files). Output: another dataset. The job runs to completion and exits. Latency is minutes to hours.

### Unix Philosophy as Foundation

The Unix pipe model is the conceptual ancestor of all batch processing:
- Each tool does one thing well
- Input/output are plain text streams
- Tools are composable: `sort | uniq -c | sort -rn`
- Immutable inputs; write to new output files
- Transparency: intermediate outputs are inspectable

This philosophy scales to distributed batch systems. The key idea: **uniform interface** (files/byte streams) enables composition.

### MapReduce

Introduced by Google (2004), implemented in Hadoop. Works on a distributed filesystem (HDFS - Hadoop Distributed File System, modeled on GFS).

**Execution model**:
1. **Map phase**: for each input record, emit zero or more (key, value) pairs
2. **Shuffle**: framework groups all values by key across the cluster (sort and merge by key)
3. **Reduce phase**: for each key, process the sorted list of values and emit output

Each map/reduce task is a separate OS process; failure = restart the task. HDFS replicates input data across nodes; framework schedules tasks to run where data is (data locality).

**Joins in MapReduce**:
- **Sort-merge join (reduce-side)**: map emits (join key, record) from both datasets; shuffle groups by join key; reducer joins matching records. Requires shuffle of all records.
- **Broadcast hash join (map-side)**: small dataset fits in memory; each mapper loads it and joins locally. No shuffle needed for the large dataset.
- **Partitioned hash join (map-side)**: both datasets are pre-partitioned and pre-sorted by the same key; each mapper handles one partition.

**Use cases for MapReduce output**:
- Building search indexes (Lucene index files)
- Building ML training datasets (feature engineering at scale)
- ETL jobs feeding into data warehouses
- Recommendation systems (graph algorithms)

### Beyond MapReduce

MapReduce is general but slow for iterative algorithms (each pass writes to HDFS and restarts). Higher-level frameworks address this:

**Dataflow engines** (Spark, Flink, Tez): more general DAG of operators (not just map/reduce). Intermediate state can be kept in memory or streamed directly to next stage. Operators receive input partitions and produce output partitions, but without mandatory global sort/shuffle between every step. Much faster for iterative algorithms (ML training, graph processing).

**Apache Spark**: unified engine for batch and (micro-)batch streaming. In-memory RDD (Resilient Distributed Dataset) abstraction. Re-executes lost partitions from lineage (no need to checkpoint everything to disk). APIs: Spark SQL, DataFrames, MLlib. Language: Scala/Java/Python/R.

**Apache Flink**: true streaming engine that also handles batch as a special case of streaming. Lower latency than Spark for streaming. Better support for stateful computations and event time processing.

**Pregel model** (graph processing): used by Spark GraphX, Apache Giraph. "Think like a vertex": each vertex processes incoming messages, updates its state, sends messages to neighbors. Iterative until convergence.

## Stream Processing

Input: an unbounded, continuously arriving sequence of events. The processor runs forever, computing results as new data arrives. Latency is milliseconds to seconds.

### Messaging Systems

Event producers publish events; consumers subscribe and process them.

**Direct messaging** (UDP multicast, AMQP/STOMP message brokers like RabbitMQ): broker deletes message after delivery. If consumer crashes before processing, message is lost. Good when message loss is acceptable.

**Log-based message brokers (Kafka)**: the core design insight - use an append-only log as the message broker. Every event is written to a partitioned log; consumers track their position (offset) independently.

Properties:
- Messages are retained on disk (configurable retention window, not deleted on consumption)
- Any consumer can replay from any point in history
- Throughput scales with partitions (parallel consumers)
- Producer throughput = disk write speed (sequential I/O)
- Consumer throughput = disk read speed (each consumer reads sequentially)

Apache Kafka is the dominant implementation. Used for: activity tracking, metrics aggregation, event sourcing, change data capture, stream processing input.

### Databases and Streams

Fundamental insight: a **replication log is a stream of events** - every write is an event. A database is the current state derived by applying all events in the log.

**Change Data Capture (CDC)**: expose the database's write-ahead log or replication log to consumers. Enables: keeping secondary indexes in sync, maintaining derived data stores (search indexes, caches), feeding analytics systems, maintaining materialized views.

Tools: Debezium (captures PostgreSQL/MySQL WAL), Maxwell (MySQL binlog), Kafka Connect.

**Event sourcing**: instead of storing current state, store the log of all events that led to it. Current state is derived by replaying the log. Benefits: complete audit log, ability to derive different views from same events, time-travel debugging. Costs: replaying a long event log is slow (mitigated by snapshotting).

### State, Streams, and Immutability

Kleppmann's unifying insight: **the changelog is the truth; the current state is a derived view**. This is how databases work internally (WAL) and how Kafka/event sourcing work externally.

Separating the state (mutable, queryable) from the changelog (immutable, appendable) enables:
- Multiple derived views from the same changelog
- Rebuilding any view from scratch by replaying events
- Temporal queries (what was the state at time T?)

### Processing Streams

**Stream processing operators**:
- **Stateless transformations**: map, filter, flatMap (no state between events)
- **Stateful operations**: aggregations, joins, windowed computations - require maintaining state across events

**Windowing** (handling time in stream processing):
- **Tumbling windows**: fixed-size non-overlapping windows (e.g., 1-minute windows)
- **Hopping windows**: overlapping fixed-size windows (e.g., 5-minute window every 1 minute)
- **Sliding windows**: window defined by time range relative to current event
- **Session windows**: window closes after period of inactivity

**Event time vs processing time**: events arrive late due to network delays, mobile offline usage, etc. A 10pm event might arrive at 10:30pm. Processors must decide when to close a window:
- **Processing time**: close window at wall-clock time T - simple but incorrect if events are late
- **Event time with watermarks**: maintain an estimate of "how far behind" the stream is; close window when watermark passes the window end. Late arrivals after watermark update the output (late event handling).

**Stream joins**:
- **Stream-stream join**: join two unbounded streams within a time window; requires maintaining state (both streams buffered in window)
- **Stream-table join**: enrich stream events with a database lookup; use a local copy of the table updated via CDC
- **Table-table join**: materialize the join of two database tables as a stream

**Fault tolerance in stream processing**: unlike batch, can't just re-run from scratch (output has already been emitted). Solutions:
- **Microbatching** (Spark Streaming): divide stream into small batches; re-run batch on failure. Latency = batch size.
- **Checkpointing** (Flink): periodically snapshot distributed state to durable storage; on failure, replay from checkpoint. Ashra-Barham approach.
- **Idempotent writes**: operations are safe to retry (at-least-once + idempotency = effectively-exactly-once)
- **Transactional writes**: atomic writes to output + checkpoint update (Kafka transactions)

**Exactly-once semantics**: truly requiring no duplicates and no gaps. Hard in distributed systems. Kafka + Flink/Kafka Streams provide exactly-once within the Kafka ecosystem. Cross-system exactly-once requires distributed transactions.

## Lambda and Kappa Architectures

**Lambda architecture** (Nathan Marz): run batch and stream processing in parallel; serve results from both; queries merge both views.
- Batch layer: recomputes accurate view over all historical data periodically
- Speed layer: real-time stream processing for recent data only
- Serving layer: merges results for queries

Criticism: maintaining two code paths (batch and stream) for the same logic doubles complexity.

**Kappa architecture** (Jay Kreps): use only streaming; replay historical data through the stream processor when needed. Simpler, but stream processors must handle large reprocessing workloads efficiently.

Modern systems (Flink, Spark Structured Streaming) blur the distinction.

## Data Integration

The hard problem: how to get data to flow between specialized systems (OLTP databases, caches, search indexes, data warehouses, ML feature stores). No single system handles all use cases.

Kleppmann's recommendation: treat the dataflow between systems as a first-class concern. Use total-order logs (Kafka) as the integration backbone. Each system subscribes to the same changelog and maintains its own derived state.

**Derived data vs systems of record**: a system of record holds the authoritative version. Derived data is computed from it (caches, search indexes, ML features). Keeping derived data in sync with the system of record is the data integration problem.

## Connections
- [[Distributed Systems Fundamentals]] - consensus, fault tolerance, exactly-once semantics
- [[Data Replication]] - replication logs are the foundation of CDC and event sourcing
- [[Storage Engines]] - columnar formats (Parquet, ORC) are the output format of batch jobs
- [[Data Encoding]] - Avro/Protobuf encoding of Kafka messages
- [[Distributed Training]] - large-scale ML training uses similar distributed execution models
- [[Source: Designing Data-Intensive Applications]] - primary source

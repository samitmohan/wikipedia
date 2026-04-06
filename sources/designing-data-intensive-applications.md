---
title: "Source: Designing Data-Intensive Applications"
tags: [source, cs, databases, distributed-systems, reading]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Designing Data-Intensive Applications

**Type**: book
**Author**: Martin Kleppmann
**Date**: 2017 (O'Reilly, first edition)

## Summary

The definitive reference on data systems engineering. Three-part structure: foundations (data models, storage engines, encoding), distributed data (replication, partitioning, transactions, distributed systems problems, consensus), and derived data (batch and stream processing). Each chapter starts from first principles, explains why a problem is hard, and surveys how real systems solve it.

Central thesis: data-intensive applications are constrained not by compute but by data - how much there is, how complex it is, and how fast it changes. The book teaches how to think about the tradeoffs in reliability, scalability, and maintainability rather than just which tool to use.

Unusually rigorous about consistency terminology: distinguishes serializable isolation from linearizability from causal consistency, which most engineers conflate. The replication and consensus chapters are the best introductory treatment of these topics in any book.

## Key Points

- **Storage engine families**: log-structured (LSM trees, SSTables - Cassandra, LevelDB) vs page-oriented (B-trees - PostgreSQL, MySQL). LSM trees have higher write throughput; B-trees have lower read amplification.
- **Replication**: single-leader, multi-leader, leaderless (Dynamo-style). Each makes different tradeoffs between write availability, read freshness, and conflict handling. Async replication creates replication lag problems: read-your-own-writes, monotonic reads, consistent prefix reads.
- **Partitioning**: key-range (enables range scans, hot spot risk) vs hash (uniform distribution, no range scans). Secondary indexes complicate partitioning: document-partitioned (scatter/gather reads) vs term-partitioned (write fanout).
- **Transactions and ACID**: dirty reads, dirty writes, non-repeatable reads, phantom reads - each isolation level prevents some anomalies. Serializable Snapshot Isolation (SSI) achieves serializability with low overhead.
- **Distributed systems problems**: unreliable networks, unreliable clocks, and process pauses mean you can't trust single-machine assumptions. Truth is determined by consensus, not by any single node.
- **CAP theorem**: in the presence of a network Partition, choose between Consistency and Availability. PACELC is a more nuanced framing (latency-consistency tradeoff even without partition).
- **Consensus (Raft/Paxos)**: the foundation for linearizable storage, leader election, and atomic commit. ZooKeeper and etcd provide consensus as a service.
- **Batch processing**: Unix philosophy applied to data - immutable inputs, dataflow over state mutation, deterministic functions. Joins via sort-merge or broadcast hash join.
- **Stream processing**: event logs (Kafka) as the central nervous system. Exactly-once semantics via idempotent writes and deterministic computation.

## Structure

**Part I - Foundations:**
- Ch 1: Reliability, Scalability, Maintainability
- Ch 2: Data Models and Query Languages (relational, document, graph)
- Ch 3: Storage and Retrieval
- Ch 4: Encoding and Evolution

**Part II - Distributed Data:**
- Ch 5: Replication
- Ch 6: Partitioning
- Ch 7: Transactions
- Ch 8: The Trouble with Distributed Systems
- Ch 9: Consistency and Consensus

**Part III - Derived Data:**
- Ch 10: Batch Processing
- Ch 11: Stream Processing
- Ch 12: The Future of Data Systems

## Connections

- [[Storage Engines]] - Ch 3: LSM trees, B-trees, SSTables, bloom filters, column storage
- [[Data Encoding]] - Ch 4: Thrift, Protocol Buffers, Avro, schema evolution
- [[Data Replication]] - Ch 5: single-leader, multi-leader, leaderless, quorums
- [[Database Transactions]] - Ch 7: ACID, isolation levels, snapshot isolation, SSI
- [[Distributed Systems Fundamentals]] - Ch 8-9: network unreliability, clocks, CAP, consensus (Raft/Paxos)
- [[Stream and Batch Processing]] - Ch 10-11: MapReduce, Spark, Flink, Kafka, CDC, event sourcing
- [[Data Models and Query Languages]] - Ch 2: relational, document, graph, query languages
- [[Martin Kleppmann]] - author

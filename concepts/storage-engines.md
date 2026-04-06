---
title: Storage Engines
tags: [concept, cs, databases, storage]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Storage Engines

How databases physically store and retrieve data. The choice of storage engine is the single biggest determinant of read/write performance characteristics. Two dominant families: log-structured and page-oriented.

## Log-Structured: Hash Indexes

The simplest possible database: append-only log file, in-memory hash map of key -> byte offset. Used by Bitcask (Riak's default storage). Write is just an append; read is a hash lookup then a disk seek.

Compaction handles log growth: merge segments by keeping only the most recent value per key, then delete old segments. Crash recovery: rebuild the hash map by scanning the log (slow) or snapshot hash maps to disk periodically.

Limitations: all keys must fit in RAM (hash map is in-memory), range queries are inefficient.

## Log-Structured: SSTables and LSM-Trees

**SSTable** (Sorted String Table): like a log segment, but keys are sorted within each segment. Enables:
- Efficient mergesort-style compaction (merge multiple segments like mergesort)
- Sparse in-memory index: one key per few kilobytes is enough for range lookups
- Block compression: group entries between known keys

**LSM-Tree** (Log-Structured Merge-Tree): the full data structure using SSTables.

Write path:
1. Write to an in-memory balanced BST (memtable - e.g., red-black tree)
2. When memtable exceeds threshold (~a few MB), flush to disk as an SSTable
3. Maintain a separate WAL (write-ahead log) for crash recovery before flush

Read path: check memtable first, then most-recent-on-disk SSTable, then older SSTables. Bloom filters used to avoid disk reads for keys that don't exist.

Compaction strategies:
- **Size-tiered**: newer/smaller SSTables merged into older/larger ones (used by HBase, Cassandra default)
- **Leveled**: key space split into levels, each level is one big SSTable (LevelDB, RocksDB, Cassandra option) - better for reads and space amplification

**Write amplification**: data written to disk multiple times due to compaction. Important concern for SSDs (wear). LSM-trees typically have lower write amplification than B-trees.

**Used by**: LevelDB, RocksDB, Cassandra, HBase, Lucene (for term dictionary).

## Page-Oriented: B-Trees

The dominant structure in relational databases (PostgreSQL, MySQL/InnoDB, SQLite, LMDB).

B-trees break the database into fixed-size **pages** (4KB traditionally, matching disk page size). Each page contains several keys and references to child pages. The number of references is the **branching factor** (typically several hundred).

Write: find the leaf page containing the key, update it in place. If page is full, split into two half-full pages and update parent. Unlike LSM, B-trees **overwrite** pages in place.

**Write-ahead log (WAL / redo log)**: append-only file; every modification written here before touching the B-tree pages. Used to restore consistent state after crash.

For n keys, a B-tree of depth O(log n) with branching factor ~500 means a 4-level tree holds 256TB. Most databases fit in 3-4 levels.

**Concurrency**: fine-grained locks (latches) on individual pages. More complex than LSM's append-only approach.

## B-Trees vs LSM-Trees

| Property | B-Trees | LSM-Trees |
|----------|---------|-----------|
| Write amplification | Higher (in-place + WAL) | Lower (sequential appends) |
| Read amplification | Lower (O(log n)) | Higher (check memtable + multiple SSTables) |
| Write throughput | Lower | Higher (sequential I/O) |
| Space utilization | Can have fragmentation | Compaction reclaims space, but temporary amplification |
| Compaction interference | None | Compaction can startle high-percentile read latency |
| Transaction semantics | Each key exists in exactly one place | Multiple copies during compaction |

Rule of thumb: LSM-trees better for write-heavy; B-trees better for read-heavy. LSM compaction can impact p99 latency.

## Other Indexing Structures

**Secondary indexes**: not unique; multiple rows/documents match one index entry. Both B-trees and LSM-trees support secondary indexes.

**Heap files vs clustered indexes**: Index stores either a reference to the heap file (where actual row data lives) or the row data itself (clustered index). InnoDB uses clustered index on primary key. Non-clustered secondary indexes in InnoDB store the primary key, requiring a double lookup.

**Covering indexes**: store some column values within the index itself ("index with included columns"), avoiding heap lookup for those columns.

**Multi-column indexes**: concatenated index is the most common (leftmost prefix rule). R-trees for geospatial (PostGIS).

**Full-text search / fuzzy indexes**: Levenshtein automaton for edit distance, used in Lucene.

**In-memory databases**: VoltDB, MemSQL, RAMCloud. Durability via WAL/snapshots or battery-backed RAM. Performance advantage comes from avoiding overheads of encoding in-memory data structures to disk-friendly formats, not from avoiding disk I/O on reads (OS cache already handles that for on-disk DBs).

## Column-Oriented Storage

OLTP uses row-oriented storage (all columns of a row stored together). OLAP typically queries only a few columns across millions of rows - row storage wastes I/O reading irrelevant columns.

**Column storage**: store all values for one column together. A query reading 3 columns from 1B rows reads only those 3 column files.

**Column compression**: data within a column is often repetitive - very compressible.
- **Bitmap encoding**: for low-cardinality columns (e.g., 100 product categories across 1B rows). One bitmap per distinct value; mark rows containing that value. Often **run-length encoded** (RLE) to compress further.
- Bitwise AND/OR over bitmaps aligns naturally with CPU SIMD instructions.

**Sort order**: rows in column storage can be sorted by one or more columns. The sort key is typically the most common query predicate. Sorted order also improves compression (runs of same value). Vertica allows multiple sort orders on replicas.

**Writing to column storage**: column-oriented layout is bad for writes (updating a row requires rewriting many column files). Solution: LSM-trees for writes. Queries merge in-memory writes with on-disk column data. Used by Vertica.

**Materialized views / data cubes**: precomputed aggregates (e.g., COUNT, SUM) cached in a special table. Data cube = multidimensional aggregation matrix (GROUP BY multiple dimensions). Fast for canned queries; inflexible for ad-hoc queries.

**Used by**: Parquet, ORC (columnar file formats); Redshift, BigQuery, Snowflake, Clickhouse, Vertica (columnar databases).

## Connections
- [[Distributed Training]] - storage engines inform how gradient checkpoints and datasets are stored
- [[Data Replication]] - replication is layered on top of storage engines
- [[Distributed Systems Fundamentals]] - WAL and crash recovery principles apply broadly
- [[Stream and Batch Processing]] - column formats (Parquet, ORC) are used in batch pipelines
- [[Source: Designing Data-Intensive Applications]] - primary source

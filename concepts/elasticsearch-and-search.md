---
title: Elasticsearch and Search
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Elasticsearch and Search

## Why SQL LIKE Search Fails for E-commerce

A naive SQL search (`WHERE name ILIKE '%running shoes%'`) fails in four ways:

1. **Demands perfection**: "Nike shoes for running" does not match "Nike Running Shoe for Men" because word order differs.
2. **No linguistic understanding**: "sneakers" and "trainers" are not connected to "running shoes." "run" and "running" are treated as different words.
3. **No typo tolerance**: "runing sheos" returns zero results.
4. **No relevance ranking**: a t-shirt description mentioning "running shoes" is treated identically to an actual running shoe product.

Additionally, `LIKE '%...%'` queries cannot use standard B-tree indexes and require full table scans, making them slow at scale.

## Elasticsearch

Elasticsearch is a distributed search and analytics engine built on Apache Lucene. It is not a replacement for a transactional database (PostgreSQL/MySQL) - it is a specialized read index optimized for text search, kept in sync with the primary database via an event pipeline.

### Inverted Index

The core data structure. Instead of scanning every document to find matches, Elasticsearch pre-builds a map from every token to the list of documents containing it:

```
"nike"    -> [doc_1, doc_5, doc_88]
"running" -> [doc_1, doc_7, doc_23, doc_88]
"shoes"   -> [doc_1, doc_23, doc_55, doc_88]
```

Searching "nike running shoes" becomes an intersection operation on three pre-computed lists. Millions of documents can be searched in milliseconds.

### Text Analysis Pipeline

Before indexing, text goes through an analysis pipeline:

1. **Tokenization**: split text into individual tokens. "Nike's Best Running Shoes!" -> `["Nike's", "Best", "Running", "Shoes"]`
2. **Normalization**: lowercase everything -> `["nike's", "best", "running", "shoes"]`
3. **Stemming/Lemmatization**: reduce words to their root form. `running` -> `run`, `shoes` -> `shoe`. Now a search for "run shoe" matches "Running Shoes".
4. **Synonym expansion**: a custom dictionary maps "sneakers", "trainers", "kicks" -> "shoes". Searching "Nike sneakers" now finds "Nike Running Shoes".

The same analysis pipeline is applied to both indexed documents and incoming queries, ensuring consistent matching.

### Relevance Scoring (BM25)

Elasticsearch ranks results by relevance using the BM25 algorithm (an evolution of TF-IDF). Key factors:

- **Field boost**: a match in `product_title` is weighted higher than a match in `product_description`.
- **Term frequency**: a document mentioning "nike" five times ranks higher than one mentioning it once.
- **Inverse document frequency**: rarer terms get more weight; matching "Nike Air Zoom Pegasus 38" is more significant than matching "shoe."
- **Field length normalization**: a short title that contains the search term ranks higher than a long description that happens to contain it.

### Fuzzy Matching

Elasticsearch can be configured to accept approximate matches based on **edit distance** (Levenshtein distance): the number of single-character insertions, deletions, or substitutions needed to transform one word into another. "runing" is one edit from "running" (insert `n`); with `fuzziness: 1`, this query still returns running shoe results.

## Syncing Elasticsearch with the Primary Database

Elasticsearch is a read index - it must be kept in sync with the primary database. The production-grade approach uses [[Message Queues and Kafka|Kafka + Debezium (CDC)]]:

```
Seller updates product -> Master DB (WAL)
  -> Debezium produces to Kafka: "product_updates" topic
  -> Search Indexer Service (Kafka consumer):
     parses product data -> sends to Elasticsearch for indexing
```

This decouples the application from the search engine. The application writes only to PostgreSQL; the search index is updated asynchronously by an independent consumer. Adding or rebuilding a search index requires no application code changes.

## Operational Considerations

- Elasticsearch requires dedicated infrastructure (memory-intensive: ~50% of RAM allocated to OS page cache for the index files).
- Index mappings must be defined upfront (or managed carefully with dynamic mappings).
- Reindexing large datasets (e.g., after analyzer changes) can be slow.
- For early-stage teams, managed Elasticsearch (Elastic Cloud, AWS OpenSearch) removes operational overhead.

## Related Concepts

- [[Message Queues and Kafka]] - Kafka powers real-time search index synchronization
- [[Microservices Architecture]] - search is a canonical example of a specialized service extracted from a monolith
- [[Text Embeddings and Semantic Search]] - dense vector search (neural retrieval) extends keyword search with semantic understanding; Elasticsearch now supports vector search natively (kNN)

## Sources

- [[Source: The Accidental CTO]] - Ch. 11: replacing PostgreSQL LIKE search with Elasticsearch at Dukaan; inverted index, text analysis, BM25, fuzzy matching; Kafka-powered sync

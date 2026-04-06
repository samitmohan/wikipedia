---
title: Text Embeddings and Semantic Search
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Text Embeddings and Semantic Search

Dense vector representations of text that enable similarity-based retrieval, classification, and clustering. Embeddings are the backbone of modern semantic search, replacing keyword matching with meaning-based comparison in a continuous vector space.

## Types of Embeddings

**Token embeddings**: Static lookup table mapping token IDs to vectors. Each token gets one fixed vector regardless of context. Used as input to transformer models.

**Contextualized token embeddings**: Output of transformer encoder layers. The same word gets different vectors depending on surrounding context. Useful for NER, extractive summarization, token classification.

**Text/sentence embeddings**: Aggregate representation of an entire sentence or document, typically via mean pooling of final-layer token embeddings or using the [CLS] token. These are the workhorses of semantic search and clustering.

**Multimodal embeddings**: Shared vector space for text and images (see [[Multimodal LLMs]]). Enables cross-modal similarity search.

## Pre-LLM Word Embeddings

Before transformers, static word embeddings dominated:

- **word2vec**: Trained via skip-gram with negative sampling. A sliding window generates (center word, neighbor) positive pairs; random words provide negative pairs. The neural network learns to distinguish — embeddings emerge as a side effect. Produces one vector per word, no context.
- **GloVe**: Matrix factorization on co-occurrence statistics.
- **fastText**: Subword-based, handles out-of-vocabulary words.

These are largely superseded by contextualized embeddings for language tasks, but the skip-gram + negative sampling idea resurfaces in contrastive learning for sentence embeddings.

## Semantic Search Pipeline

**Dense retrieval**: Embed query and corpus documents offline. At query time, find nearest neighbor documents in embedding space using cosine similarity or dot product.

```
query → query_embedding
corpus → {doc_id: doc_embedding}
retrieve top-k by cosine_sim(query_embedding, doc_embedding)
```

**Bi-encoder (dual encoder)**: Query and document are encoded independently. Fast — supports pre-computation. Used in dense retrieval (e.g., SBERT).

**Cross-encoder (reranker)**: Query and candidate document are concatenated and jointly encoded. Slower but more accurate relevance scoring. Used for reranking a shortlisted set (e.g., monoBERT).

**Hybrid search**: Combine keyword search (sparse BM25) with dense retrieval scores. Useful when exact keyword matches are important (e.g., product names, codes).

## Retrieval Pipeline

1. **Recall (first stage)**: Bi-encoder retrieves top-k candidates (fast, ~100-1000 docs)
2. **Rerank (second stage)**: Cross-encoder rescores candidates (slow, applied only to shortlist)
3. **Generate (optional)**: RAG feeds top documents into generative LLM (see [[Retrieval-Augmented Generation]])

## Evaluation Metrics

**Mean Average Precision (MAP)**: Average of precision@k across queries, weighted by position of relevant documents.

**nDCG (normalized discounted cumulative gain)**: Accounts for graded relevance. Higher scores for relevant docs appearing at top positions.

**MTEB (Massive Text Embedding Benchmark)**: Standard benchmark covering retrieval, classification, clustering, STS, and more. Used to compare embedding models.

## Vector Databases

For large-scale deployment, approximate nearest neighbor (ANN) search replaces exact nearest neighbor:
- **Pinecone, Chroma, Weaviate, Qdrant**: Managed or self-hosted vector DBs
- **FAISS**: Facebook's library for efficient similarity search, often embedded in pipelines
- Trade-off: speed vs. recall vs. memory

## Sentence-Transformers (SBERT)

The `sentence-transformers` library is the standard toolkit for producing and fine-tuning sentence embeddings. Core idea (SBERT): fine-tune BERT with a siamese architecture using pairs of sentences and a similarity objective.

See [[Contrastive Learning]] for how embedding models are trained.

## Sources

- [[Source: Hands-On Large Language Models]] — chapters 2, 8, 10

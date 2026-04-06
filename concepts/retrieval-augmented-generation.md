---
title: Retrieval-Augmented Generation (RAG)
tags: [concept, cs, llm, rag, retrieval]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Retrieval-Augmented Generation (RAG)

Extends LLMs by giving them the ability to look up external knowledge before answering. Addresses hallucination and knowledge cutoffs by grounding responses in retrieved documents.

## Core Pipeline

```
Query → Embed → Vector Search → Retrieve Chunks → LLM Synthesize → Answer
```

1. **Index**: chunk documents, embed each chunk, store in vector database
2. **Query**: embed the user question, search vector DB for nearest neighbors
3. **Augment**: insert retrieved chunks into the LLM prompt as context
4. **Generate**: LLM synthesizes an answer grounded in retrieved content

## Vector Embeddings

Dense vector representations where semantic similarity = geometric proximity. Trained so similar-meaning text clusters together.

**Similarity metrics**:
- **Cosine similarity**: measures angle between vectors (most common)
- **Dot product**: faster, assumes normalized vectors
- **Euclidean distance**: raw geometric distance (less common for text)

Embeddings capture semantic meaning, not keyword overlap - "car" and "automobile" will be close; "bank" will be closer to "river" or "finance" depending on context.

## Chunking Strategies

How documents are split affects retrieval quality significantly.

- **Fixed-size**: split every N characters/tokens with overlap. Simple but may cut sentences mid-thought.
- **Sentence/paragraph**: natural semantic boundaries. Better for coherence.
- **Semantic**: use embedding similarity to find natural topic breaks.
- **Hierarchical**: store both chunk and parent document; retrieve chunk, return parent for more context.

**Overlap**: typically 10-20% overlap between consecutive chunks prevents losing context at boundaries.

## Vector Databases

Approximate Nearest Neighbor (ANN) search algorithms (HNSW, IVF, PQ) make billion-scale search fast.

Popular: Pinecone, Weaviate, Qdrant, ChromaDB (local), pgvector (Postgres extension).

**HNSW (Hierarchical Navigable Small World)**: graph-based index. Navigates a multi-layer graph where higher layers have fewer, longer-range connections. Excellent recall/speed tradeoff.

## Reranking

Two-stage retrieval: fast ANN retrieves top-K candidates (e.g., K=50), then a cross-encoder reranker scores each candidate against the query and returns top-N (e.g., N=5).

**Bi-encoder** (fast retrieval): embeds query and document independently, computes similarity.
**Cross-encoder** (accurate reranking): processes query + document together, much more accurate but slower.

## Hybrid Retrieval

Combine dense (embedding) and sparse (BM25/keyword) retrieval. Different queries benefit from different methods:
- Semantic queries → dense retrieval
- Exact terminology/code → sparse (BM25) retrieval
- Combine scores with reciprocal rank fusion (RRF)

## Advanced Patterns

**HyDE (Hypothetical Document Embeddings)**: generate a hypothetical answer, embed that, use it to retrieve. Often retrieves better than embedding the question directly.

**Multi-hop retrieval**: for complex questions, retrieve → generate sub-answer → retrieve again using new context. Chain multiple retrieval steps.

**Query rewriting**: have the LLM rephrase the query for better retrieval before embedding.

**Parent document retrieval**: retrieve small chunks (high precision) but return larger parent contexts to the LLM (more useful context).

## RAG vs. Fine-tuning

| | RAG | Fine-tuning |
|--|-----|-------------|
| Knowledge updates | Real-time | Requires retraining |
| Verifiable sources | Yes (citations) | No |
| Hallucination | Reduced | Not eliminated |
| Cost | Inference + retrieval | Training cost |
| Parametric knowledge | LLM's own | Baked in |

RAG is not a replacement for fine-tuning. Use both: fine-tune for style/task format, RAG for up-to-date factual knowledge.

## Connections

- [[Transformer Architecture]] - LLM component of RAG
- [[AI Agents]] - agents use retrieval as a tool
- [[Model Context Protocol]] - MCP can expose retrieval as a resource

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 7

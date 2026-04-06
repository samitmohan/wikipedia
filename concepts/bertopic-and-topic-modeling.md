---
title: BERTopic and Topic Modeling
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# BERTopic and Topic Modeling

Topic modeling discovers latent themes in a text corpus. Traditional methods (LDA) use bag-of-words and assume a fixed number of topics. BERTopic is a modern, neural approach that uses transformer embeddings for semantic clustering and c-TF-IDF for interpretable topic representations.

## Traditional Approach: LDA

Latent Dirichlet Allocation (LDA) represents each topic as a probability distribution over the vocabulary. Topics are characterized by their most probable words. Limitations:
- Bag-of-words: ignores word order and context
- Fixed number of topics must be specified in advance
- Treats "bank" (financial) and "bank" (river) identically

## Text Clustering Pipeline

The foundation for BERTopic (and topic modeling generally):

1. **Embed documents**: Sentence-transformer model → dense vector per document
2. **Reduce dimensionality**: UMAP (Uniform Manifold Approximation and Projection) compresses embeddings from ~768 dims to 5-15 dims. UMAP preserves local neighborhood structure better than PCA. A second UMAP step (to 2D) is used for visualization only.
3. **Cluster**: HDBSCAN (Hierarchical Density-Based Spatial Clustering) finds clusters of arbitrary shape without requiring a pre-specified number of clusters. Assigns outliers to cluster -1 rather than forcing them into a cluster.

Warning: dimensionality reduction for visualization introduces information loss. Visual separation of clusters is approximate; always supplement with human inspection.

## BERTopic Algorithm

BERTopic combines the clustering pipeline with a class-level topic representation:

**Step 1 — Cluster** (same as text clustering pipeline above).

**Step 2 — Represent topics with c-TF-IDF**:
- Treat each cluster as one "mega-document" by concatenating all texts in it
- Count word frequency within each cluster (class-level TF)
- Weight by IDF across all clusters: IDF = log(avg_freq_all_words / freq_word)
- High-weight words appear often in this cluster but rarely in others
- Extract top-k words per cluster as topic keywords

The IDF step differentiates BERTopic from simple word frequency: common words ("the", "is") that appear in all clusters get low IDF, domain-specific cluster words get high weight.

## Modularity

BERTopic's major design principle: every component is swappable.

| Component | Default | Alternatives |
|-----------|---------|--------------|
| Embedding | sentence-transformers | Any HuggingFace model, OpenAI embeddings |
| Dimensionality reduction | UMAP | PCA, cuML UMAP |
| Clustering | HDBSCAN | k-means (no outliers), GMM |
| Topic representation | c-TF-IDF | KeyBERT-inspired, LLM-generated labels |

This modularity enables: guided, semi-supervised, hierarchical, dynamic, multimodal, zero-shot, and online topic modeling as plug-in variants.

## Representation Fine-Tuning

After initial c-TF-IDF keyword extraction, BERTopic can refine topic labels using more powerful (slower) methods:

**KeyBERT-Inspired**: Embed candidate words, compare against topic centroid embedding, rerank by semantic similarity.

**LLM-generated labels**: Pass top keywords and representative documents to an LLM, ask it to generate a natural language label for the topic. More readable but slower.

**MaximalMarginalRelevance (MMR)**: Reduces keyword redundancy by selecting diverse keywords.

## Evaluation

No ground-truth labels makes evaluation challenging:
- **Human evaluation**: Inspect clusters manually — is the content coherent?
- **Topic coherence scores**: Measure co-occurrence patterns of topic keywords
- **Held-out perplexity**: Less common for neural topic models

## Relation to RAG and Search

Topic modeling can be used upstream of RAG to understand corpus structure before building a retrieval system. Also useful for: document organization, trend analysis, content recommendation.

## Related Concepts

- [[Text Embeddings and Semantic Search]] — embeddings are the input to BERTopic's clustering
- [[Transformer Architecture]] — sentence-transformers produce the embeddings
- [[Maarten Grootendorst]] — creator of BERTopic

## Sources

- [[Source: Hands-On Large Language Models]] — chapter 5

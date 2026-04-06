---
title: Contrastive Learning
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Contrastive Learning

A training paradigm that learns representations by optimizing a model to bring similar (positive) pairs closer in embedding space and push dissimilar (negative) pairs further apart. No class labels required — structure emerges from (dis)similarity signal.

## Core Idea

Train a network that takes two inputs and predicts whether they are "related." The embeddings are updated so that:
- Positive pairs → high cosine similarity
- Negative pairs → low cosine similarity

This is the same idea behind word2vec's skip-gram + negative sampling, SBERT, and CLIP — all are instances of contrastive learning.

## Training Data Construction

The critical bottleneck: you need good positive and negative pairs.

**Positive pairs**: sentence paraphrases, question-answer pairs, entailment pairs, image-caption pairs.

**Negative pairs**:
- **In-batch negatives**: Other examples in the same training batch are treated as negatives. Efficient but noisy.
- **Hard negatives**: Semantically similar but not actually related. Harder for the model to distinguish. Dramatically improves embedding quality.
- **Random negatives**: Randomly sampled from the corpus. Easy to generate, low signal.

## Loss Functions

**Cosine Similarity Loss**: Directly minimize/maximize cosine similarity between pairs with a soft label (0-1 scale).

**Multiple Negatives Ranking Loss (MNR / InfoNCE / NTXentLoss)**: Given a batch of (anchor, positive) pairs, treat all other positives in the batch as negatives for each anchor. Cross-entropy over the similarity scores. Highly effective when used with large batches.

**Triplet Loss**: (anchor, positive, negative) triplets; minimize `max(0, margin + sim(anchor, negative) - sim(anchor, positive))`. Requires explicit negative mining.

**MarginMSE**: Distillation-based loss for knowledge distillation from a cross-encoder to a bi-encoder.

## Key Frameworks and Models

**SBERT (Sentence-BERT)**: Fine-tunes BERT with a siamese architecture on NLI and STS data. Produces sentence embeddings optimized for similarity tasks. The foundation of the `sentence-transformers` library.

**SimCSE**: Contrastive learning using dropout as data augmentation — two forward passes of the same sentence with different dropout masks produce a positive pair. Elegant, fully unsupervised variant possible.

**TSDAE (Transformer-based Sequential Denoising Auto-Encoder)**: Unsupervised approach. Randomly removes words from input, encodes the damaged sentence to an embedding, then decodes to reconstruct the original. Forces high-quality embeddings. Useful for domain adaptation when no labeled data exists.

**CLIP**: Cross-modal contrastive learning. Image encoder + text encoder trained together so that an image and its caption have similar embeddings. (See [[Multimodal LLMs]].)

## Augmented SBERT

When labeled data is scarce: use a trained cross-encoder (trained on gold data) to label a larger set of unlabeled sentence pairs, producing "silver" data. Train the bi-encoder on gold + silver. Expands training set without manual labeling.

## Domain Adaptation

Pre-train on target domain with TSDAE (unsupervised), then fine-tune with supervised data (possibly from a different domain). Called adaptive pretraining. Allows embedding models to learn domain-specific vocabulary and concepts before supervised fine-tuning.

## Relation to Other Concepts

- [[Text Embeddings and Semantic Search]] — contrastive learning is how embedding models are trained
- [[Multimodal LLMs]] — CLIP uses contrastive learning across modalities
- [[LLM Fine-Tuning]] — preference tuning (DPO, RLHF) can be viewed as a form of contrastive optimization

## Sources

- [[Source: Hands-On Large Language Models]] — chapter 10

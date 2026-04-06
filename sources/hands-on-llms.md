---
title: "Source: Hands-On Large Language Models"
tags: [source, cs, reading]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Hands-On Large Language Models

**Type**: book
**Author**: Jay Alammar, Maarten Grootendorst
**Date**: September 2024
**Publisher**: O'Reilly Media
**ISBN**: 978-1-098-15096-9
**Link**: https://github.com/HandsOnLLM/Hands-On-Large-Language-Models

## Summary

A comprehensive, visually-oriented practical guide to LLMs covering the full stack from tokenization and architecture internals through deployment and fine-tuning. The book takes an "intuition-first" philosophy, using illustrations to build understanding before introducing code. It explicitly distinguishes between representation models (encoder-only, for classification/search) and generative models (decoder-only, for text generation) throughout, treating both as first-class tools.

The book is structured in three parts: (1) understanding language models — tokenization, embeddings, transformer internals; (2) using pretrained models — classification, clustering, topic modeling, prompt engineering, RAG, multimodal LLMs; (3) training and fine-tuning — creating embedding models, fine-tuning BERT, fine-tuning generative models with SFT and DPO.

A recurring theme is that embeddings are foundational across almost every LLM application: search, clustering, classification, recommendations, and multimodal alignment all rely on dense vector representations. The book treats contrastive learning as the key training paradigm for producing high-quality embeddings.

## Key Points

- LLMs are divided into representation models (encoder-only, e.g. BERT) and generative models (decoder-only, e.g. GPT). Both are "large language models" regardless of size.
- Tokenization precedes all LLM processing: BPE, WordPiece, SentencePiece are the main algorithms; vocabulary size and training corpus are key design decisions.
- Contextualized token embeddings produced by transformers supersede static word embeddings (word2vec, GloVe) for most tasks.
- The training paradigm: pretraining (language modeling on massive corpus) → supervised fine-tuning → preference tuning (DPO/RLHF).
- PEFT techniques (adapters, LoRA, QLoRA) make fine-tuning accessible on consumer hardware by updating only a small fraction of parameters.
- [[Text Embeddings and Semantic Search]] are the backbone of retrieval: dense retrieval uses embedding similarity, rerankers (cross-encoders) re-score shortlisted candidates.
- [[BERTopic]] combines transformer embeddings with c-TF-IDF for modular topic modeling.
- [[Multimodal LLMs]] extend transformers to vision by treating image patches as tokens (ViT), enabling CLIP-style cross-modal embeddings and vision-language generation (BLIP-2).
- Contrastive learning with positive/negative pairs is the foundation of both embedding model training and CLIP.
- QLoRA combines 4-bit quantization with low-rank adaptation for memory-efficient fine-tuning of large generative models.
- DPO (Direct Preference Optimization) is a reward-model-free alternative to PPO-based RLHF for preference alignment.
- LangChain chains, memory, and agents extend LLMs with tool use, conversation history, and multi-step reasoning.
- BERTopic, SetFit, SBERT, and sentence-transformers are highlighted as key frameworks.

## Connections

- [[Transformer Architecture]] - chapters 2-3 provide a detailed illustrated walkthrough of transformer internals, KV cache, RoPE, grouped-query attention, Flash Attention
- [[Neural Networks]] - foundational concepts throughout, especially feedforward layers inside transformer blocks
- [[Retrieval-Augmented Generation]] - chapter 8 is dedicated to dense retrieval, reranking, RAG pipelines, advanced RAG variants
- [[Inference Optimization]] - quantization (GGUF, bitsandbytes, QLoRA), KV cache, Flash Attention covered in depth
- [[Text Embeddings and Semantic Search]] - chapters 2, 8, 10 form the core treatment of embeddings
- [[Contrastive Learning]] - chapter 10 dedicated to contrastive training for embedding models (SBERT, MNR loss, TSDAE)
- [[LLM Fine-Tuning]] - chapters 11-12 cover the full SFT + preference tuning pipeline
- [[Prompt Engineering]] - chapter 6 covers CoT, self-consistency, tree-of-thought, output grammar
- [[Multimodal LLMs]] - chapter 9 covers ViT, CLIP, OpenCLIP, BLIP-2
- [[BERTopic and Topic Modeling]] - chapter 5 is dedicated to BERTopic
- [[LangChain]] - chapters 7 covers chains, memory, agents
- [[Maarten Grootendorst]] - co-author, creator of BERTopic
- [[Jay Alammar]] - co-author, known for "The Illustrated Transformer" blog series

## Quotes

> "We want to be explicit in what it means for this book. 'Large' is arbitrary and what might be considered a large model today could be small tomorrow."

> "The intuition that we attempt to realize is an important component of this. If you have an intuitive understanding of not only LLMs but also using them in practice with common frameworks, branching out to others should be a straightforward task."

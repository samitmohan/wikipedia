---
title: Hugging Face
tags: [entity, tool]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Hugging Face

The de facto hub for open-source AI models, datasets, and ML tooling. Provides the Transformers library, the Hugging Face Hub (model repository), and hosting infrastructure.

## Key Libraries

**transformers**: Core library for loading and running pretrained models. Supports encoder-only (BERT), decoder-only (GPT, Llama), and encoder-decoder (T5) architectures. Key classes: `AutoModelForCausalLM`, `AutoTokenizer`, `pipeline`.

**sentence-transformers**: Built on top of transformers, optimized for producing sentence embeddings. Includes `SentenceTransformer`, `SentenceTransformerTrainer`, loss functions (CosineSimilarityLoss, MNR, DenoisingAutoEncoderLoss), and evaluation utilities. Standard toolkit for [[Contrastive Learning]] and [[Text Embeddings and Semantic Search]].

**datasets**: Efficient dataset loading, streaming, and processing. Integrates directly with Trainer.

**peft**: Parameter-Efficient Fine-Tuning library. Implements LoRA, QLoRA, adapters, prefix tuning. See [[LLM Fine-Tuning]].

**evaluate**: Metrics library. ROUGE, BLEU, accuracy, F1.

**bitsandbytes**: GPU quantization library used for 4-bit/8-bit model loading in QLoRA.

**trl (Transformer Reinforcement Learning)**: Fine-tuning with SFT, DPO, PPO. `SFTTrainer`, `DPOTrainer`.

## Hugging Face Hub

Model repository with 800K+ models (as of 2024). Primary source for downloading pretrained models and tokenizers. Model IDs like `"microsoft/Phi-3-mini-4k-instruct"` map to Hub repositories.

Models are versioned and licensed. Licensing varies widely — some are MIT, others non-commercial. Always check license before use.

## Open LLM Leaderboard

Hugging Face hosts a public benchmark leaderboard comparing open-source LLMs on MMLU, HellaSwag, HumanEval, and other benchmarks. Used for model selection.

## MTEB (Massive Text Embedding Benchmark)

Also hosted on Hugging Face. Standard benchmark for comparing embedding models across retrieval, classification, clustering, STS, and other tasks. Use for embedding model selection.

## Related Concepts

- [[Transformer Architecture]] — transformers library implements these architectures
- [[Text Embeddings and Semantic Search]] — sentence-transformers, MTEB
- [[LLM Fine-Tuning]] — peft, bitsandbytes, trl
- [[Source: Hands-On Large Language Models]]

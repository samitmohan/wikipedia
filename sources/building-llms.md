---
title: "Source: Build a Large Language Model (From Scratch)"
tags: [source, cs, reading]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Build a Large Language Model (From Scratch)

**Type**: book
**Author**: Sebastian Raschka, PhD
**Date**: 2025
**Publisher**: Manning Publications
**Link**: https://www.manning.com/books/build-a-large-language-model-from-scratch
**Code**: https://github.com/rasbt/LLMs-from-scratch

## Summary

Raschka walks through building a GPT-2-class LLM entirely from scratch in PyTorch - no wrapper libraries, no abstraction hiding the mechanics. The book is organized around three stages: data preparation and architecture implementation, pretraining on unlabeled text, and fine-tuning for specific tasks. The stated goal is that readers who code along will understand ChatGPT-class models at the level of individual tensor operations.

The book's primary contribution is pedagogical compression: it traces the full pipeline from raw text to a working assistant in one coherent thread. Each concept is implemented before the next is introduced, so the reader builds self-attention before multi-head attention, then causal masking, then the full GPT block, then the training loop. Raschka's background as both a researcher and educator shows - the explanations build intuition without oversimplifying the math.

Stage 2 (pretraining) implements cross-entropy loss on next-token prediction, discusses temperature and top-k sampling for text generation, and walks through loading OpenAI's released GPT-2 weights into the from-scratch implementation. Stage 3 covers both classification fine-tuning (spam detection) and instruction fine-tuning using an Alpaca-style dataset, including the prompt formatting, custom collation with per-batch padding, and masking padding tokens from the loss. Appendix E covers LoRA as a parameter-efficient alternative to full fine-tuning.

## Key Points

- LLMs are trained via self-supervised next-token prediction; no human-labeled data required for pretraining
- The transformer consists of encoder and decoder; GPT-style models use the decoder only (causal, unidirectional attention)
- [[Tokenization]] with BPE (via tiktoken) converts raw text to integer IDs; GPT-2 uses a vocab of 50,257 tokens
- Token embeddings plus positional embeddings are learned jointly during training, not fixed
- Self-attention computes query/key/value projections; causal masking prevents attending to future positions
- Multi-head attention splits the embedding dimension across heads, then projects the concatenated result back
- Layer normalization (pre-norm variant) and residual connections stabilize training of deep stacks
- Pretraining loss is cross-entropy over next-token logits; perplexity is the exponentiated average loss
- Decoding strategies: greedy (argmax), temperature scaling (sharpen/flatten distribution), top-k sampling
- Classification fine-tuning appends a linear head to the last token's embedding; only the head (or head + last few layers) needs to be trained
- Instruction fine-tuning uses an Alpaca-style prompt template (`### Instruction / ### Input / ### Response`); training loss is computed only on the response tokens
- [[LoRA]] approximates weight updates as low-rank products AB, reducing trainable parameters by orders of magnitude while often matching full fine-tuning accuracy

## Connections

- [[Neural Networks]] - foundation; LLMs are deep neural networks with transformer blocks
- [[Transformer Architecture]] - the architectural substrate; book implements encoder-decoder overview then focuses on GPT decoder-only
- [[Tokenization]] - chapter 2 covers BPE, vocabulary construction, sliding window data sampling (new page)
- [[LLM Pretraining]] - chapter 5 implements the full training loop, loss computation, and decoding (new page)
- [[LLM Fine-Tuning]] - chapters 6-7 cover classification and instruction fine-tuning (new page)
- [[LoRA]] - appendix E covers parameter-efficient fine-tuning via low-rank adaptation (new page)
- [[Inference Optimization]] - decoding strategies (temperature, top-k) discussed in chapter 5
- [[Modern LLM Architectures]] - GPT-2 architecture implemented in detail; connections to GPT-3, ChatGPT
- [[Sebastian Raschka]] - author; also maintains the LLM Architecture Gallery
- [[Source: LLM Architecture Gallery]] - companion web resource by the same author

## Quotes

> "I believe that developing confidence with each part of the fundamental concepts and underlying code is crucial for success. This not only helps in fixing bugs and improving performance but also enables experimentation with new ideas."

> "Next-word prediction is sensible because it harnesses the inherent sequential nature of language to train models on understanding context, structure, and relationships within text. Yet, it is a very simple task, and so it is surprising to many researchers that it can produce such capable models."

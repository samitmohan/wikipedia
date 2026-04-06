---
title: LLM Pretraining
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# LLM Pretraining

Pretraining is the first and most compute-intensive stage of building an LLM. The model learns from raw, unlabeled text via self-supervised learning - no human annotation required.

## Objective: Next-Token Prediction

The pretraining task is to predict the next token given all preceding tokens. This is a proxy task that forces the model to internalize grammar, facts, reasoning patterns, and world knowledge in order to minimize prediction error across a diverse corpus.

Given sequence `[t1, t2, ..., tN]`, the model produces logits over the vocabulary for each position. Training minimizes cross-entropy loss against the shifted targets:

```
Loss = -sum(log P(t_{i+1} | t_1, ..., t_i)) / N
```

**Perplexity** is the exponential of average cross-entropy loss and is easier to interpret: a perplexity of 100 means the model is as uncertain as choosing uniformly among 100 tokens.

## Training Loop

Standard PyTorch training loop:
1. Forward pass: compute logits
2. Compute cross-entropy loss (compare logits to targets)
3. Backward pass: compute gradients
4. Optimizer step: update weights (AdamW is standard)
5. Zero gradients

The loss is computed over all positions in the context window simultaneously, so a single forward pass over a sequence of length L provides L training signal pairs.

## Training vs. Validation Loss

Tracking both training loss and held-out validation loss is essential:
- Divergence (train loss drops, val loss plateaus or rises) indicates overfitting
- For GPT-scale models trained on internet text, overfitting is rarely the issue - underfitting is more common because one epoch over a trillion tokens is still limited

## Decoding Strategies

After pretraining, the model generates text autoregressively. Several strategies exist to convert logits to tokens:

**Greedy decoding**: always pick argmax. Fast but repetitive - the model can loop.

**Temperature scaling**: divide logits by temperature T before softmax.
- T < 1: sharpens distribution, more deterministic
- T > 1: flattens distribution, more random/creative
- T = 1: original softmax probabilities unchanged

**Top-k sampling**: restrict sampling to the top-k highest probability tokens, then renormalize. Common values: k = 50 for creative tasks, lower for factual.

**Top-p (nucleus) sampling**: sample from the smallest set of tokens whose cumulative probability exceeds p. Adapts the candidate set dynamically to the shape of the distribution.

In practice, temperature + top-k or top-p are combined. Temperature is applied first to reshape the logits, then top-k/top-p filters the candidates.

## Loading Pretrained Weights

Training from scratch requires massive compute. In practice:
- Start from OpenAI's released GPT-2 weights (available via the `gpt2` package)
- Load into a custom `GPTModel` class by matching parameter shapes
- Continue pretraining on domain-specific data, or proceed directly to fine-tuning

GPT-2 model sizes and their parameter counts:
- Small: 124M
- Medium: 355M
- Large: 774M
- XL: 1558M

## Self-Supervised Learning

Pretraining is self-supervised: the labels (next tokens) come from the data itself. This is what makes pretraining scalable - billions of training examples can be extracted from text corpora without any human labeling effort.

The pretrained model is a **foundation model** (or base model): it has broad language understanding but is not yet aligned with user intent or specific task formats. [[LLM Fine-Tuning]] addresses this.

## Connections

- [[Transformer Architecture]] - the model being pretrained
- [[Tokenization]] - data pipeline feeding the training loop
- [[LLM Fine-Tuning]] - the stage that follows pretraining
- [[Neural Networks]] - training mechanics (backpropagation, optimizers)
- [[Distributed Training]] - how pretraining is parallelized across GPUs at scale
- [[Source: Build a Large Language Model (From Scratch)]] - chapter 5 implementation

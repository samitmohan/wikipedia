---
title: Transformer Architecture
tags: [concept, cs, llm, transformers]
created: 2026-04-06
updated: 2026-04-06
sources: 3
---

# Transformer Architecture

The core architecture underlying all modern large language models. A stack of identical blocks, each combining self-attention with a feed-forward network.

## Tokenization

Text is converted to integers via **Byte Pair Encoding (BPE)**:
1. Start with individual characters
2. Iteratively merge the most frequent adjacent pair
3. Repeat until vocabulary size reached (~50K tokens for GPT-2)

BPE balances vocabulary size vs. sequence length. Common words get single tokens; rare words split into subword pieces. Special tokens: `[BOS]`, `[EOS]`, `[PAD]`.

## Embeddings

Token IDs are mapped to dense vectors via a lookup table (embedding matrix, shape V × d_model). Tokens appearing in similar contexts drift together during training. The famous "king − man + woman ≈ queen" is a side-effect.

**Positional encoding** is added element-wise to inject order information. Sinusoidal PE uses alternating sin/cos at different frequencies for each dimension — one key property is that it is *not learned*, which allows the model to generalize to sequence lengths unseen during training ([[Source: The Annotated Transformer]]). RoPE (used in LLaMA) rotates query/key vectors instead, enabling better length extrapolation.

## Self-Attention

Each token produces Q (query), K (key), V (value) by linear projection of its embedding:
- Q: "What am I looking for?"
- K: "What do I contain?"
- V: "What information do I provide?"

```
Attention(Q, K, V) = softmax(Q·Kᵀ / √d_k) · V
```

Scaling by √d_k prevents softmax saturation: dot products grow in magnitude with dimensionality, pushing softmax into near-zero-gradient regions without it ([[Source: The Annotated Transformer]]). Output for each token is a weighted blend of all value vectors - the weights encoding semantic relevance.

## Multi-Head Attention

Run h parallel attention heads, each in a d_model/h dimensional subspace. Splitting into h heads forces each head to operate in a lower-dimensional subspace, enabling the model to jointly attend to different types of relationships at the same position — syntax, coreference, long-range semantics — rather than producing a single blended view ([[Source: The Annotated Transformer]]). Outputs are concatenated and projected back:

```
MultiHead(Q,K,V) = Concat(head_1,...,head_h) · W_O
```

GPT-2: 12 heads × 64 dims = 768 d_model.

## Encoder-Decoder Structure

The original Transformer (Vaswani et al., 2017) is encoder-decoder ([[Source: The Annotated Transformer]]):

- **Encoder**: a stack of N identical blocks, each with self-attention + FFN. Processes the entire input sequence in parallel and produces a set of continuous representations.
- **Decoder**: a stack of N identical blocks with *three* sublayers: masked self-attention (causal), cross-attention over encoder output, and FFN. Cross-attention lets each decoder position attend to all encoder positions — the mechanism by which the decoder "reads" the input.
- **Cross-attention**: queries come from the decoder; keys and values come from the encoder's output. Allows the decoder to focus on relevant input positions at each generation step.

GPT-style models (decoder-only) discard the encoder and cross-attention entirely, relying solely on causal self-attention over a single sequence.

## Causal Masking

For autoregressive generation, future tokens are masked to -∞ before softmax. Lower-triangular mask: token t can only attend to positions ≤ t.

## Transformer Block (Pre-Norm)

```
x → LayerNorm → MHA → + residual
  → LayerNorm → FFN → + residual
```

**Pre-norm** (GPT-2 onward) applies normalization before the sub-layer. More training-stable than post-norm. Residual connections allow gradients to flow directly to early layers.

**FFN**: expand d_model → 4×d_model → d_model with GELU (ReLU in original Vaswani). Applied position-wise — independently and identically to each position with no cross-position mixing. All cross-position interaction happens exclusively in attention ([[Source: The Annotated Transformer]]). The expansion allows learning complex transformations in higher dimensions.

## LayerNorm

Normalizes per sample across the feature dimension (not batch). Mean + variance computed from the token's own vector, then scale (γ) and shift (β) learned. Works with variable-length sequences; no batch dependency.

## GPT Architecture

Decoder-only transformer: single stack with causal mask. Training objective: predict the next token at every position. Cross-entropy loss over shifted targets.

**GPT-2 parameters**: 124M total
- Token embeddings: 50,257 × 768 = 38.6M
- Position embeddings: 1,024 × 768 = 0.8M
- 12 blocks × (attention + FFN layers) ≈ 85M
- Output head: weight-tied to token embeddings

## Sampling Strategies

| Strategy | Description | Use |
|----------|-------------|-----|
| Greedy | Always pick highest P | Factual tasks |
| Top-k | Sample from top k tokens | General use |
| Top-p (nucleus) | Sample until cumulative P > p | Adaptive k |
| Temperature | Scale logits before softmax | Creativity control |

Temperature T<1 sharpens distribution (more deterministic); T>1 flattens it (more random).

## QK-Norm

A normalization applied to Q and K vectors before attention score computation, separate from LayerNorm on the residual. Stabilizes training of large models by preventing Q·K dot products from exploding. Adopted in Qwen3, Gemma 3/4, OLMo 2/3, GLM-4.5/4.7, MiniMax M2/M2.5, Sarvam 30B. Not present in GPT-2, Llama 3, or original DeepSeek V3.

## Sliding-Window (Local) Attention

Limits each token's attention to a fixed window of nearby positions rather than the full sequence. Reduces O(n²) attention to O(n·w). Combined with periodic **global** layers that attend to the full sequence. Common pattern: 5:1 or 3:1 local/global ratio. Used in Gemma 3/4, Llama 4 (chunked + full), OLMo 3, GPT-OSS, Arcee Trinity, Step 3.5, Tiny Aya. KV cache per token is reduced because local layers only cache the window.

## NoPE (No Positional Encoding)

Deliberately omitting positional encoding in selected layers. Motivated by the observation that some layers learn position-agnostic pattern matching. SmolLM3 (3B) uses periodic NoPE layers interleaved with RoPE layers. Sarvam 105B uses NoPE + RoPE together.

## Connections

- [[Neural Networks]] - foundational building blocks
- [[Modern LLM Architectures]] - LLaMA, MoE, Mamba variants; 51-model landscape overview
- [[DeepSeek Architecture]] - MLA, MoE, advanced modifications
- [[Distributed Training]] - how large models are trained across GPUs
- [[Inference Optimization]] - KV cache, batching at serving time
- [[Sasha Rush]] - author of The Annotated Transformer, canonical implementation walkthrough

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 2
- [[Source: LLM Architecture Gallery]] - QK-Norm, sliding-window attention, NoPE across 51 models
- [[Source: The Annotated Transformer]] - implementation-level detail: sinusoidal PE rationale, √d_k scaling, multi-head subspace intuition, encoder-decoder structure, position-wise FFN

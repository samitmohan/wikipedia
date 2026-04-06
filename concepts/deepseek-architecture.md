---
title: DeepSeek Architecture
tags: [concept, cs, llm, transformers, moe, inference]
created: 2026-04-06
updated: 2026-04-06
sources: 2
---

# DeepSeek Architecture

DeepSeek-V3 is a 671B parameter MoE model with four architectural innovations that together achieve frontier-model performance at ~$5.6M training cost - ~18x cheaper than GPT-4.

## 1. Multi-Head Latent Attention (MLA)

**Problem**: Standard MHA KV cache grows linearly with sequence length. At 128K context, a 70B model needs ~40 GB for KV cache alone.

**Solution**: Compress K and V into a low-rank latent vector cKV:

```
c_KV = x · W_DKV       (down-project: d_model → d_c)
K    = c_KV · W_UK     (up-project: d_c → h × d_h)
V    = c_KV · W_UV     (up-project: d_c → h × d_h)
```

Cache only cKV (512 dims) instead of full K+V (8192 dims per token) = **16x compression**.

RoPE is applied to only a small subset of key/query dimensions to preserve positional encoding without interfering with the compressed representation.

**KV cache comparison per token per layer**:
- MHA: 16K bytes
- GQA (8 KV heads): 4K bytes
- MLA: 1K bytes

For DeepSeek-V3 at 128K context: MLA reduces KV cache from ~100 GB to ~6 GB.

## 2. Fine-Grained MoE with Shared Experts

**Architecture**: 61 layers total (3 dense + 58 MoE). Each MoE layer has:
- 256 routed experts (SwiGLU FFNs)
- 1 shared expert (always active)
- Top-8 routing per token

**Shared expert innovation**: Captures universal knowledge that all tokens need. Routed experts then specialize in rarer patterns. Eliminates redundant storage of common knowledge across routed experts.

**Model stats**:
- Total params: 671B
- Active params per token: 37B (~5.5% of total)
- Active ratio is much lower than Mixtral (39B of 46.7B active)

## 3. Auxiliary-Loss-Free Load Balancing

**Problem**: Standard load balancing loss conflicts with language modeling objective. Too large → hurts quality; too small → expert collapse.

**Solution**: Dynamic bias adjustment:
```
g_i = s_i + b_i
if expert_i is overloaded: b_i ← b_i - gamma
if expert_i is underloaded: b_i ← b_i + gamma
```

No auxiliary loss in the training objective. Balance achieved through router bias adjustment alone.

## 4. Multi-Token Prediction (MTP)

Each position predicts not just t+1 but also t+2, t+3 using sequential prediction heads:
- Head 1 predicts t+1
- Head 2 sees Head 1's prediction + hidden state → predicts t+2
- Etc.

**Training benefit**: Richer gradient signal per position.

**Inference benefit**: Speculative decoding built-in. Main forward pass produces 3 token predictions; verification pass confirms them in one step. DeepSeek reports **1.8x TPS improvement**.

## 5. FP8 Mixed Precision Training

First production model to train end-to-end in FP8. Two FP8 formats used:
- **E4M3** (4 exponent bits, 3 mantissa): Higher precision → forward pass weights/activations
- **E5M2** (5 exponent bits, 2 mantissa): Wider range → backward pass gradients

**Per-block dynamic scaling** (128-element blocks): Prevents overflow/underflow by computing a scale factor that maps each block's actual range into FP8's representable range.

**Savings**:
- GEMM throughput: ~2x vs BF16 on H100/H800
- Activation memory: ~50% reduction
- Overall training cost: ~40% lower than BF16

## Training Scale

- **Compute**: 2.788M H800 GPU-hours for pre-training on 14.8T tokens
- **Cost**: ~$5.6M total
- **Vocabulary**: 129,280 tokens
- **Context**: 128K tokens

## Why Cost is So Low

Three compounding factors:
1. MoE sparsity: 37B of 671B params active → ~18x FLOP reduction vs dense
2. FP8 training: ~2x throughput over BF16
3. Engineering: custom communication kernels, pipeline parallelism, efficient expert placement

## DeepSeek V3.2 (Dec 2025)

Successor to V3: same 671B/37B-active MoE spine, MLA attention, but adds **DeepSeek Sparse Attention** to cut long-context inference cost. MIT licensed.

## Industry Influence

MLA and the DeepSeek V3 MoE pattern were broadly adopted in the 12 months after V3's release. Per [[Source: LLM Architecture Gallery]], models that adopted MLA include:
- Mistral Large 3 (673B, Dec 2025)
- Kimi K2 / K2.5 (1T, Jul 2025 / Jan 2026)
- Sarvam 105B (Mar 2026)
- Mistral Small 4 (119B, Mar 2026)
- GLM-5 (744B, Feb 2026)
- Kimi Linear (hybrid, uses MLA for the attention layers)
- Ling 2.5 (hybrid, Lightning Attention + MLA)

The 61-layer MLA stack from V3 is literally reproduced in Kimi K2, Kimi K2.5, DeepSeek R1, DeepSeek V3.2, and Mistral Large 3 - the most-copied architecture in the gallery.

## Connections

- [[Transformer Architecture]] - base architecture MLA extends
- [[Modern LLM Architectures]] - broader MoE context
- [[Distributed Training]] - expert parallelism, 5D training
- [[Inference Optimization]] - MTP speculative decoding
- [[Reasoning Models]] - GRPO used for RL training

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 3
- [[Source: LLM Architecture Gallery]] - DeepSeek V3, R1, V3.2 fact sheets; industry influence data

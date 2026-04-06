---
title: "Source: LLM Architecture Gallery"
tags: [source, cs, llm, transformers, moe]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# LLM Architecture Gallery

**Type**: web reference / living gallery
**Author**: Sebastian Raschka, PhD
**Date**: Ongoing (last updated April 6, 2026)
**Link**: https://sebastianraschka.com/llm-architecture-gallery/

## Summary

A curated visual reference collecting architecture diagrams and fact sheets for 60+ decoder-only LLMs, drawn from Raschka's "Ahead of AI" blog and model technical reports. Each entry includes a standardized fact sheet: parameter count (total and active for MoE), context window, attention type, layer composition, KV cache size per token, license, and release date. An interactive diff tool allows side-by-side comparison of any two models.

The gallery is most valuable as a snapshot of how the architecture landscape diversified from 2019 (GPT-2's 1K context, MHA) to 2026 (1T-parameter MoE hybrids with 1M context, MLA, linear attention, and Mamba-2 layers). It serves as an index back to deeper blog posts covering each model's design choices in detail. The gallery is also available as a physical poster (Redbubble) and digital download (Gumroad).

The 51 models span dense transformers, sparse MoE, recurrent (xLSTM), and hybrid architectures (Mamba-2 + attention, DeltaNet + attention, Lightning Attention + MLA). The dominant pattern post-2024 is sparse MoE with GQA or MLA attention, 128K+ context, QK-Norm, and Apache 2.0 / MIT licensing - mirroring the influence of [[DeepSeek Architecture]] on the broader open-source ecosystem.

## Key Points

- 60+ models catalogued as of April 2026, ranging from GPT-2 XL (1.5B, 2019) to Kimi K2/Ling 2.5 (1T, 2025-2026)
- Decoder types: Dense, Sparse MoE, Hybrid MoE, Dense Hybrid, Sparse Hybrid, Recurrent
- MLA (Multi-Head Latent Attention) spread beyond DeepSeek to Mistral Large 3, Kimi K2/K2.5, Sarvam 105B, Mistral Small 4, GLM-5 - becomes a new standard for large MoE models
- QK-Norm adoption is widespread in 2025 models (Qwen3, OLMo 2/3, Gemma 3/4, GLM) for training stability
- Sliding-window / local-global attention is used by Gemma 3/4, Llama 4, OLMo 3, Arcee Trinity, Step 3.5, GPT-OSS, Tiny Aya, Xiaomi MiMo
- xLSTM (7B) is the sole purely recurrent model in the gallery - no self-attention at all
- Hybrid SSM/attention models: Nemotron 3 Nano (Mamba-2 + GQA), Qwen3 Next / Qwen3.5 (DeltaNet + Gated Attention), Kimi Linear and Ling 2.5 (linear attention variants)
- GPT-OSS (OpenAI's first open-weight model, Aug 2025): MoE with alternating sliding-window/global GQA
- Context windows grew from 1,024 (GPT-2) to 1,000,000 tokens (Llama 4 Maverick, Nemotron 3 Nano/Super, Kimi Linear)
- Active parameter ratios in MoE models: typically 3-17% of total params active per token
- KV cache per token ranges from ~6 KiB (Nemotron Nano, MLA models) to 512 KiB (OLMo 2 MHA) - MLA models are 50-80x more cache-efficient

## Model Roster by Architecture Type

### Dense Transformers
GPT-2 XL (1.5B), Llama 3 (8B), Llama 3.2 (1B), OLMo 2 (7B), Gemma 3 (27B, 270M), Mistral Small 3.1 (24B), Qwen3 (32B, 8B, 4B), SmolLM3 (3B), Phi-4 (14B), Nanbeige 4.1 (3B), Tiny Aya (3.35B), Gemma 4 (31B), OLMo 3 (32B, 7B)

### Sparse MoE
DeepSeek V3 (671B), DeepSeek R1 (671B), DeepSeek V3.2 (671B), Llama 4 Maverick (400B), Qwen3 (235B-A22B), Kimi K2 (1T), Kimi K2.5 (1T), GLM-4.5 (355B), GLM-4.7 (355B), GLM-5 (744B), GLM-4.5-Air (106B), GPT-OSS (120B, 20B), Grok 2.5 (270B), MiniMax M2 (230B), MiniMax-M2.5 (230B), Mistral Large 3 (673B), Mistral Small 4 (119B), Arcee AI Trinity Large (400B), Xiaomi MiMo-V2-Flash (309B), Step 3.5 Flash (196B), Qwen3 Coder Flash (30B-A3B), Gemma 4 (26B-A4B), Sarvam (30B, 105B), INTELLECT-3 (106B)

### Hybrid (SSM + Attention)
Nemotron 3 Nano (30B-A3B, 4B), Nemotron 3 Super (120B-A12B) - Mamba-2 + GQA
Qwen3 Next (80B-A3B), Qwen3.5 (397B) - DeltaNet + Gated Attention
Kimi Linear (48B-A3B) - Delta Attention + MLA
Ling 2.5 (1T) - Lightning Attention + MLA

### Recurrent
xLSTM (7B) - mLSTM blocks only, no self-attention

## Notable Architecture Trends (2024-2026)

| Trend | Representative Models |
|-------|----------------------|
| MLA replacing GQA at scale | DeepSeek V3/R1/V3.2, Kimi K2/K2.5, Mistral Large 3/Small 4, GLM-5, Sarvam 105B |
| QK-Norm for stability | Qwen3, Gemma 3/4, OLMo 2/3, GLM-4.5/4.7, MiniMax M2/M2.5 |
| Sliding-window + global layers | Gemma 3/4, Llama 4, OLMo 3, GPT-OSS, Arcee Trinity, Step 3.5 |
| Linear/state-space hybrids | Nemotron 3, Qwen3 Next, Qwen3.5, Kimi Linear, Ling 2.5 |
| 1M token context | Llama 4 Maverick, Nemotron 3 Nano/Super, Kimi Linear |
| 1T parameter scale | Kimi K2, Kimi K2.5, Ling 2.5 |
| No positional encoding (NoPE) layers | SmolLM3, Sarvam 105B |

## Connections

- [[Sebastian Raschka]] - author; gallery extends his "Ahead of AI" blog series
- [[Modern LLM Architectures]] - high-level survey enriched by gallery data
- [[Transformer Architecture]] - foundational architecture (GPT-2 is the baseline)
- [[DeepSeek Architecture]] - MLA, shared MoE, MTP design that influenced the field
- [[Reasoning Models]] - DeepSeek R1 in gallery; reasoning-oriented models (Sarvam, INTELLECT-3)
- [[Inference Optimization]] - KV cache comparisons per model are central data points
- [[Small Language Models]] - SmolLM3, Nanbeige 4.1, Phi-4, Tiny Aya, Gemma 3 270M
- [[Source: Build a Large Language Model (From Scratch)]] - same author; book builds GPT-2 from scratch

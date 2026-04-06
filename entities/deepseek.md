---
title: DeepSeek
tags: [entity, cs, llm]
created: 2026-04-06
updated: 2026-04-06
sources: 2
---

# DeepSeek

Chinese AI company (founded 2023) known for producing frontier-class LLMs at dramatically lower cost than Western counterparts. Notable for open-sourcing their models.

## Key Models

**DeepSeek-V3** (Dec 2024):
- 671B total parameters, 37B active per token (MoE)
- Training cost: ~$5.6M on 2048 H800 GPUs (2.788M GPU-hours)
- 14.8T token pre-training
- 128K context, 129K vocab
- Innovations: MLA, shared experts MoE, MTP, FP8 training

**DeepSeek-R1** (Jan 2025):
- Reasoning model trained with GRPO (not PPO)
- Same 671B/37B-active MoE architecture as V3; MIT licensed
- Chain-of-thought reasoning explicitly generated
- Reasoning distillation: smaller R1-Distill models trained on R1's reasoning traces

**DeepSeek V3.2** (Dec 2025):
- Successor to V3; adds DeepSeek Sparse Attention for long-context inference efficiency
- Same 671B total / 37B active (5.5%) MoE layout, 61 MLA layers, 128K context
- MIT licensed

## Key Architectural Innovations

| Innovation | Benefit |
|-----------|---------|
| MLA (Multi-Head Latent Attention) | 16x KV cache reduction |
| Shared expert MoE | Better specialization, less redundancy |
| Auxiliary-loss-free load balancing | Better quality with balanced routing |
| Multi-Token Prediction | 1.8x inference throughput via speculative decoding |
| FP8 training | ~2x throughput, ~40% lower training cost |

See [[DeepSeek Architecture]] for technical details.

## Significance

DeepSeek demonstrated that frontier model capabilities don't require massive compute budgets if the architecture is designed efficiently. DeepSeek-V3's $5.6M training cost vs. ~$65-100M estimated for GPT-4 and Gemini Ultra challenged assumptions about the compute requirements for frontier AI.

## Connections

- [[DeepSeek Architecture]] - technical deep dive
- [[Reasoning Models]] - GRPO training method used for R1
- [[Distributed Training]] - training infrastructure used

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 3
- [[Source: LLM Architecture Gallery]] - V3, R1, V3.2 fact sheets

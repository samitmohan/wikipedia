---
title: Small Language Models (SLMs)
tags: [concept, cs, llm, efficiency]
created: 2026-04-06
updated: 2026-04-06
sources: 2
---

# Small Language Models (SLMs)

Models in the 1-7B parameter range designed for edge deployment, low latency, and constrained compute. Achieving large-model quality at small-model cost requires compression and training efficiency techniques.

## Why Small Models Matter

- Edge/mobile deployment (no cloud dependency, privacy)
- Low inference latency and cost
- Specialization: small models fine-tuned on narrow domains outperform larger general models on those tasks
- Cost: running 7B vs 70B is ~10x cheaper per inference

## Knowledge Distillation

Train a small **student** model to mimic a large **teacher** model's behavior. Two forms:

**Output distillation**: student learns to match teacher's soft probability distribution over vocabulary (not just the argmax). Soft targets contain more information - "this word is 0.3 likely, that word 0.2 likely" teaches more than "this word is correct."

Loss: KL divergence between teacher and student distributions at each position.

**Feature distillation**: student also learns to match teacher's intermediate representations (hidden states, attention maps). Harder to set up but more effective for very small students.

**Reasoning distillation**: student learns from teacher's chain-of-thought outputs (DeepSeek R1's approach: distill reasoning traces, not just answers).

## Quantization

Reduce weight precision from FP32/FP16 to INT8/INT4/INT2 to compress model size and speed up inference.

**Post-Training Quantization (PTQ)**: quantize after training, no retraining needed. Fast but accuracy loss.

**Quantization-Aware Training (QAT)**: simulate quantization during training. Better accuracy, more expensive.

**Common formats**:
- INT8: ~2x memory reduction, minimal quality loss
- INT4 (NF4, Q4_0): ~4x reduction, small but noticeable quality loss
- GGUF/llama.cpp formats: mixed-precision quantization per layer

**AWQ, GPTQ**: popular INT4 methods that minimize quantization error by finding optimal scales.

## Pruning

Remove parameters that contribute little to model outputs.

**Magnitude pruning**: remove weights below a threshold. Simple but often requires retraining to recover accuracy.

**Structured pruning**: remove entire attention heads, FFN neurons, or layers. Produces compact model that doesn't need sparse compute support.

**SparseGPT**: prune large models in one-shot (no retraining) by solving a layer-wise reconstruction problem.

## LoRA (Low-Rank Adaptation)

Fine-tune large models efficiently by training only low-rank updates:

```
W' = W₀ + ΔW = W₀ + B·A
```
where B ∈ R^(d×r), A ∈ R^(r×k), and r << min(d,k).

Only A and B are trained (millions of params instead of billions). W₀ (frozen) + B·A (low-rank delta) is the effective weight during inference.

**QLoRA**: combine 4-bit quantization with LoRA. Fine-tune 65B models on a single 48GB GPU. Used widely for instruction tuning.

Rank r is the key hyperparameter: r=8-64 is typical. Higher r = more expressivity, more parameters, slower training.

## Speculative Decoding

Use a small **draft model** to generate K tokens speculatively, then verify with the large **target model** in a single forward pass.

If draft tokens match what the target would generate, accept all K - achieving K× speedup. If a token differs, accept up to the mismatch and continue.

Speedup depends on draft acceptance rate (typically 60-80% → 2-3x throughput). Draft model must be fast (small) and accurate (similar distribution to target).

## Efficient Architectures for SLMs

- **GQA/MQA**: reduce KV cache (especially important at small model scales)
- **Flash Attention**: memory-efficient attention computation
- **Longer training on more data**: Chinchilla laws suggest small models are often undertrained
- **Better data curation**: quality over quantity matters more for small models

## Compact Models in the Gallery (2025-2026)

From [[Source: LLM Architecture Gallery]], notable sub-7B open models:

| Model | Params | Context | Architecture | Notable |
|-------|--------|---------|--------------|---------|
| Gemma 3 (270M) | 270M | 128K | Dense, SWA | Tiny but 128K context |
| Llama 3.2 (1B) | 1B | 128K | GQA | On-device Llama |
| SmolLM3 (3B) | 3B | 131K | GQA + NoPE | Periodic no-pos-enc layers |
| Nanbeige 4.1 (3B) | 3B | 262K | GQA | On-device oriented |
| Tiny Aya (3.35B) | 3.35B | 8,192 | GQA + SWA | Multilingual, parallel blocks |
| Qwen3 (4B) | 4B | 32K | GQA + QK-Norm | Compact Qwen3 |
| Nemotron 3 Nano (4B) | 4B | 262K | Mamba-2 + 4 GQA | 4 attention layers only |
| Phi-4 (14B) | 14B | 16K | GQA | Quality-data-focused |

Key observation: even sub-4B models now routinely have 128K+ context via sliding-window attention. Quality training data (Phi approach) and architecture efficiency (Mamba-2, NoPE) are the primary levers at small scale.

## Phi Family (Microsoft)

Phi-4 (14B, Dec 2024): GQA with RoPE, 16K context, MIT license. Dense transformer. Demonstrated high quality-to-parameter ratio through data curation. Predecessor Phi-3 used sliding-window; Phi-4 dropped this for full GQA.

Original insight: high-quality synthetic training data can make 2-7B models competitive with 70B models on many benchmarks. "Textbooks are all you need."

## Connections

- [[Neural Networks]] - fundamentals of training
- [[Transformer Architecture]] - architecture being compressed
- [[Inference Optimization]] - quantization + batching at serving time
- [[Reasoning Models]] - reasoning distillation (DeepSeek R1)

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 9
- [[Source: LLM Architecture Gallery]] - sub-7B model fact sheets

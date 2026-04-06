---
title: Inference Optimization
tags: [concept, cs, llm, inference, vllm]
created: 2026-04-06
updated: 2026-04-06
sources: 3
---

# Inference Optimization

Techniques to serve LLMs efficiently at scale: maximizing throughput, minimizing latency, and reducing memory waste. Production serving is fundamentally different from training.

## The KV Cache

During autoregressive generation, each new token needs attention over all previous tokens. Recomputing K and V for past tokens on every step is prohibitively expensive. The **KV cache** stores K and V tensors for each token as it's generated, reusing them for subsequent steps.

**Memory**: KV cache size = 2 × num_layers × num_heads × head_dim × seq_len × precision
For a 13B model at 4K context: ~1.7 GB per request.

**Per-token KV cache (bf16) across attention types** - from [[Source: LLM Architecture Gallery]]:
- MHA (OLMo 2 7B): 512 KiB/token - highest
- GQA standard: 128-256 KiB/token
- MLA (DeepSeek V3, Kimi K2): 68.6 KiB/token
- Mamba-2 hybrid (Nemotron 3 Nano): ~6 KiB/token
- Linear attention (Kimi Linear, Ling 2.5): 7.9-11.2 KiB/token - lowest

MLA is ~50-80x more cache-efficient than MHA; this is the primary practical motivation for its adoption at large scale.

**Problem**: with variable-length requests in a serving system, naively pre-allocating KV cache leads to massive fragmentation - 60-80% of memory wasted.

## PagedAttention (vLLM)

Inspired by OS virtual memory. The KV cache is divided into fixed-size **pages** (blocks). A **block table** maps logical sequence positions to physical memory pages. Pages are allocated on demand and can be non-contiguous in physical memory.

```
Logical KV Cache         Physical GPU Memory
Block 0 [t0-t15]  ──→   Page 3 (physical)
Block 1 [t16-t31] ──→   Page 7 (physical)
Block 2 [t32-t47] ──→   Page 1 (physical)
```

**Benefits**:
- Near-zero internal fragmentation (pages are fully utilized)
- Copy-on-write sharing: multiple requests share the same prompt's KV cache pages (prefix caching)
- Enables continuous batching

## Continuous Batching

Traditional batching: wait for a fixed batch to finish before accepting new requests. Causes head-of-line blocking.

**Continuous batching (iteration-level scheduling)**: after each generation step, check if any sequence has finished and insert new requests immediately. GPU is never idle waiting for slow requests.

Result: much higher throughput, lower average latency. Essentially the key algorithmic innovation that makes LLM serving at scale practical.

## Speculative Decoding

Use a small **draft model** to propose K tokens, then verify all K in a single target model forward pass.

```
Draft:  [token₁, token₂, token₃, token₄]  (1 small model call)
Verify: run target model on all positions simultaneously  (1 large model call)
Accept: tokens up to first mismatch  (0-K tokens accepted)
```

Ideal speedup: K × acceptance_rate. Typical acceptance rate 60-80% → 2-3x throughput on tasks where next tokens are predictable.

**Variants**:
- External draft model (separate small model)
- MTP heads (built into DeepSeek-V3, ~1.8x speedup)
- n-gram lookup (fast but low acceptance)
- Self-speculative decoding (draft from early layers)

## Quantization for Inference

- **INT8**: ~2x memory reduction, minimal quality loss. NVIDIA TensorRT-LLM, AWQ
- **INT4 (W4A16)**: weights in INT4, activations in FP16. ~4x model size reduction. Used by llama.cpp, GPTQ
- **FP8**: H100/H800 hardware support. Used in DeepSeek-V3 (E4M3 for weights/activations)

**Dynamic quantization of KV cache**: quantize KV cache to INT8/FP8 to fit more sequences in memory.

## Flash Attention

Tiling-based attention algorithm that avoids materializing the full N×N attention matrix. Processes attention in tiles that fit in SRAM, dramatically reducing HBM bandwidth requirements.

- Flash Attention 1: fused CUDA kernel
- Flash Attention 2: better GPU utilization
- Flash Attention 3: H100/H800 optimizations

Result: ~3-8x speedup for attention computation; enables longer context lengths within the same memory budget.

## vLLM Architecture

**Scheduler**: decides which requests to run each iteration (using continuous batching).
**Block manager**: manages PagedAttention block tables and physical memory.
**Worker**: runs the actual model forward pass (tensor parallel across GPUs if needed).
**Tokenizer**: async preprocessing pipeline.

vLLM achieves 2-4x higher throughput than HuggingFace transformers naive serving while supporting much longer sequences.

## Tensor Parallelism for Serving

Split model weights across GPUs (see [[Distributed Training]] tensor parallelism). For inference: column-parallel first FFN layer, row-parallel second layer, attention heads split across GPUs.

Unlike training, there's no pipeline parallelism overhead from microbatching during serving - each request passes through all layers sequentially.

## Batching Strategies

- **Dynamic batching**: group requests by similar sequence length to minimize padding waste
- **Chunked prefill**: interleave prefill (processing the prompt) and decode (generating tokens) to reduce time-to-first-token
- **Disaggregated prefill**: separate servers for prefill and decode phases (prefill is compute-bound, decode is memory-bandwidth-bound)

## Speculative Decoding Variants (Extended)

Beyond the basic draft-target approach:

- **EAGLE**: purpose-built draft model trained to accept hidden states (early/mid/late layers) as input. Under 1B params; high acceptance rate; go-to for general use. Implemented as a module attached to the target model for unified forward passes.
- **Medusa**: multiple additional decoder heads grafted onto the target model; inspired EAGLE; less used in production today.
- **N-gram speculation**: builds n-gram dictionary from input during prefill; very long draft sequences; best for code completion/revision where output closely mirrors input. No draft model needed.
- **Lookahead decoding**: generates n-grams during inference; more general than n-gram but requires extra compute.

Token acceptance rate degrades with higher temperature. Speculation is most useful at low batch sizes - disable dynamically at high batch sizes where compute is saturated.

## Quantization Number Formats

From highest to lowest precision commonly used in production inference:

| Format | Bits | Notes |
|--------|------|-------|
| BF16 | 16 | Training default; wider dynamic range than FP16 |
| FP16 | 16 | Common inference baseline |
| FP8 (E4M3) | 8 | Hopper+; sweet spot for performance/quality |
| MXFP8 | 8 | Blackwell+; microscaling with 32-param block scale factors |
| FP4 | 4 | Blackwell+; aggressive quantization |
| MXFP4 | 4 | Blackwell+; microscaling FP4 |
| NVFP4 | 4 | NVIDIA proprietary; block size 16 + global scale |

Quantization sensitivity (least to most risky): weights → activations → KV cache → attention. Attention (especially softmax) is almost never quantized.

FP8/MXFP8 is the practical sweet spot for production. NVFP4 shows promise but requires careful quality validation.

## Connections

- [[Transformer Architecture]] - KV cache structure comes from attention
- [[DeepSeek Architecture]] - MLA (16x KV cache reduction), MTP (speculative decoding)
- [[Small Language Models]] - draft models for speculative decoding
- [[Distributed Training]] - tensor/pipeline parallelism also used for serving
- [[Model Parallelism for Inference]] - TP/EP/PP for multi-GPU serving
- [[Disaggregated Serving]] - prefill/decode separation builds on these techniques
- [[Inference Hardware]] - ops:byte ratio determines which optimizations are bottleneck-relevant
- [[vLLM]] - implements continuous batching, PagedAttention, most techniques
- [[SGLang]] - alternative engine with strong MoE support
- [[TensorRT-LLM]] - highest-performance engine; NVIDIA-specific kernels

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 13
- [[Source: Inference Engineering]] - Chapters 2, 4, 5
- [[Source: LLM Architecture Gallery]] - KV cache per token data across 51 models

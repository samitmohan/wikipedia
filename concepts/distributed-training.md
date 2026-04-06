---
title: Distributed Training
tags: [concept, cs, llm, training, infrastructure]
created: 2026-04-06
updated: 2026-04-06
sources: 2
---

# Distributed Training (5D Parallelism)

Training trillion-parameter models requires splitting computation across thousands of GPUs. Five orthogonal dimensions of parallelism, each targeting a different bottleneck.

## 1. Data Parallelism (DP)

**Split**: batch dimension. Each GPU holds a full model copy, processes different data shards.

After backward pass, gradients are averaged across GPUs via **Ring AllReduce**:
1. **Reduce-Scatter**: Over N-1 steps, each GPU accumulates one chunk of the gradient
2. **All-Gather**: Distribute the fully-reduced chunks back to every GPU

Communication volume: 2(N-1)/N × D per GPU → approaches 2D regardless of GPU count. Near-linear throughput scaling.

**Use when**: Always (baseline strategy). Scales with more GPUs and larger batches.

## 2. Tensor Parallelism (TP)

**Split**: individual weight matrices. Requires high-bandwidth NVLink; works best within a single node.

- **Column-parallel**: split W along columns → each GPU computes partial outputs → concatenate
- **Row-parallel**: split W along rows → inputs must also be split → sum via AllReduce

MLP strategy (Megatron-LM): first layer column-parallel, second row-parallel. The output of the first is already split correctly for the second - only one AllReduce needed.

Attention: assign different heads to different GPUs. Output projection is row-parallel.

**Use when**: Model too large for one GPU. Requires high bandwidth (NVLink intra-node).

## 3. Pipeline Parallelism (PP)

**Split**: layer groups (stages). Each GPU holds contiguous layers. Data flows stage-by-stage.

**Pipeline bubble problem**: naive 1-batch pipeline leaves (P-1)/P of GPU time idle.

**GPipe schedule**: split into M microbatches. Run all forwards, then all backwards. Bubble = (P-1)/(P+M-1).

**1F1B schedule**: interleave forward/backward. Same bubble fraction as GPipe but peak memory ∝ P instead of M. Each GPU alternates: one forward microbatch, one backward microbatch.

**Interleaved 1F1B**: assign V non-contiguous chunks per GPU. Bubble ≈ (P-1)/(P+V·M-1). Further reduction at cost of complexity.

**Use when**: Model too large for one node. Communication is point-to-point (lower bandwidth needed).

## 4. Sequence Parallelism (SP)

**Split**: sequence dimension. Required when context windows exceed memory (128K+ tokens). Attention is O(S²) - doubling sequence length quadruples memory.

**Ring Attention**: each GPU holds a sequence chunk (Q, K, V). KV blocks rotate around a ring. Each GPU computes local attention while the next KV block is being transferred (communication overlapped with computation). Memory per GPU stays constant regardless of total sequence length.

**Ulysses (DeepSpeed)**: All-to-All communication converts sequence-split → head-split. Each GPU then does full-sequence attention on a subset of heads. Simpler implementation but requires head count divisible by parallelism degree.

**Use when**: Sequences exceed memory. Essential for 128K+ token contexts.

## 5. Expert Parallelism (EP)

**Split**: MoE expert sub-networks across GPUs. Different experts live on different GPUs.

Token routing requires **All-to-All**: every GPU sends tokens to the GPUs hosting their selected experts, and receives tokens destined for its own experts. Two All-to-All operations per MoE layer (dispatch + combine).

**Use when**: MoE architectures. Scales with number of experts.

## Combining All 5 Dimensions

Real-world example - 2048 GPU cluster:
```
TP=8   → within each node (NVLink, highest bandwidth)
PP=4   → across nodes (InfiniBand, lower bandwidth, fewer comms)
DP=16  → data replicas
SP=4   → shares TP group
EP=16  → shares DP group
Total: 8 × 4 × 16 = 512 base units × SP/EP overlaps
```

**Golden rule**: use fastest interconnect for most communication-heavy parallelism. TP (highest comm) goes on NVLink. PP (lowest comm) goes across nodes.

## Key Frameworks

- **Megatron-LM** (NVIDIA): pioneered TP+PP+DP (3D parallelism)
- **DeepSpeed** (Microsoft): adds ZeRO optimizer sharding + expert parallelism
- **FSDP** (PyTorch): fully sharded data parallel, simpler DP variant

## Pipeline Optimizations (Single and Multi-GPU)

Beyond parallelism strategy, these techniques optimize the training loop itself:

**Mixed-precision training**: use FP16/BF16 for forward/backward pass, FP32 master weights for weight updates. Halves memory footprint of activations; Tensor Cores provide 2-8× throughput on reduced precision. BF16 preferred over FP16 because it preserves FP32's full dynamic range. See [[Model Optimization]] for details.

**Gradient accumulation**: simulate larger batch sizes by accumulating gradients across N micro-batches before updating weights. Memory usage stays constant; effective batch size = batch_size × N. Critical for large models on limited memory.

**Gradient checkpointing**: trade compute for memory during backprop. Don't store all intermediate activations; recompute them during backward pass when needed. Reduces activation memory from O(L) to O(√L) for L layers.

**Data prefetching**: overlap data loading (CPU/disk) with GPU computation. Double-buffered loading: while GPU processes batch K, CPU prepares batch K+1.

**Hardware Utilization Metric**

MFU (Model FLOP Utilization) = actual FLOPs / theoretical peak FLOPs. Measures how efficiently the hardware is being used. GPT-3 training achieved ~46% MFU. Higher is better. Main losses: communication overhead, pipeline bubbles, data loading stalls.

## Connections

- [[Transformer Architecture]] - base model being distributed
- [[DeepSeek Architecture]] - uses all 5 dimensions
- [[Inference Optimization]] - different parallelism patterns for serving
- [[Model Optimization]] - mixed-precision and quantization details
- [[AI Hardware Acceleration]] - hardware specifics (Tensor Cores, NVLink, systolic arrays)
- [[Scaling Laws]] - guides how many GPUs / how long to train

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 4
- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 8

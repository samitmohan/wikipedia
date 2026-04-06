---
title: Model Parallelism for Inference
tags: [concept, cs, inference, distributed]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Model Parallelism for Inference

Frontier models require multiple GPUs. In FP8, 1B parameters ≈ 1 GB VRAM. DeepSeek-V3 at 671B needs ~671 GB just for weights - already exceeding a 4×B200 node. Add KV cache headroom (often 80%+ of remaining VRAM) and a full 8×B200 node (1.5 TB VRAM) is the practical minimum.

The key challenge: communication overhead between GPUs. NVLink within a node (1800 GB/s Blackwell) is much faster than InfiniBand between nodes (~400 Gb/s). Parallelism strategy must match the interconnect topology.

## Three Primary Methods

### Tensor Parallelism (TP)

Splits each layer's tensors across GPUs. Each matmul is divided - GPU 0 computes its shard, GPU 1 computes its shard, then results are all-reduced before the next layer.

- **Best for**: low-latency inference within a single node
- **Requires**: NVLink-speed all-reduce after each layer; unsuitable across slow inter-node links
- **Effect**: increasing TP improves per-user TPS (lower latency) by distributing memory reads and compute
- Supports both dense models (Llama 405B) and MoE models

For MoE models with TP: each expert is sliced across GPUs, all GPUs participate in every expert computation.

### Expert Parallelism (EP)

Shards entire MoE experts across GPUs. A model with 128 experts on EP8: each GPU holds 16 complete experts. The token router (small, replicated on every GPU) directs tokens to the appropriate GPU.

- **Best for**: high-throughput serving of large MoE models
- **Communication**: only required to route tokens between GPUs (not after every layer)
- **Scales well** to multi-node over InfiniBand due to lower communication overhead
- At production batch sizes, most experts are activated across the batch even if each request only touches a few

### Pipeline Parallelism (PP)

Splits model layers across GPUs sequentially. GPU 0 runs layers 1-N, GPU 1 runs layers N+1-M, etc.

- **Not recommended** for single-model inference due to pipeline bubbles causing poor GPU utilization and high latency
- **Used for** multi-node inference of dense models: combine TP within each node + PP between nodes (e.g., TP8PP2)

## Decision Guide

| Scenario | Recommended Strategy |
|----------|---------------------|
| Single node, dense model | TP (highest TP that improves latency) |
| Single node, MoE model | TP or TP+EP hybrid |
| Multi-node, dense model | TP within node + PP between nodes |
| Multi-node, MoE, throughput focus | EP (e.g., EP16) |
| Multi-node, MoE, latency focus | TP8PP2 |

**TP+EP hybrid**: attention uses TP (high communication, needs NVLink), while the sparse MoE layer uses EP (lower communication, scales over InfiniBand).

## Context Parallelism

Used for video generation models (not LLMs). Replicates model weights on every GPU (video models are small enough), then splits the attention computation across GPUs using ring attention. Each GPU holds a portion of the latent space and passes intermediate results around the ring.

Essential for video generation where attention over the full latent space is the dominant cost. See [[Multimodal Inference]].

## GPU Count Estimation

1. Model size in GB = parameters × bytes_per_parameter (FP8: 1 byte/param)
2. KV cache typically requires 80%+ of remaining VRAM
3. Total VRAM needed ≈ model_size / 0.2 (rough rule)
4. Round up to next available instance size (1, 2, 4, 8 GPUs; or multi-node)

## Multi-Node Inference

Threshold: when a model + KV cache exceeds one node, or when aggressive TP across a full node isn't enough throughput.

Key consideration: is the extra hardware better used for multi-node inference on one large replica, or for running more replicas horizontally? Often horizontal scaling wins for latency and cost unless the model truly requires multi-node.

NVIDIA Dynamo provides production support for multi-node inference with Expert Parallelism and disaggregation. See [[Disaggregated Serving]] and [[NVIDIA Dynamo]].

## Connections

- [[Inference Hardware]] - NVLink/InfiniBand topology determines feasible strategies
- [[Disaggregated Serving]] - disaggregation and parallelism compose together
- [[Distributed Training]] - same parallelism concepts, different tradeoff profile
- [[Inference Optimization]] - KV cache size and batch size interact with parallelism choices
- [[Source: Inference Engineering]]

## Sources

- [[Source: Inference Engineering]] - Section 5.4

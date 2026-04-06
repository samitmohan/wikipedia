---
title: NVIDIA Dynamo
tags: [entity, tool, cs, inference]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# NVIDIA Dynamo

Distributed system for large-scale model serving, announced at NVIDIA GTC in March 2025. Sits above inference engines (vLLM, SGLang, TensorRT-LLM) as an orchestration layer.

**License**: Apache 2.0
**Announced**: March 2025, NVIDIA GTC

## Purpose

Dynamo addresses the problems that arise when serving large models (100B+ parameters, 1B+ tokens/day) where individual inference engine optimizations are insufficient:

- **KV cache-aware routing**: route requests to replicas with matching prefixes; maintain a global KV cache across replicas via KVBM (KV Block Manager) with support for KV offloading across memory tiers (VRAM → CPU RAM → SSD → networked SSD)
- **Disaggregation**: production-grade prefill/decode separation with NIXL-based KV transfer, prefill queuing, and conditional disaggregation routing
- **Multi-node Expert Parallelism**: orchestrate large MoE model inference across multiple nodes

## Key Capabilities

**KVBM (KV Block Manager)**: manages KV cache blocks across memory hierarchy tiers. Keeps hot blocks in VRAM, demotes to CPU RAM or SSD. Provides APIs for applications to move blocks between tiers.

**Dynamic disaggregation**: adjustable xPyD (X prefill engines + Y decode engines) at runtime. SLA-based planner takes user-defined TTFT/TPS targets and reconfigures worker ratios as traffic composition changes.

**NIXL-based KV transfer**: efficient transfer of KV cache blocks between prefill and decode engines, including a kernel that transposes KV block layouts when engines have different TP configurations.

**Multi-node parallelism**: coordinates Expert Parallelism across nodes via InfiniBand for high-throughput MoE serving.

## When to Use Dynamo

Dynamo is built for scale. Use it when:
- Serving a foundation model to high traffic (1B+ tokens/day)
- Disaggregation or KV-aware routing would materially improve SLAs
- Multi-node Expert Parallelism is required for large MoE models

Avoid Dynamo for smaller deployments - the added complexity and overhead is not justified until the scale where these optimizations matter.

## Backend Support

Works with all three major inference engines: [[vLLM]], [[SGLang]], and [[TensorRT-LLM]]. TensorRT-LLM offers the deepest integration and best performance when combined with Dynamo.

## Connections

- [[vLLM]] - supported backend
- [[SGLang]] - supported backend
- [[TensorRT-LLM]] - primary backend; deepest integration
- [[Disaggregated Serving]] - Dynamo provides production implementation
- [[Inference Optimization]] - KV cache management and routing
- [[Model Parallelism for Inference]] - multi-node EP orchestration
- [[Inference Serving Infrastructure]] - fits within the broader production stack
- [[Source: Inference Engineering]]

## Sources

- [[Source: Inference Engineering]] - Section 4.4 and Section 5.5.3

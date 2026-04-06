---
title: Disaggregated Serving
tags: [concept, cs, inference, llm]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Disaggregated Serving

LLM inference has two fundamentally different phases with different bottlenecks:

- **Prefill**: compute-bound, determines TTFT, benefits from higher TP and more FLOPS
- **Decode**: memory-bandwidth-bound, determines TPS, benefits from lower TP and more VRAM bandwidth

When both phases run on the same GPUs under high traffic, they compete for resources. Disaggregated serving separates them onto independently optimized and independently scaling engines.

## How It Works

1. Request arrives at the **prefill engine**, which processes the input sequence and builds the KV cache, generating the first token
2. The prefill engine transfers the KV cache over the hardware interconnect to the **decode engine**
3. The **decode engine** generates all subsequent tokens

**Conditional disaggregation**: request first goes to the decode engine. If the input is already cached (prefix hit) or short enough to handle locally, the decode engine processes it without disaggregation. Only long, uncached inputs are forwarded to prefill engines. More efficient for real-world mixed traffic.

## Configuration: xPyD

Disaggregated deployments are described as xPyD - X prefill engines and Y decode engines. Example: 5P3D = 5 prefill workers + 3 decode workers serving one model.

The optimal ratio is workload-dependent and can change over time. NVIDIA Dynamo enables **dynamic disaggregation**: adjust the xPyD ratio at runtime as traffic composition changes.

## Benefits

- Each engine can be independently tuned: prefill engine uses lower TP (compute-bound, benefits from dense matrix ops), decode engine uses higher TP or larger KV cache allocation
- Independent autoscaling: scale prefill workers during long-context spikes, scale decode workers during high-throughput bursts
- KV cache quantization is especially valuable for disaggregation - quantizing to FP8/MXFP8 reduces transfer size and allows decode engines to store more cached sequences

## When to Use Disaggregation

Disaggregation requires multiple GPUs and significant engineering overhead. Worth the investment only when:

1. **Scale**: 100M - 1B+ tokens per day depending on model size
2. **Model size**: at least 100B parameters
3. **Prefill-heavy traffic**: long input sequences, not short chat turns

Canonical use case: serving a frontier LLM for a code editor where many developers simultaneously pass thousands of lines of code as context.

If conditions 1 or 2 aren't met: wasted hardware. If condition 3 isn't met: better to add replicas horizontally.

## Bottlenecks in Disaggregated Systems

- **Prefill queue depth**: if prefill workers are saturated, incoming requests queue and TTFT spikes. Configure decode engines to handle short sequences locally (conditional disaggregation) and monitor queue depth as a primary SLA metric
- **Decode KV cache exhaustion**: under high load, decode engines run out of KV cache space. Mitigate with KV cache quantization and offloading to CPU RAM (see [[Inference Optimization]])
- **KV transfer cost**: transferring KV cache between prefill and decode adds latency; NVIDIA Dynamo uses NIXL-based transfer with a kernel that transposes KV blocks between layouts when engines have different TP configurations

## NVIDIA Dynamo Support

[[NVIDIA Dynamo]] provides production-grade disaggregation:
- Prefill queue management
- Configurable ISL thresholds for conditional disaggregation routing
- NIXL-based efficient KV transfer between engines
- Runtime xPyD reconfiguration via SLA-based planner (user defines TTFT/TPS targets)

## Connections

- [[Inference Optimization]] - KV cache quantization amplifies disaggregation benefits
- [[Model Parallelism for Inference]] - parallelism within each disaggregated engine
- [[Inference Hardware]] - NVLink/InfiniBand bandwidth constrains KV transfer
- [[NVIDIA Dynamo]] - production orchestration layer
- [[Inference Serving Infrastructure]] - how disaggregation fits into the broader serving stack
- [[Source: Inference Engineering]]

## Sources

- [[Source: Inference Engineering]] - Section 5.5

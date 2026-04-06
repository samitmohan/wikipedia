---
title: TensorRT-LLM
tags: [entity, tool, cs, inference]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# TensorRT-LLM

NVIDIA's open-source LLM inference engine. Highest performance among the three major engines, but steepest learning curve.

**License**: Apache 2.0 (mix of open and proprietary components)
**Maintained by**: NVIDIA

## Versions

Two major versions with different architectures:

- **V0 (0.x.y)**: plugin for NVIDIA TensorRT; still widely deployed
- **V1 (1.x.y)**: standalone PyTorch-based package, no TensorRT dependency; released summer 2025

Always verify which version a deployment uses before working with it.

## Performance Advantage

TensorRT-LLM achieves best-in-class performance primarily because:
- Access to **NVIDIA-written kernels**, including some closed-source implementations
- Handwritten, manually fused kernels with hardware-specific optimization for Hopper and Blackwell
- Native support for NVIDIA-specific formats like NVFP4

This comes at cost: porting kernels to each new GPU architecture requires substantial engineering work.

## Key Features

- In-flight batching (continuous batching, token-level)
- Full support for quantization (FP8, MXFP8, NVFP4, INT4), speculation (EAGLE, n-gram), prefix caching, chunked prefill
- Flexible parallelism (TP, EP, PP) and disaggregation
- Configuration via `trtllm-serve` command + `config.yaml` file
- Official NVIDIA Docker containers as recommended installation method

## Tradeoffs

| | TensorRT-LLM |
|---|---|
| Performance | Best |
| Ease of use | Hard |
| Model support | Some (well-supported architectures) |
| Hardware | NVIDIA only |

Best performance on well-supported model architectures (Llama, Mistral, DeepSeek, etc.). Less flexible for rare or custom architectures.

## When to Use TensorRT-LLM

- Running a well-supported model architecture on Hopper or later (H100, H200, B200, B300)
- Willing to invest extra engineering effort for maximum performance
- Planning to use NVIDIA Dynamo and want the most deeply integrated backend
- Baseten's internal choice for most deployments

## Connections

- [[vLLM]] - open-source competitor with broader model support
- [[SGLang]] - open-source competitor with strong MoE/community focus
- [[NVIDIA Dynamo]] - TensorRT-LLM is the primary backend with deepest integration
- [[Inference Optimization]] - most optimization techniques available as configuration options
- [[Source: Inference Engineering]]

## Sources

- [[Source: Inference Engineering]] - Section 4.3.3

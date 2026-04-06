---
title: vLLM
tags: [entity, tool, cs, inference]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# vLLM

Open-source LLM inference engine with the largest market share. Originally created at UC Berkeley (2023), now hosted by The PyTorch Project within the Linux Foundation.

**License**: Apache 2.0
**Repository**: github.com/vllm-project/vllm

## Overview

vLLM's defining strength is **broad support**: most hardware options (NVIDIA, AMD, Intel GPUs; Google TPUs), most model architectures (day-zero support for nearly every open LLM), and multimodal support via vLLM Omni. Twice as many GitHub stars as SGLang and TensorRT-LLM combined at time of writing.

Developer experience centers on the `vllm serve` command with configuration passed as flags. pip-installable with official Docker images.

## Key Features

- Continuous batching (token-level request scheduling)
- PagedAttention for memory-efficient KV cache management
- Prefix caching / KV cache re-use
- Post-training quantization
- Speculative decoding (draft-target, EAGLE, n-gram)
- Tensor Parallelism and Expert Parallelism
- Disaggregation support
- **vLLM Omni**: extends to image, audio, and video inputs and outputs (omni-modal models)

## Tradeoffs vs Alternatives

| | vLLM | SGLang | TensorRT-LLM |
|---|---|---|---|
| Performance | Good | Good | Best |
| Ease of use | Easy | Easy | Hard |
| Model support | Most | Most | Some |
| Hardware | GPU, TPU | NVIDIA, AMD | NVIDIA only |

vLLM achieves impressive performance when properly configured but typically falls short of TensorRT-LLM's peak performance. Its broad platform support means less specialization per workload.

## When to Use vLLM

- Quickly stand up a model server for almost any open model
- Running omni-modal models with multiple input/output modalities
- Smaller GPU or older architecture (Ampere, early Hopper) where TensorRT-LLM offers fewer benefits
- Cross-hardware portability is a requirement

## Connections

- [[SGLang]] - primary open-source competitor
- [[TensorRT-LLM]] - NVIDIA's higher-performance alternative
- [[NVIDIA Dynamo]] - vLLM works as a backend for Dynamo
- [[Inference Optimization]] - implements continuous batching, PagedAttention, speculation
- [[Multimodal Inference]] - vLLM Omni for multimodal inference
- [[Source: Inference Engineering]]

## Sources

- [[Source: Inference Engineering]] - Section 4.3.1

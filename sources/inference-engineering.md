---
title: "Source: Inference Engineering"
tags: [source, cs, inference, llm]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Inference Engineering

**Type**: Book
**Author**: Philip Kiely
**Publisher**: Baseten Books
**Date**: January 2026
**ISBN**: 979-8-9943597-2-3

## Summary

A comprehensive practitioner's guide to the full inference stack: from CUDA kernels to multi-cloud Kubernetes, written from four years of running mission-critical inference at Baseten. The book's central thesis is that inference engineering is now a distinct and growing discipline, unlocked by the Cambrian explosion of open models (2M+ on Hugging Face) and the disappearance of the closed/open quality gap following DeepSeek V3 and R1 in late 2024.

The book organizes the inference problem into three layers: **runtime** (single-instance optimization), **infrastructure** (multi-cluster scaling), and **tooling** (developer experience). Throughout, a recurring principle is "the more constraints you can introduce, the better performance you can achieve" - specialization beats generality at every layer.

The techniques chapters cover quantization (number formats through FP4/MXFP4/NVFP4), speculative decoding variants (EAGLE being the recommended general-purpose approach), KV cache re-use and prefix caching, model parallelism (TP/EP/PP and when to use each), and disaggregated serving. The production chapters address containerization, autoscaling, multi-cloud capacity management, cost modeling, and observability.

Knowledge cutoff is January 2026. References Blackwell (B200/B300) as the current gold standard, Rubin as upcoming (2026), and Feynman (2028) as announced.

## Key Points

- Open model quality matched closed models at the frontier as of DeepSeek V3/R1 (Dec 2024); inference engineering is now mandatory for competitive AI products
- Three-layer model: runtime / infrastructure / tooling - each must work together
- LLM decode is memory-bandwidth bound; prefill is compute-bound; image/video generation is compute-bound throughout
- The ops:byte ratio of an H100 in FP16 is ~295; arithmetic intensity below this means memory-bound
- EAGLE is the recommended speculative decoding algorithm for general use; n-gram is best for code completion
- FP8/MXFP8 is the sweet spot for quantization - performance gains with minimal quality risk; FP4/NVFP4 is promising but requires more care
- Disaggregated serving (separate prefill/decode engines) is worthwhile at 100M+ tokens/day on 100B+ parameter models
- Tensor Parallelism within a node, Expert Parallelism for MoE throughput; Pipeline Parallelism only for multi-node dense models
- Cold starts have four components: GPU procurement, image loading, model loading, engine startup - each optimizable
- Canary deployments are preferred over blue-green for GPU cost reasons

## Key Concepts Covered

- [[Inference Hardware]] - GPU architecture generations, MIG, NVLink/NVSwitch, alternative accelerators
- [[Inference Optimization]] - extended coverage of speculative decoding variants, quantization formats, prefix caching, disaggregation
- [[Model Parallelism for Inference]] - TP, EP, PP, topology-aware decisions
- [[Disaggregated Serving]] - prefill/decode separation, xPyD configuration, NVIDIA Dynamo support
- [[Inference Serving Infrastructure]] - containerization, autoscaling, multi-cloud, cost modeling
- [[Multimodal Inference]] - VLMs, ASR, TTS, image generation, video generation

## Key Tools/Entities

- [[vLLM]] - most popular inference engine; broadest model support
- [[SGLang]] - strong for large MoE models; preferred at xAI; supports SGLang Diffusion
- [[TensorRT-LLM]] - best performance; NVIDIA closed-source kernels; steeper learning curve
- [[NVIDIA Dynamo]] - orchestration layer for disaggregation and large-scale deployments

## Connections

- [[Inference Optimization]] - this book provides much deeper coverage of quantization formats, speculative decoding variants, and KV caching strategies
- [[Transformer Architecture]] - attention mechanics, FlashAttention series
- [[DeepSeek Architecture]] - referenced throughout as a flagship large MoE model
- [[Distributed Training]] - parallelism strategies share concepts but inference has different tradeoffs
- [[Modern LLM Architectures]] - MoE, attention variants, image/video diffusion models

## Quotes

> "Inference is the most valuable category in the AI industry."

> "The more constraints you can introduce, the better outcomes you can achieve."

> "Like LLMs, books have knowledge cutoffs. This book was finished in January 2026."

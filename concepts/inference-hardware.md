---
title: Inference Hardware
tags: [concept, cs, inference, gpu, hardware]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Inference Hardware

GPUs are throughput machines: designed for massively parallel, uniform operations on large datasets. Inference is a series of matrix multiplications - a natural fit.

## GPU Internals

### Compute

- **Streaming Multiprocessors (SMs)**: the primary compute unit; each contains multiple cores
- **CUDA Cores**: scalar operations
- **Tensor Cores**: matrix/vector operations; the relevant unit for inference FLOPS
- **Special Function Units (SFUs)**: accelerate sin/cos/log (used for softmax)

Compute is measured in **FLOPS** (floating point ops/sec). Key distinction: **dense** vs **sparse** (2:4 sparsity). Inference is dense by default - always compare FLOPS at the same precision and without sparsity.

FLOPS roughly double with each halving of precision: 1 petaFLOP at FP16 → 2 petaFLOP at FP8.

### Memory

- **VRAM**: on-device memory in the form of HBM (HBM3, HBM3e, HBM4)
- **L0/L1/L2 cache**: SRAM hierarchy; L1 is per-SM, L2 is shared
- H100 example: 256 KB L1 per SM, 50 MB total L2, 80 GB VRAM

Rule of thumb: model weights + at least 50% headroom for KV cache. In FP8, 1B parameters ≈ 1 GB VRAM.

**Memory bandwidth** is the bottleneck for LLM decode at low-to-medium batch sizes.
**Compute (FLOPS)** is the bottleneck for LLM prefill and all image/video generation.

### Ops:Byte Ratio

H100 FP16: 989 teraFLOPS / 3.35 TB/s ≈ **295 ops/byte**. For perfectly balanced inference, you need 295 FLOP per byte read. LLM decode has arithmetic intensity ~62 for typical sequences - firmly memory-bound.

## NVIDIA GPU Architecture Generations

| GPU | Architecture | FP8 compute | VRAM | Bandwidth |
|-----|-------------|-------------|------|-----------|
| H100 | Hopper | 1,979 TFLOPS | 80 GB | 3.35 TB/s |
| H200 | Hopper | 1,979 TFLOPS | 141 GB | 4.8 TB/s |
| L4 | Ada Lovelace | 242 TFLOPS | 24 GB | 300 GB/s |
| L40 | Ada Lovelace | 362 TFLOPS | 48 GB | 864 GB/s |
| B200 | Blackwell | ~5 petaFLOPS | 192 GB | ~8 TB/s |
| B300 | Blackwell | ~5 petaFLOPS | 288 GB | ~8 TB/s |

**Hopper (H100/H200)**: Introduced FP8, FlashAttention 3, asynchronous execution features. Most widely deployed at time of writing; established ecosystem. H200 swaps same compute for more VRAM + higher bandwidth - better for memory-bound decode.

**Ada Lovelace (L4/L40)**: Graphics-oriented counterpart to Hopper. No NVLink - cannot form efficient multi-GPU inference clusters. L4 useful for small models (embeddings, CV); L40 generally outclassed by MIG-sliced H100s.

**Blackwell (B200/B300)**: FP4 support, new microscaling formats (MXFP8, MXFP4, NVFP4), FlashAttention 4. New gold standard for demanding workloads. Uses HBM3e; software support matured in late 2025.

**Rubin (2026)**: Uses HBM4 (higher bandwidth, helping memory-bound decode). Introduces CPX chip for compute-bound prefill. Available in NVL 144 rack-scale system.

**Grace/Vera CPUs**: NVIDIA ARM-based CPUs. Grace-Hopper (GH200) and Grace-Blackwell (GB200) use NVLink Chip-to-Chip for 900 GB/s CPU↔GPU bandwidth vs ~50 GB/s on PCIe - critical for KV cache offloading to CPU RAM.

## Multi-GPU Instances

### Within a Node (8 GPUs)

- **NVLink**: point-to-point GPU interconnect; 900 GB/s (Hopper), 1800 GB/s (Blackwell)
- **NVSwitch**: all-to-all fabric on top of NVLink; enables any GPU to communicate with any other
- Standard unit: one **node** = 8 GPUs

Beyond 8 GPUs within NVLink: **NVL72 GB200** - 72 Blackwell GPUs + 36 Grace CPUs on a full rack, all NVLink-connected.

### Between Nodes

- **InfiniBand**: up to 400 Gb/s per NIC; much slower than NVLink; affects parallelism strategy choices
- Ethernet: max ~100 Gb/s per NIC (slower than InfiniBand)

### Multi-Instance GPU (MIG)

Hardware-level GPU partitioning on A100, H100, H200, B200. An H100 can split into up to 7 compute slices (7 × ~1/7 SM count). Each MIG instance gets a slice of VRAM, CPU, RAM, and networking. Useful for small models (2-4B params) that can't saturate a full GPU.

## Other Datacenter Accelerators

| Company | Product | Edge |
|---------|---------|------|
| AMD | MI350 GPU | Competitive specs on ROCm stack |
| AWS | Inferentia/Trainium | Deep AWS platform integration |
| Cerebras | WSE-3 | Wafer-scale, ultra-high memory bandwidth |
| Etched | Sohu | ASIC for transformer architecture |
| Google | TPU | AI-specific ASIC; tight integration with JAX/Cloud |
| Groq | LPU | SRAM-based for very high bandwidth |
| Qualcomm | Cloud AI 100 Ultra | Power-efficient; mobile GPU heritage |
| SambaNova | RDU | Large memory for trillion-parameter models |

Common challenge for all: rebuilding the software stack without CUDA.

## Local / Edge Inference

**Advantages**: zero network latency, independence from cloud, privacy, zero GPU cost for developer.
**Disadvantages**: limited hardware, thermal constraints, fragmented support matrix, battery drain.

Desktop leaders:
- **Apple M-series**: unified CPU/GPU memory; M3 Ultra can hold 512 GB for large quantized models (819 GB/s bandwidth)
- **NVIDIA RTX 5090**: 32 GB VRAM, 1,792 GB/s (blazing bandwidth but small capacity)

Key tools for desktop: Ollama, llama.cpp, ComfyUI (image generation).

Mobile: limited to 1-2B parameter models. Platform SDKs: Android (AI Edge SDK, ML Kit), iOS (Foundation Models, Core ML). Best for latency-sensitive small-model tasks: transcription, TTS, translation.

## Connections

- [[Inference Optimization]] - memory bandwidth vs compute determines which optimizations matter
- [[Model Parallelism for Inference]] - NVLink/InfiniBand topology drives parallelism strategy
- [[Disaggregated Serving]] - prefill/decode have different hardware bottlenecks
- [[AI Hardware Acceleration]] - broader hardware taxonomy: TPUs, FPGAs, ASICs, dataflow, roofline model
- [[ML Deployment Spectrum]] - hardware selection by deployment tier (GPU → NPU → MCU)
- [[Source: Inference Engineering]]

## Sources

- [[Source: Inference Engineering]] - Chapter 3

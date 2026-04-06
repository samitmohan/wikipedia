---
title: Aleksa Gordic
tags: [entity, person, cs, cuda, gpu]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Aleksa Gordic

ML engineer and educator. Known for rigorous, bottom-up technical explainers on GPU programming, deep learning systems, and AI research. Publishes long-form blog posts that go from first principles to state-of-the-art, making otherwise opaque topics (CUDA kernel optimization, attention mechanisms) tractable for engineers who want real depth rather than surface-level intuition.

## Notable Work

- **Inside NVIDIA GPUs: Anatomy of High Performance Matmul Kernels** - a seven-part technical article covering GPU memory hierarchy, the CUDA programming model, PTX/SASS, naive matmul, warp-tiling, and Hopper SOTA (TMA, WGMMA, producer-consumer, persistent kernels, Hilbert scheduling). Achieves 764 TFLOP/s on H100 bf16, beating cuBLAS. See [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]].

## Areas of Focus

- GPU kernel optimization (GEMM, attention)
- CUDA programming model and hardware architecture
- Hopper-specific features: TMA, WGMMA, tensor cores, warp-group parallelism
- Deep learning systems generally

## Sources Mentioning This Person

- [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]]

## Connections

- [[CUDA Kernels for Deep Learning]] - his matmul series directly informs this page
- [[GPU Memory Hierarchy]] - hardware grounding from his article
- [[GEMM and Matmul Optimization]] - the central topic of his matmul series
- [[NVIDIA and CUDA Ecosystem]] - toolchain context

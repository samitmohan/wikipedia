---
title: "Source: CUDA for Deep Learning"
tags: [source, cs, reading]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# CUDA for Deep Learning

**Type**: book (MEAP - Manning Early Access Program)
**Author**: Elliot Arledge
**Date**: 2026 (in progress)
**Publisher**: Manning Publications

## Summary

A hands-on book connecting PyTorch-level abstractions to the GPU hardware executing them. The book's thesis is that deep learning performance is ultimately determined by how well you use GPU hardware, and that custom CUDA kernels are the path to maximum control.

The book builds from the ground up: starting with a vector addition kernel to explain the CUDA threading model, then implementing core DL operations (GEMM, softmax, convolution, pooling) from scratch. The central extended project is building and training an MLP on MNIST at six levels of abstraction - PyTorch, NumPy, C, naive CUDA, and cuBLAS - verifying correctness at each step. The final chapters (not yet in this MEAP edition) cover transformer implementation, kernel optimization, tensor cores, Flash Attention, quantization, and distributed training with NCCL.

The optimization philosophy is compounding layers: naive kernels establish correctness, then memory access patterns, tensor cores, kernel fusion, and quantization each multiply on top of previous gains. The target audience is engineers comfortable with C/C++ and Python who want to move beyond treating GPUs as black boxes.

## Key Points

- The CUDA host/device model: CPU orchestrates, GPU executes. Data must be explicitly transferred between separate memory spaces via `cudaMemcpy`.
- Thread hierarchy: threads grouped into blocks, blocks organized into grids. `blockIdx`, `threadIdx`, `blockDim` used to compute unique global indices.
- The universal kernel pattern: compute thread index, boundary check, linearize nD coordinates to 1D memory, perform work.
- GPU memory hierarchy from fastest to slowest: registers, shared memory (~100KB/SM, programmer-managed), L1 cache (hardware-managed), L2 cache (device-wide), global memory (VRAM, 8-80GB).
- Warps are groups of 32 threads that execute in lockstep (SIMT). Warp divergence (different code paths within a warp) kills performance.
- The "same operation, different data" pattern is the primary signal for GPU parallelization opportunities.
- cuBLAS is 10x faster than naive CUDA GEMM and 100x+ faster than single-threaded C. CUTLASS is often faster than cuBLAS on Hopper/Blackwell.
- cuBLAS uses column-major layout by default; C/CUDA use row-major. Adjust dimensions and transpose flags when calling cublasSgemm.
- CUDA Events, not wall-clock timers, give accurate GPU kernel timing (kernel launches are async from host perspective).

## Key Benchmarks (MNIST MLP, 10 epochs)

| Implementation | Training Time |
|---|---|
| C (single-threaded) | 185.2s |
| PyTorch | 12.9s |
| NumPy | 11.8s |
| Naive CUDA | 2.9s |
| cuBLAS CUDA | 1.4s |

## Connections

- [[CUDA Programming Model]] - the core threading and execution model explained throughout
- [[GPU Memory Hierarchy]] - Chapter 1 introduces the memory tiers; optimizing memory access is a central theme
- [[CUDA Kernels for Deep Learning]] - Chapters 3-4 implement GEMM, softmax, convolution, pooling, and full MLP training
- [[Neural Networks]] - the deep learning operations being implemented
- [[Transformer Architecture]] - Chapter 5+ builds a GPT-style transformer in CUDA
- [[Inference Optimization]] - quantization, KV caching, and Flash Attention covered in later chapters
- [[Distributed Training]] - Chapter 10 covers multi-GPU with NCCL
- [[NVIDIA and CUDA Ecosystem]] - cuBLAS, cuDNN, CUTLASS, nvcc all discussed

## Quotes

> "CUDA is the programming layer where that optimization happens: the bridge between high-level frameworks like PyTorch and the physical silicon that executes your computations."

> "The art of optimization often comes down to keeping your data in the fastest possible memory tier for as long as possible."

> "Rather than presenting CUDA in isolation, CUDA for Deep Learning develops GPU programming skills alongside real machine learning workloads."

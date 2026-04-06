---
title: NVIDIA and CUDA Ecosystem
tags: [entity, tool, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# NVIDIA and CUDA Ecosystem

NVIDIA introduced CUDA in 2007, opening GPU hardware to general-purpose computation beyond graphics. The ecosystem has since grown into a layered stack of tools and libraries that underpin all modern deep learning.

## Core Toolchain

### nvcc
The NVIDIA CUDA Compiler. Compiles `.cu` files (CUDA C/C++) into GPU binaries. Handles the separation of host code (compiled with the system C++ compiler) and device code (compiled for the GPU).

```bash
nvcc mykernel.cu -o myprogram
```

### nvidia-smi
Command-line utility for monitoring and managing NVIDIA GPUs. Reports GPU utilization, memory usage, temperature, and running processes.

## Library Stack

### cuBLAS
CUDA Basic Linear Algebra Subroutines. Provides highly optimized implementations of dense linear algebra: `cublasSgemm` (single-precision GEMM), `cublasSaxpy` (SAXPY: y = α×x + y), and related functions.

Used by PyTorch, TensorFlow, and JAX as the backend for matrix multiplications.

Key API note: cuBLAS assumes **column-major** matrix layout (inherited from FORTRAN/BLAS). C and CUDA use row-major. The standard workaround is to reverse operand order and swap M/N dimensions in `cublasSgemm` calls, exploiting `(A @ B)^T = B^T @ A^T`.

### cuDNN
CUDA Deep Neural Network library. Higher-level than cuBLAS - provides optimized primitives for convolutions, pooling, activation functions, normalization, and RNN operations. PyTorch and TensorFlow use cuDNN for these operations.

### CUTLASS
CUDA Templates for Linear Algebra Subroutines. Unlike cuBLAS (compiled, opaque), CUTLASS is a **source-level template library** - the implementation is visible and customizable. Important for:
- Novel operations not in cuBLAS
- New GPU architectures where cuBLAS hasn't been fully optimized yet
- Custom tiling strategies and precision requirements

As of Hopper and Blackwell architectures, CUTLASS often outperforms cuBLAS on GEMM operations. Increasingly the standard for production-grade custom kernels.

### NCCL
NVIDIA Collective Communications Library. Implements collective operations (AllReduce, Broadcast, AllGather, ReduceScatter) optimized for multi-GPU and multi-node communication. The backbone of distributed training frameworks.

### Thrust
Parallel algorithms library for CUDA, analogous to C++ STL. Provides sort, scan, reduce, and similar operations with CUDA backends.

## GPU Hardware Generations (Data Center)

| Generation | Architecture | Key Feature |
|---|---|---|
| Pascal | V100 | First HBM2, NVLink |
| Volta | V100 | Tensor Cores (first gen) |
| Ampere | A100 | Tensor Cores gen 3, NVLink 3 |
| Hopper | H100 | Tensor Cores gen 4, TMA, WGMMA |
| Blackwell | B200 | Tensor Cores gen 5, FP4 |

## GPU Hardware: Consumer

- **RTX 20 series**: first consumer tensor cores
- **RTX 30 series**: Ampere architecture
- **RTX 40 series**: Ada Lovelace, 16,000+ CUDA cores, up to 1 TB/s memory bandwidth

## Triton

An open-source Python-based GPU programming language from OpenAI, providing a higher-level alternative to raw CUDA while still enabling custom kernel development. Sits above CUDA in the abstraction stack but below PyTorch. Knowledge of CUDA gives deeper insight into Triton's compilation targets.

## The Abstraction Stack

```
Application Code (Python)
    ↓
PyTorch / JAX / TensorFlow
    ↓
cuDNN (convolutions, etc.) / cuBLAS (GEMM)
    ↓
CUTLASS (customizable GEMM templates)
    ↓
CUDA C++ (custom kernels, raw control)
    ↓
GPU Hardware (SMs, tensor cores, memory)
```

## Sources That Mention This Entity

- [[Source: CUDA for Deep Learning]] - covers cuBLAS, cuDNN, CUTLASS, nvcc in depth

## Connections

- [[CUDA Programming Model]] - the programming model NVIDIA introduced
- [[GPU Memory Hierarchy]] - the hardware memory organization
- [[CUDA Kernels for Deep Learning]] - using these libraries for DL operations

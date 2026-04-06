---
title: "Source: Programming Massively Parallel Processors: A Hands-on Approach"
tags: [source, cs, cuda, gpu, reading]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Programming Massively Parallel Processors: A Hands-on Approach

**Type**: book
**Author**: David Kirk and Wen-mei W. Hwu
**Date**: 2010 (first edition)
**Publisher**: Morgan Kaufmann / Elsevier

## Summary

The canonical CUDA textbook by David Kirk (NVIDIA Chief Scientist) and Wen-mei Hwu (UIUC, later NVIDIA). It introduces the CUDA programming model from first principles, building from the host/device separation and thread hierarchy through memory optimization to full application case studies. The book's pedagogical arc is: understand why the GPU is built the way it is, then apply that understanding to squeeze out performance through tiling, coalescing, and thread granularity tuning.

A central thesis is that GPU performance is almost always memory-bandwidth-limited, not compute-limited. The CGMA ratio (Compute-to-Global-Memory-Access) is introduced as the diagnostic tool: naive kernels with CGMA near 1.0 are doomed to be bandwidth-bound; only by raising CGMA through shared memory tiling can the hardware's compute potential be realized. The book demonstrates this concretely with matrix multiplication, where a sequence of optimizations drives the code from 18 GFLOPS to over 100 GFLOPS on period hardware.

The book also covers floating-point representation (IEEE 754), parallel reduction algorithms, two application case studies (MRI reconstruction and molecular dynamics), and a brief introduction to OpenCL as CUDA's cross-platform counterpart. The final chapter discusses then-upcoming Fermi architecture features - larger address spaces, configurable caching, concurrent kernel execution - that have since become standard.

The book is written for an audience that knows C but has no GPU programming experience. It is deliberately introductory and avoids advanced Hopper/warp-group territory (predating it by a decade), but the foundational reasoning it builds - why memory hierarchy matters, why transparent scalability requires block independence, why warp scheduling enables latency hiding - remains the correct mental model for all later CUDA optimization.

## Key Points

- **CGMA ratio**: floating-point ops per global memory access is the primary performance diagnostic; CGMA of 1.0 = bandwidth bound
- **Tiling**: partition data into shared-memory-sized tiles; reduction in global traffic is proportional to tile dimension N (16x16 tiles = 16x reduction)
- **Transparent scalability**: blocks must be independent (no inter-block sync during a kernel) so the runtime can schedule them in any order on any number of SMs - same binary runs on G80 (16 SMs) and GT200 (30 SMs)
- **Warp scheduling = latency hiding**: each SM tracks many more warps than it can execute simultaneously; when one warp stalls on a memory access, another ready warp runs; this "zero-overhead thread scheduling" is why GPUs don't need large caches
- **Thread granularity**: assigning multiple output elements per thread reduces redundant global memory loads; but more registers/shared memory per block reduces occupancy - must be tuned
- **Constant memory**: 65,536 bytes, cached; efficient when all threads in a warp read the same address (broadcast)
- **Local memory**: per-thread storage that spills from registers; lives in global memory, so slow
- **OpenCL mapping**: `get_global_id(0)` = `blockIdx.x * blockDim.x + threadIdx.x`; OpenCL local memory = CUDA shared memory; OpenCL private memory = CUDA local memory
- **Parallel reduction**: classic pattern for computing a sum/max over N elements using shared memory and a tree of operations; warp unrolling in the last 5 steps eliminates unnecessary `__syncthreads()` calls
- **Loop unrolling**: replacing a k-iteration loop with explicit multiply-adds eliminates branch and counter instructions, improving the instruction mix and enabling compiler to use load offset modes

## Connections

- [[CUDA Programming Model]] - the thread/block/grid model, transparent scalability, warp scheduling
- [[GPU Memory Hierarchy]] - CGMA ratio, constant memory, local memory, shared memory tiling
- [[CUDA Kernels for Deep Learning]] - GEMM tiling, parallel reduction, loop unrolling
- [[Parallel Patterns in CUDA]] - reduction, scan (implied), stencil patterns
- [[Floating Point in GPU Computing]] - IEEE 754 representation, rounding, NaN handling
- [[NVIDIA and CUDA Ecosystem]] - historical context; cuBLAS, cuDNN build on these foundations
- [[David Kirk]] - co-author, NVIDIA Chief Scientist at time of writing
- [[Wen-mei Hwu]] - co-author, UIUC professor, later NVIDIA Distinguished Scientist

## Quotes

> "The ratio of floating-point calculation to global memory access operation is 1 to 1, or 1.0. We will refer to this ratio as the compute to global memory access (CGMA) ratio."

> "The ability to execute the same application code on hardware with different numbers of execution resources is referred to as transparent scalability, which reduces the burden on application developers and improves the usability of applications."

> "This mechanism of filling the latency of expensive operations with work from other threads is often referred to as latency hiding... With warp scheduling, the long waiting time of warp instructions is hidden by executing instructions from other warps."

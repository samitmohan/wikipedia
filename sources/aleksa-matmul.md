---
title: "Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels"
tags: [source, cs, cuda, gpu]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Inside NVIDIA GPUs: Anatomy of High Performance Matmul Kernels

**Type**: article (blog post)
**Author**: Aleksa Gordic
**Date**: September 29, 2025
**Link**: https://www.aleksagordic.com/blog/matmul

## Summary

A deep dive into how NVIDIA GPU matmul kernels work, structured as four parts: Hopper hardware architecture, PTX/SASS assembly, designing a near-SOTA synchronous warp-tiling kernel (fp32, no tensor cores), and building a SOTA asynchronous Hopper kernel using TMA, tensor cores, and deep pipelines.

The post is self-contained and builds from first principles. It emphasizes that a correct mental model of the hardware is a prerequisite for writing performant kernels - a 13x slowdown from a single `%` vs `/` swap demonstrates this concretely. The performance arc from baseline to near-cuBLAS-beating is made visible through a table of incremental optimizations: from 32 TFLOP/s (warp-tiling) to 764 TFLOP/s (full Hopper pipeline with clusters, Hilbert curves, and async stores).

The hardware section provides the deepest public explanation of the H100 memory hierarchy - including DRAM cell physics, SMEM bank organization, the L1 tag/data pipeline, and the Tensor Memory Accelerator (TMA). The assembly section covers PTX (virtual ISA for forward compatibility) vs. SASS (native ISA), demonstrating that compiler output and PTX/SASS awareness are essential for squeezing the last few percent of performance at scale ("O(NR)" - nuclear reactors worth of energy).

## Key Points

- H100 SXM5 has 132 SMs (from full GH100 die with 144 SMs, some fused off), organized into 8 GPCs of 18 SMs each. L2 is partitioned into two halves, each connected to 4 GPCs.
- Memory hierarchy from fastest to slowest: registers (RMEM) -> L1+SMEM (shared physical pool) -> distributed SMEM (DSMEM, GPC-level) -> L2 -> HBM (GMEM). Bandwidth drops and latency/capacity increase at each level.
- SMEM has 32 banks, each 4 bytes wide; serves 128B/cycle if no bank conflicts. Bank conflicts serialize accesses (N-way conflict = N cycles). Multicast/broadcast is free.
- DRAM physics: wordline activation brings an entire row into the row buffer. Accessing a different row flushes and reloads, which is expensive. GMEM coalescing (threads accessing contiguous addresses) is critical to avoid row-switching overhead.
- Speed of light (SoL) is not constant: power throttling lowers clock frequency and thus reduces effective peak TFLOP/s. Important for roofline model reasoning.
- PTX is NVIDIA's virtual ISA (forward-compatible), compiled to SASS (native ISA) by `ptxas`. SASS is poorly documented but can be inspected via Nsight Compute. Compiler quirks (loop unrolling 16x in SASS vs. 4x in PTX, redundant instructions) are visible and important.
- Naive GEMM: 1024 threads/block, 32 registers/thread -> 32,768 registers/block, capped at 2 blocks/SM, requires ~72 waves for a 4096x4096 matmul on H100 PCIe (114 SMs). Coalesced vs. non-coalesced: 3171 vs. 243 GFLOP/s (13x).
- Tile quantization: tiles that don't evenly divide matrix dimensions waste threads. Wave quantization: 115 blocks on 114 SMs requires 2 waves - nearly double the time.
- Roofline model ridge point for H100 PCIe: ~410 FLOPs/byte. Only above this can a kernel become compute-bound.
- Warp-tiling (block-tiling): break matmul into SMEM-resident tiles (Bm=Bn=128, Bk=16). Load A transposed into As (for vectorized LDS.128 reads) and B normally into Bs. Each thread computes a tile of outputs using partial outer products. Near-SOTA without tensor cores or async memory.
- Hopper features that enable SOTA: TMA (asynchronous GMEM->SMEM bulk copy, handles swizzling automatically), `wgmma.mma_async` tensor core instruction (warp-group cooperative, 4 warps = 128 threads, `m64nNk16` shape, bf16 in / fp32 accumulator), async transaction barriers in SMEM.
- Swizzling via XOR: TMA applies a swizzle pattern during copy so that any row or column of the logical matrix maps to distinct SMEM banks. Swizzle<3,4,3> (128B mode) uses bits 9-7 as control bits to XOR-flip bits 6-4 of the address.
- Pipeline for SOTA: producer warp-group (WG0) drives TMA into a circular buffer of SMEM slots; consumer warp-group(s) drain buffer into tensor cores. Full/empty SMEM barriers synchronize the two. Growing tile from 128x128 to 128x256 requires 2 consumer warp-groups to avoid register spills.
- Persistent kernels: launch one block per SM, loop internally over all tiles. Enables overlapping output stores with incoming loads.
- Hilbert-curve scheduling: space-filling traversal of output tiles maximizes L2/GMEM reuse vs. naive row-major or block-wise schedules.
- Thread block clusters (Hopper): groups of SMs share DSMEM, enabling TMA multicast (one GMEM load serves multiple SMs). Treats cluster as a "super-SM" operating on a "super-tile".
- Micro-optimizations: rebalance register allocation between producer/consumer warp-groups with `setmaxnreg`; skip first-MMA accumulator zero-init by using `D=A@B` mode; async stores via TMA (SMEM -> GMEM, overlapping with compute); `__stwt` to bypass cache on write-back.

## Performance Table (from Pranjal's blog, H100)

| Optimization | Before (TFLOP/s) | After (TFLOP/s) |
|---|---|---|
| Warp-tiling -> Tensor Cores + TMA | 32 | 317 |
| Increase output tile size | 317 | 423 |
| Pipeline: overlap TMA loads with TC compute | 423 | 498 |
| Tile growth 128x128 -> 128x256 (2 consumer WGs) | 498 | 610 |
| Persistent kernels (hide store latency) | 610 | 660 |
| Faster PTX barriers | 660 | 704 |
| Clusters + TMA multicast | 704 | 734 |
| Micro-optimizations | 734 | 747 |
| TMA async stores (regs -> SMEM -> GMEM) | 747 | 758 |
| Hilbert-curve scheduling | 758 | 764 |

## Connections

- [[GEMM and Matmul Optimization]] - the dedicated concept page derived from this source
- [[GPU Memory Hierarchy]] - GMEM, SMEM, L1 models expanded significantly
- [[CUDA Programming Model]] - Hopper extensions: clusters, warp-groups, TMA
- [[CUDA Kernels for Deep Learning]] - warp-tiling, tensor core integration, cuBLAS context
- [[NVIDIA and CUDA Ecosystem]] - PTX/SASS toolchain, Nsight Compute, CUTLASS, cuBLAS
- [[Inference Hardware]] - H100 architecture details, SoL, power throttling

## Quotes

> "When writing large scale training/inference kernels, we care about O(NR), not O(N). (NR = nuclear reactors.) Squeezing out ~1% efficiency across millions of GPUs is the equivalent of saving a few SMRs worth of energy."

> "Computers can be understood."

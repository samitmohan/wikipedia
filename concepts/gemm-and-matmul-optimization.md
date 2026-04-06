---
title: GEMM and Matmul Optimization
tags: [concept, cs, cuda, gpu]
created: 2026-04-06
updated: 2026-04-06
sources: 2
---

# GEMM and Matmul Optimization

GEMM (General Matrix Multiply: `C = alpha * A @ B + beta * C`) is the computational core of every dense layer, attention projection, and embedding lookup in deep learning. Transformers spend the majority of their FLOPs inside matmuls. Understanding how to write high-performance matmul kernels provides the toolkit for nearly any GPU kernel.

## Why Matmul is Hard to Optimize

The naive implementation is severely memory-bound. Each output element `C[m,n]` requires reading K values from A's row and K values from B's column - but those reads are shared with adjacent output elements. Without tiling, the same data is loaded from global memory O(N) times redundantly.

The roofline model captures this: at low arithmetic intensity (FLOPs/byte), performance is bounded by memory bandwidth, not compute. For H100 PCIe, the ridge point is ~410 FLOPs/byte. A naive kernel sits far below this, never touching the compute ceiling.

**Access pattern is critical.** Swapping a `%` for a `/` in thread index computation - making GMEM access non-coalesced - drops throughput from 3171 to 243 GFLOP/s (13x) on H100. See [[GPU Memory Hierarchy]] for DRAM physics.

## Core Algorithmic Insight

Matmul can be decomposed as a sum of partial outer products:

```
C = sum_k A[:, k:k+Bk] @ B[k:k+Bk, :]
```

This enables tiling: load a Bm x Bk chunk of A and Bk x Bn chunk of B into SMEM, compute their contribution to C, then advance. Each SMEM tile is reused across many output elements, driving up arithmetic intensity.

Arithmetic intensity improves with:
- Each thread computing multiple output elements (not just one)
- Tiles that approach square shape (maximizes reuse ratio)

## Optimization Progression

### Naive GEMM (baseline)
One thread per output element, all data from GMEM. ~243-3171 GFLOP/s depending on coalescing. See [[CUDA Kernels for Deep Learning]] for the code.

Practical constraints on H100 PCIe (naive kernel):
- 32 registers/thread x 1024 threads/block = 32,768 registers/block
- 65,536 registers/SM -> max 2 blocks/SM -> max 228 concurrent blocks
- 16,384 total blocks / 228 = ~72 waves for a 4096x4096 matmul

### Warp-Tiling (block-tiling, near-SOTA without tensor cores)

The method used for pre-Volta GPUs; still competitive on Ampere. All work done with CUDA cores and fp32.

Parameters (Simon Boehm's kernel 10): `Bm = Bn = 128, Bk = 16`

Algorithm per thread block:
1. Load `Bm x Bk` chunk of A into `As` (transposed, for vectorized LDS.128 reads later) and `Bk x Bn` chunk of B into `Bs`
2. `__syncthreads()` - ensure SMEM is populated
3. Compute partial outer products: each warp computes a `WM x WN` warp tile; each thread accumulates a `TM x TN` thread tile into registers
4. Advance A by Bk columns, B by Bk rows; repeat
5. After K-loop, flush register accumulators to C

Transposing A into As is deliberate: vectorized loads (`LDS.128`) from As during compute need contiguous column accesses. The penalty (non-vectorized scatter stores into As) is paid once; vectorized loads are paid Bk times.

### Tensor Cores + TMA (Hopper SOTA baseline)

Tensor Cores execute `m64nNk16` matrix multiplications in hardware (`wgmma.mma_async` on Hopper). For bf16 inputs with fp32 accumulator, N can be 8 to 256. The instruction is warp-group cooperative: all 4 warps (128 threads) participate.

TMA (Tensor Memory Accelerator) replaces the manual warp-level GMEM->SMEM loading with hardware-accelerated bulk copies, triggered by a single thread. It also applies swizzling automatically (see below).

Baseline with these two features: 32 TFLOP/s (warp-tiling) -> 317 TFLOP/s.

### Swizzling

SMEM has 32 banks, each 4 bytes wide. Loading a column of a matrix stored row-major in SMEM causes all elements to land in the same bank - an N-way bank conflict, reducing throughput N-fold.

TMA applies an XOR-based swizzle during copy: for 128B mode (`Swizzle<3,4,3>`), address bits 9-7 (control) are XOR-ed into bits 6-4. The result: any row or column of the logical matrix maps to distinct SMEM banks, eliminating bank conflicts. The pattern is undone automatically when TMA moves data back to GMEM.

### Async Producer-Consumer Pipeline

The key insight: TMA and tensor cores can overlap if coordinated properly.

Structure:
- A circular buffer of SMEM slots (queue depth = 5 or similar)
- One producer warp-group (WG0): single thread drives TMA, loads into buffer slots
- One or two consumer warp-groups: drain slots into tensor cores
- Full/empty SMEM barriers per slot synchronize the two

This hides TMA latency behind compute. Performance: 317 -> 498 TFLOP/s with just this change.

### Tile Size and Register Budget

Growing the output tile from 128x128 to 128x256 improves arithmetic intensity but requires two consumer warp-groups - otherwise each thread would need 256 fp32 registers for the accumulator alone, triggering register spills to device memory (catastrophic for performance).

Two consumer WGs partition the accumulator: each owns a 64x256 half-tile. Performance: 498 -> 610 TFLOP/s.

### Persistent Kernels

Standard kernels launch one block per output tile. Persistent kernels launch one block per SM, and each block loops over many tiles internally. This enables overlapping the output store (writing C) with loading the next tiles into SMEM, hiding store latency.

Performance: 610 -> 660 TFLOP/s.

### Scheduling: Hilbert Curves

Which tiles each SM processes, and in what order, affects L2 cache reuse. Three options in ascending quality:
1. Naive row-major: poor L2 reuse
2. Block-wise (groups of tiles): better locality
3. Hilbert-curve traversal: space-filling curve, maximizes locality. Super-SMs (clusters) follow the same traversal at coarser granularity.

Performance of Hilbert vs. block-wise: modest but measurable on large matrices.

### Thread Block Clusters and TMA Multicast

Hopper introduced thread block clusters: a group of SMs (up to 16, within a GPC) whose SMEM pools are directly accessible to each other (DSMEM). TMA multicast lets one GMEM load populate multiple SMs' SMEM simultaneously.

The cluster acts as a "super-SM" operating on a "super-tile". Since the Hilbert-curve traversal already maximizes locality, super-SMs can follow the same curve at coarser granularity.

Performance: 704 -> 734 TFLOP/s.

### Micro-Optimizations

- `setmaxnreg.{inc,dec}`: shift register budget from the lightweight producer WG to the compute-heavy consumer WGs
- Skip accumulator zero-init: first MMA uses `D = A @ B` mode, subsequent use `D = A @ B + D`
- Async stores via TMA: spill accumulator to SMEM, then let TMA copy to GMEM asynchronously (overlaps with compute)
- `__stwt`: bypass L1/L2 on the output write (avoids polluting caches with data that won't be reused)
- Faster PTX barriers: drop redundant arrive tokens (consumers don't need to signal `full[qidx]`; producer doesn't need all consumer threads to arrive on `empty[qidx]`)

## Full Performance Table (H100, bf16, Pranjal's worklog)

| Optimization | Before (TFLOP/s) | After (TFLOP/s) |
|---|---|---|
| Warp-tiling -> TC + TMA | 32 | 317 |
| Larger output tile | 317 | 423 |
| Pipeline TMA + TC | 423 | 498 |
| 128x128 -> 128x256 (2 consumer WGs) | 498 | 610 |
| Persistent kernels | 610 | 660 |
| Faster PTX barriers | 660 | 704 |
| Clusters + TMA multicast | 704 | 734 |
| Micro-opts | 734 | 747 |
| TMA async stores | 747 | 758 |
| Hilbert-curve scheduling | 758 | 764 |

cuBLAS performance on the same target dimensions was ~715 TFLOP/s; this kernel beats it at 764 TFLOP/s (~107%).

## Quantization Effects

**Tile quantization**: if matrix dimensions aren't divisible by tile size, edge tiles contain threads doing no useful work. More pronounced when tiles are large relative to matrix size.

**Wave quantization**: if total blocks / blocks_per_SM is not an integer, the last wave has most SMs idle. E.g., 115 blocks on 114 SMs (1 block/SM max) requires 2 waves - nearly double the time for 0.9% more work.

## PTX vs. SASS

Compiling with `-O3` exposes important behaviors:
- SASS unrolls the inner loop 16x (vs. PTX's 4x)
- LDG instructions are hoisted to the top of each unrolled chunk; FMAs cluster at the end (ILP/latency hiding)
- Compiler quirks: redundant zero-inits, unused PC register load, a predicate that's always true, padding NOPs

For performance-critical work, inspect SASS via `nvdisasm` or Nsight Compute. Some instructions (e.g., `wgmma`, `setmaxnreg`) have no CUDA C++ equivalent and require inline PTX.

## Key Tools

- Nsight Compute (`ncu --set full`): occupancy, waves, register usage, roofline position
- `nvdisasm`: disassemble SASS from compiled binaries
- `--ptxas-options=-v`: report per-kernel register/SMEM usage at compile time
- Godbolt (cuda.godbolt.org): interactive PTX/SASS inspection

## Connections

- [[GPU Memory Hierarchy]] - GMEM coalescing, SMEM bank conflicts, swizzling
- [[CUDA Programming Model]] - thread hierarchy, warp-groups, clusters (Hopper)
- [[CUDA Kernels for Deep Learning]] - broader kernel context, cuBLAS integration
- [[NVIDIA and CUDA Ecosystem]] - cuBLAS, CUTLASS, PTX/SASS toolchain
- [[Inference Hardware]] - H100 architecture, tensor cores, TMA hardware
- [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]] - primary source
- [[Source: CUDA for Deep Learning]] - foundational GEMM and kernel writing

---
title: GPU Memory Hierarchy
tags: [concept, cs, cuda, gpu]
created: 2026-04-06
updated: 2026-04-06
sources: 4
---

# GPU Memory Hierarchy

GPU memory is organized in a hierarchy of speed vs. capacity tradeoffs. The art of GPU optimization is keeping data in the fastest tier possible for as long as possible. From fastest to slowest:

## Memory Tiers

### Registers
- **Scope**: per-thread
- **Size**: 65,536 registers per SM on H100 (allocated among active warps)
- **Speed**: effectively instantaneous
- **Management**: automatic - the compiler assigns local variables to registers
- Local variables declared inside a kernel live here. If a kernel uses too many registers per thread ("register pressure"), the compiler spills to local memory (off-chip, slow). The 65,536-register budget on H100 is divided across all active warps on the SM - high register usage per thread limits occupancy.

### Shared Memory
- **Scope**: per-block (all threads in a block share it)
- **Size**: up to 228 KB per SM on H100 (configurable partition with L1), default 8 KB
- **Speed**: ~10 TB/s effective bandwidth (on-chip)
- **Management**: programmer-controlled via `__shared__` keyword

Shared memory is a programmer-managed cache. It is the primary tool for optimization: load data from slow global memory once into shared memory, then have all threads in the block reuse it from the fast on-chip store.

```cuda
__shared__ float tile[TILE_SIZE][TILE_SIZE];
// ... load from global memory ...
__syncthreads();  // ensure all threads have loaded before computing
// ... compute using tile ...
```

`__syncthreads()` is required to prevent race conditions when threads collaborate through shared memory.

**SMEM bank organization**: 32 banks, each 32 bits (4 bytes) wide. In a single cycle, SMEM can serve one access per bank (128 bytes total throughput per cycle). Bank conflicts occur when multiple threads in a warp access different addresses **in the same bank** - an N-way conflict serializes over N cycles, with worst-case 32-way conflict giving 32x serialization. **Broadcasting** (multiple threads reading the identical address) is free: the hardware multicasts with zero penalty. Source: [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]].

**Swizzling**: TMA (Hopper) applies XOR-based address remapping during GMEM->SMEM copies so that rows and columns of a matrix map to distinct banks, eliminating bank conflicts without programmer intervention. `Swizzle<3,4,3>` distributes elements diagonally across banks. See [[GEMM and Matmul Optimization]] for the XOR mask details.

### Distributed Shared Memory (DSMEM)
On Hopper, SMs within a thread block cluster (up to 16 SMs within a GPC) can directly read/write each other's SMEM. Enables TMA multicast: one GMEM load populates multiple SMs simultaneously.

### L1 Cache / Shared Memory Pool
Each SM has a configurable on-chip memory pool. CUDA lets you choose how much of it to use as shared memory (up to 228 KB on H100); the remainder becomes hardware-managed L1 cache. You cannot manually control what goes into L1.

**L1 hit/miss flow**: GMEM address -> extract set bits -> check all tags in set -> if tag match and valid: serve from data array; else: fetch from L2 (and cache the result, evicting via pseudo-LRU). The tag comparison is a hardware comparator array; the eviction policy is pseudo-LRU (approximation of least-recently-used to avoid the cost of exact LRU tracking).

### L2 Cache
- **Scope**: device-wide (shared across all SMs)
- **Management**: fully hardware-controlled
- Buffers reads and writes to global memory automatically. Helps when multiple SMs access the same data.

### Global Memory (VRAM / HBM)
- **Scope**: device-wide
- **Size**: 8-80 GB depending on GPU generation
- **Speed**: ~1 TB/s on consumer GPUs, ~3.35 TB/s on H100 SXM5 (HBM3)
- **Management**: programmer-controlled via `cudaMalloc`/`cudaFree`

The main data store. All data starts here. Most kernels are bottlenecked by global memory bandwidth rather than compute.

**DRAM physics**: DRAM cells store bits as charge in a capacitor (one transistor + one capacitor). Organized into rows; reading a row activates it into a row buffer (fast). Accessing a different row flushes and reloads (slow). GMEM coalescing (threads in a warp accessing contiguous addresses) keeps accesses within the same row burst, minimizing these row-switching penalties. A single access-pattern mistake that breaks coalescing - e.g., swapping `%` and `/` in thread index computation so that each thread strides across non-contiguous addresses - causes a **13x slowdown** on H100 (measured; source: [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]]).

### Tensor Memory Accelerator (TMA)
Introduced on Hopper. Hardware unit that performs asynchronous bulk copies between GMEM and SMEM (and SMEM to SMEM across clusters), triggered by a single thread. Handles swizzling automatically. Significantly reduces programmer burden compared to manual warp-cooperative loading. See [[GEMM and Matmul Optimization]] for TMA usage patterns.

### Constant Memory
- **Scope**: device-wide (all grids), read-only from device
- **Size**: 65,536 bytes (64 KB)
- **Speed**: as fast as shared memory when all threads in a warp access the same address (hardware broadcast); degrades with divergent access patterns
- **Management**: declared with `__constant__` outside any function; written from host via `cudaMemcpyToSymbol`

Constant memory is cached in a dedicated constant cache separate from L1. All threads in all grids see the same values. Ideal for read-only data that many threads use identically: convolution filter weights, physical constants, lookup tables. The 64 KB limit requires splitting large read-only datasets into chunks for multiple kernel invocations.

### Local Memory (Per-Thread Spill Storage)
- **Scope**: per-thread (private)
- **Location**: global DRAM (same latency and bandwidth as global memory)
- **Management**: automatic - compiler spills here when register budget is exceeded or for per-thread array variables with non-constant indices

Despite the name "local", this is not on-chip. Automatic array variables (e.g., `float arr[N]` inside a kernel) that cannot be register-allocated are placed in local memory. This is a common performance trap: code that looks like it uses registers is actually hitting DRAM at full global memory latency. Nsight Compute reports local memory usage per thread in its "Memory" section.

### Host Memory (System RAM)
- Connected to GPU via PCIe (slow, ~64 GB/s) or NVLink (fast, ~900 GB/s)
- Data must be explicitly transferred; no automatic migration

## Memory Bandwidth Reference

| Memory Level | Approx Bandwidth |
|---|---|
| Registers | ~instantaneous |
| Shared Memory | ~10 TB/s |
| L1 Cache | ~10 TB/s |
| L2 Cache | ~3-5 TB/s |
| Global Memory (HBM, H100) | ~3 TB/s |
| Global Memory (GDDR6X, 4090) | ~1 TB/s |
| PCIe 5.0 (host-device) | ~64 GB/s |

## Memory-Bound vs. Compute-Bound

Operations fall into two categories:
- **Compute-bound**: execution time is limited by arithmetic throughput. More compute = more time.
- **Memory-bound**: execution time is limited by how fast data can be loaded/stored. Common in DL operations with low arithmetic intensity (few operations per byte of data loaded).

Most DL operations are memory-bound. This is why GPUs invest heavily in memory bandwidth (HBM) and why techniques like shared memory tiling and kernel fusion (avoiding intermediate writes to global memory) provide such large gains.

**Arithmetic intensity** = FLOP / bytes transferred. High intensity = compute-bound; low intensity = memory-bound.

## Key Optimization: Shared Memory Tiling for GEMM

The canonical example: naive GEMM reads each element of A and B from global memory O(N) times. Tiled GEMM loads a tile of A and B into shared memory once, then all threads in the block reuse those values. Global memory traffic drops by the tile size factor.

```
Naive:  each output element reads K values from A and K values from B → O(N²K) global reads
Tiled:  each tile loads TILE_SIZE×K elements, shared among TILE_SIZE² threads → O(N²K/TILE_SIZE) global reads
```

## Memory Coalescing

Global memory accesses are most efficient when threads in a warp access consecutive memory addresses (coalesced access). The hardware can then serve the entire warp in a small number of transactions.

**Good** (coalesced): thread i accesses element i - sequential, merged into one transaction.
**Bad** (strided or random): thread i accesses element i*N - the hardware issues many separate transactions.

Matrix transpose is the classic example of poor coalescing: reading row-major and writing column-major means either reads or writes are strided. Shared memory tiling fixes this by buffering the data.

## PTX and SASS: Compilation Pipeline

CUDA C++ compiles to two intermediate/native representations:

- **PTX** (Parallel Thread Execution): virtual ISA. Forward-compatible across GPU generations because NVIDIA JIT-compiles it to native machine code at runtime. Exposes a clean, regular instruction set.
- **SASS** (Streaming ASSembler): the actual native ISA that runs on the hardware. Poorly documented by NVIDIA. The compiler (and hand-tuned libraries like cuBLAS/CUTLASS) apply low-level optimizations at the SASS level: instruction reordering for latency hiding, loop unrolling, register allocation tuning.

Compilation path: `CUDA C++ -> PTX -> SASS`. For peak-performance kernels, profiling at the SASS level (via Nsight Compute) is necessary to verify that the compiler produced the expected instruction mix. Source: [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]].

## CGMA Ratio: Diagnosing Memory Bottlenecks

The Compute-to-Global-Memory-Access (CGMA) ratio quantifies how efficiently a kernel uses memory bandwidth:

```
CGMA = floating-point operations per global memory access
```

A CGMA of 1.0 means the kernel performs one FLOP per word loaded. For hardware where bandwidth-limited throughput << peak FLOPS (as on every GPU generation), CGMA of 1.0 guarantees the kernel is memory-bound.

Example (from [[Source: Programming Massively Parallel Processors: A Hands-on Approach]]): Naive GEMM on G80 has CGMA = 1.0 because each multiply-add requires one load from A and one from B. With 86.4 GB/s bandwidth and 4 bytes per float, the maximum achievable throughput is 21.6 GFLOPS - only 6% of the 367 GFLOPS peak. Tiling to 16x16 raises CGMA to 16.0, pushing achievable throughput to 345 GFLOPS (~94% of peak).

CGMA = arithmetic intensity in the Roofline model. The "ridge point" where a kernel transitions from memory-bound to compute-bound is at CGMA = peak_FLOPS / (peak_bandwidth / sizeof(element)).

## Connections

- [[CUDA Programming Model]] - the programming model that accesses these memory tiers
- [[CUDA Kernels for Deep Learning]] - optimization using shared memory tiling
- [[Parallel Patterns in CUDA]] - CGMA ratio applied to reduction, stencil, and other patterns
- [[GEMM and Matmul Optimization]] - deep application of memory hierarchy to SOTA matmul
- [[Inference Hardware]] - H100 architecture and bandwidth specs in broader context
- [[NVIDIA and CUDA Ecosystem]] - cuBLAS, CUTLASS, PTX/SASS toolchain
- [[CPU Memory Architecture]] - CPU analog: DRAM physics, cache hierarchy, TLB, NUMA; compare hardware-managed CPU caches to programmer-managed GPU shared memory
- [[Source: CUDA for Deep Learning]] - foundational source
- [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]] - deep hardware model (DRAM physics, SMEM banks, L1 pipeline, TMA, swizzling, PTX/SASS)
- [[Source: What Every Programmer Should Know About Memory]] - Drepper's canonical reference on CPU memory subsystems
- [[Source: Programming Massively Parallel Processors: A Hands-on Approach]] - CGMA ratio, constant memory, local memory, tiling principles

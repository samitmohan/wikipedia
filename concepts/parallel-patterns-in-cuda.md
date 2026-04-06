---
title: Parallel Patterns in CUDA
tags: [concept, cs, cuda, gpu]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Parallel Patterns in CUDA

Recurring algorithmic structures that map well to GPU parallelism. Understanding these patterns - and their constraints - is more durable than memorizing specific kernels.

## Parallel Reduction

Reduces N elements to a single value (sum, max, min, etc.) using a tree of operations. The key challenge: N threads cannot all write to one location simultaneously without atomics or synchronization.

### Classic Shared-Memory Reduction

```cuda
__global__ void sumReduction(float* input, float* output, int n) {
    __shared__ float sdata[BLOCK_SIZE];
    int tid = threadIdx.x;
    int i = blockIdx.x * blockDim.x + threadIdx.x;

    sdata[tid] = (i < n) ? input[i] : 0.0f;
    __syncthreads();

    // Tree reduction in shared memory
    for (int stride = blockDim.x / 2; stride > 0; stride >>= 1) {
        if (tid < stride)
            sdata[tid] += sdata[tid + stride];
        __syncthreads();
    }

    if (tid == 0) output[blockIdx.x] = sdata[0];
}
```

Each block reduces its tile to one value. A second kernel (or recursive call) reduces the per-block results. For N elements with blocks of size B, this takes O(log N) steps and O(N) work total.

**Warp unrolling optimization**: The last 5 iterations (stride 32 down to 1) operate within a single warp. Within a warp, SIMT execution is synchronous, so `__syncthreads()` is unnecessary. Unrolling these steps explicitly removes the barrier overhead:

```cuda
if (tid < 32) {
    sdata[tid] += sdata[tid + 32];
    sdata[tid] += sdata[tid + 16];
    sdata[tid] += sdata[tid + 8];
    sdata[tid] += sdata[tid + 4];
    sdata[tid] += sdata[tid + 2];
    sdata[tid] += sdata[tid + 1];
}
```

**Warp divergence in reduction**: In a stride-based reduction, the `if (tid < stride)` check means only half the threads do work per step. At step 1, only thread 0 of each warp works - 31/32 threads are idle. This is unavoidable with the tree pattern, but interleaved addressing (accessing `sdata[tid*2]` vs `sdata[tid]`) causes bank conflicts and should be avoided.

### Atomic Reduction (Alternative)

For reductions over large arrays where block-level granularity is acceptable, atomics can replace the two-level reduction:

```cuda
atomicAdd(&globalSum, localSum);
```

Atomics serialize, so they are slower than the shared-memory tree when many threads collide on the same address. They are appropriate for low-contention cases or when simplicity matters more than peak throughput.

## Parallel Prefix Scan

Computes the running prefix sum (or other associative operation) of N elements. Unlike reduction (N -> 1), scan produces N outputs. Essential for stream compaction, radix sort, and many graph algorithms.

Two classic formulations:
- **Inclusive scan**: output[i] = input[0] + ... + input[i]
- **Exclusive scan**: output[i] = input[0] + ... + input[i-1], output[0] = identity

Efficient GPU scan uses a two-phase approach (up-sweep and down-sweep, Blelloch 1990). This is more complex than reduction and is typically used via thrust or CUB rather than hand-coded.

## Map / Element-wise Operations

The simplest pattern: apply a function independently to each element. No inter-thread communication required.

- ReLU, GELU, SiLU on activation tensors
- Element-wise add, multiply, scale
- Bias addition

One thread per element. Grid/block size chosen to cover all elements with a ceiling-division block count. Always add a bounds check.

## Stencil / Neighborhood Operations

Each output element depends on a fixed neighborhood of input elements (not just one). Examples: convolution, finite-difference solvers, image filters.

**Key challenge**: neighboring threads share significant input data. Without shared memory, each thread re-reads its neighborhood from global memory, causing enormous redundancy.

**Shared memory halo**: threads in a block load a tile plus a border ("halo") of `filter_radius` elements into shared memory. Interior threads use only shared memory; border threads need the halo to handle edge cases.

```
Tile in shared memory: [halo | tile data | halo]
Block threads load both the tile and the halo.
```

The reduction in global memory traffic is approximately (tile_size / (tile_size + 2 * halo))^d for d dimensions.

## Gather vs. Scatter

Two orientations for data-dependent access patterns:

- **Gather**: output[i] = f(input[index[i]]) - each thread reads from an indirect index. Read is irregular; write is regular.
- **Scatter**: output[index[i]] = f(input[i]) - each thread writes to an indirect index. Write is irregular; can cause race conditions requiring atomics.

Gather is generally preferred over scatter when possible, because irregular reads (random-access loads) are more hardware-friendly than irregular writes (which require atomics or careful ordering).

## CGMA Ratio and Roofline

The Compute-to-Global-Memory-Access (CGMA) ratio introduced by [[Source: Programming Massively Parallel Processors: A Hands-on Approach]]:

```
CGMA = floating-point operations / global memory accesses
```

For the G80 (86.4 GB/s bandwidth, 367 GFLOPS peak):
- CGMA = 1.0: bandwidth limit = 86.4/4 bytes * 1 FLOP = 21.6 GFLOPS - only 6% of peak
- CGMA = 16: bandwidth limit = 21.6 * 16 = 345 GFLOPS - 94% of peak

This is equivalent to the arithmetic intensity in the Roofline model. The goal of tiling and algorithmic restructuring is always to raise CGMA until the code becomes compute-bound rather than memory-bound.

| Pattern | Typical CGMA | Bandwidth-bound? |
|---|---|---|
| Element-wise (ReLU) | ~0.25 (1 FP op, 2 accesses R+W) | Yes, always |
| Naive GEMM | 1.0 | Yes |
| Tiled GEMM (16x16) | 16.0 | Near compute-bound |
| Convolution (3x3, no tiling) | ~4.5 | Yes |

## Cutoff Binning (Spatial Locality Optimization)

From the molecular dynamics case study in [[Source: Programming Massively Parallel Processors: A Hands-on Approach]]: when computing pairwise interactions with a cutoff radius (only nearby atoms interact), organizing atoms into spatial bins and only computing interactions within neighboring bins reduces work from O(N^2) to O(N * average_neighbors).

The key algorithmic insight: sequential algorithms can skip non-interacting pairs efficiently with sorted data structures; parallel algorithms need all threads to do approximately equal work, so bin sizes must be balanced. "Cutoff binning" is the GPU-friendly formulation: divide space into fixed-size bins, assign one thread block per output bin, only sum contributions from atoms in neighboring input bins.

## Connections

- [[CUDA Programming Model]] - thread hierarchy, `__syncthreads()`, warp structure
- [[GPU Memory Hierarchy]] - shared memory tiling enables high CGMA ratios
- [[CUDA Kernels for Deep Learning]] - reduction used in softmax, layer norm; scan used in top-k sampling
- [[Source: Programming Massively Parallel Processors: A Hands-on Approach]] - foundational source for reduction and CGMA ratio

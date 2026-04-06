---
title: CUDA Kernels for Deep Learning
tags: [concept, cs, cuda, gpu]
created: 2026-04-06
updated: 2026-04-06
sources: 4
---

# CUDA Kernels for Deep Learning

Deep learning maps unusually well to GPU parallelism because most operations fit the "same operation, different data" pattern. This page covers the core DL kernels and how they're implemented in CUDA.

## Development Methodology

Always write a CPU reference first. The workflow:
1. Implement the operation as a simple CPU loop
2. Implement the CUDA kernel
3. Verify output element-by-element against the CPU reference
4. Optimize (only after correctness is confirmed)

This "isolate and conquer" strategy catches indexing bugs before they contaminate performance tuning.

## GEMM (General Matrix Multiplication)

GEMM (`C = alpha * A @ B + beta * C`) is the computational core of every dense layer, attention projection, and embedding lookup. A is M×K, B is K×N, C is M×N.

**Parallelization strategy**: launch a 2D grid of threads matching C's dimensions. Each thread computes one output element - a dot product of a row of A with a column of B.

```cuda
__global__ void gemm_kernel(const float* A, const float* B, float* C,
                             int M, int N, int K) {
    int row = blockIdx.y * blockDim.y + threadIdx.y;
    int col = blockIdx.x * blockDim.x + threadIdx.x;
    if (row < M && col < N) {
        float sum = 0.0f;
        for (int k = 0; k < K; ++k)
            sum += A[row * K + k] * B[k * N + col];
        C[row * N + col] = sum;
    }
}
```

Naive GEMM is severely memory-bound: each output element reads K values from global memory, most of them redundant with other threads. A single access-pattern mistake (swapping `%` and `/` in thread index computation, making GMEM non-coalesced) causes a 13x slowdown on H100. Optimization via shared memory tiling is the primary technique covered in [[GPU Memory Hierarchy]].

For the full optimization progression from naive (32 TFLOP/s) to near-cuBLAS (764 TFLOP/s) on H100, see [[GEMM and Matmul Optimization]].

### Warp-Tiling Algorithm

The pre-Hopper SOTA approach (from [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]]):

1. Divide the output matrix C into tiles of shape Bm x Bn (e.g., 128x128)
2. For each K-dimension step of width Bk (e.g., 16): load a tile of A (Bm x Bk) and B (Bk x Bn) from GMEM into SMEM
3. Each thread computes an 8x4 sub-tile of output elements by accumulating outer products into registers
4. Store A **transposed** in SMEM so that the inner loop can use vectorized (128-bit) loads

Key insight: each thread accumulates its partial results entirely in registers across all K steps, then writes once to GMEM. This maximizes register reuse and minimizes GMEM writes. Achieves ~32 TFLOP/s on H100 bf16 - near-SOTA for pre-Volta hardware, but orders of magnitude below what tensor cores enable.

### Hopper SOTA: From 32 to 764 TFLOP/s

The jump from warp-tiling to Hopper-optimal kernels involves four compounding techniques, each eliminating a distinct bottleneck (source: [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]]):

| Stage | Throughput | Bottleneck Removed |
|---|---|---|
| Warp-tiling baseline | 32 TFLOP/s | - |
| Tensor cores + TMA | 317 TFLOP/s | Compute: scalar FMAs -> tensor core WGMMA |
| Pipelining (async producer-consumer) | 498 TFLOP/s | TMA latency exposed during compute |
| Persistent kernels + Hilbert scheduling | 764 TFLOP/s | Kernel launch overhead + cache thrashing |

**~107% of cuBLAS** reached at the final stage.

#### WGMMA (Warp-Group Matrix Multiply Accumulate)

Hopper's tensor core instruction operates cooperatively across 4 warps (128 threads). A single `wgmma.mma_async.sync.aligned.m64n64k16.f32.bf16.bf16` instruction computes a 64x64x16 matmul fragment. The 4-warp warp-group must coordinate - each warp contributes a subset of the input tiles and accumulates a subset of the output. Supersedes the per-warp WMMA instructions from Volta/Turing.

#### TMA (Tensor Memory Accelerator)

Hardware unit that issues async bulk copies from GMEM to SMEM triggered by a single thread (not the whole warp). Handles address translation and automatic **swizzling** (XOR-based address remapping, e.g., `Swizzle<3,4,3>`) that distributes matrix rows/columns diagonally across the 32 SMEM banks, eliminating bank conflicts without programmer intervention.

#### Producer-Consumer Architecture

The key to pipelining TMA and WGMMA:
- **Producer warp-group**: issues TMA loads to fill a circular SMEM queue (double or triple buffered)
- **Consumer warp-groups**: drain the queue by running WGMMA on ready tiles

The producer and consumer overlap in time: while consumers run tensor cores on tile N, the producer is already loading tile N+1. This hides the TMA latency (~100s of cycles) behind compute.

#### Persistent Kernels + Hilbert Curve Scheduling

Standard ("non-persistent") kernels: one thread block per output tile. For large matrices, this incurs significant CPU-side kernel launch overhead and forces each block to cold-load its data.

Persistent kernels: thread blocks live for the entire matrix multiply, each processing many tiles in sequence. Benefits:
- Eliminates repeated kernel launch overhead
- Thread blocks develop L2 warmth across their tile sequence
- Enables custom tile traversal order

**Hilbert curve scheduling**: instead of row-major tile traversal (which sweeps across and discards cache lines), a space-filling Hilbert curve visits tiles in an order that maximizes spatial locality - neighboring tiles in traversal order are also spatially adjacent in both A and B. Reduces L2 misses substantially.

#### DSMEM and Thread Block Clusters

Hopper clusters group up to 16 SMs within a GPC. With DSMEM (Distributed Shared Memory), SMs in a cluster can directly read/write each other's shared memory. TMA multicast: a single GMEM load can populate SMEM on multiple SMs simultaneously, reducing GMEM traffic when tiles are reused across cluster members.

In practice, use **cuBLAS** (`cublasSgemm`) rather than writing custom GEMM - it is heavily optimized for each GPU generation. CUTLASS (and custom kernels following CUTLASS patterns) can exceed cuBLAS on specific matrix shapes on Hopper/Blackwell.

## Softmax

Softmax converts a vector of logits to a probability distribution. Four steps: find max (for numerical stability), subtract max, exponentiate, normalize by sum.

**Parallelization challenge**: softmax is a reduction - each output element requires knowing the max and sum of the entire row. Naive approach assigns one thread per output element, and each thread reads the entire row twice (to compute max, then sum). This is highly redundant.

The naive kernel works but is the standard example of why reduction operations need special treatment. Optimized versions use warp-level and block-level parallel reductions via shared memory.

## Convolution

### 1D Convolution
Sliding a filter of size K across an input of size N, producing output of size N-K+1. Each output position is a dot product of the filter with a local window.

**Parallelization**: one thread per output element. Each thread performs the inner K-step dot product loop.

### 2D Convolution
Same principle extended to 2D: filter of size KxK slides across an image. Output pixel at (r, c) is the dot product of the filter with the image patch at (r, c).

**Parallelization**: one thread per output pixel, 2D grid matching the output feature map dimensions. Each thread runs the 2-nested-loop dot product over the filter.

Naive 2D convolution re-reads input pixels many times (once per output pixel that overlaps with each input pixel). Shared memory tiling significantly reduces global memory traffic.

## Pooling (Max Pooling 2D)

Max pooling downsamples a feature map by taking the maximum value in each non-overlapping window.

**Parallelization**: identical to convolution - one thread per output pixel. Instead of a dot product, the thread scans its window for the maximum value.

## Activation Functions (ReLU, GELU, SiLU)

Element-wise operations. Each output depends on exactly one input - the simplest parallel case.

```cuda
__global__ void relu_kernel(float* x, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) x[i] = fmaxf(0.0f, x[i]);
}
```

## Full MLP Training in CUDA

The complete training pipeline for a two-layer MLP at the CUDA level (from [[Source: CUDA for Deep Learning]]):

**Forward pass**: input → matmul → bias add → ReLU → matmul → bias add → softmax

**Backward pass** (chain rule, reverse order):
- Softmax + cross-entropy gradient: `dL/dZ = (probs - one_hot) / batch_size`
- Linear layer: `dL/dW = X^T @ dL/dY`, `dL/dX = dL/dY @ W^T`, `dL/db = sum(dL/dY, axis=0)`
- ReLU: gradient is gated - passes through where input > 0, zero otherwise

**Weight update**: `W -= lr * dL/dW`

### Backprop Gradient Shapes

A key invariant: gradient shapes always match parameter shapes. If `W` is shape (M, N), then `dL/dW` is also (M, N). Violation indicates a bug.

## cuBLAS Integration

For production use, replace custom matmul kernels with cuBLAS:

```c
cublasHandle_t handle;
cublasCreate(&handle);

float alpha = 1.0f, beta = 0.0f;
cublasSgemm(handle, CUBLAS_OP_N, CUBLAS_OP_N,
            N, M, K,
            &alpha, B, N,
            A, K, &beta,
            C, N);
```

**Critical**: cuBLAS uses column-major layout. For row-major data (standard in C), reverse the argument order (compute B×A instead of A×B) and swap M/N dimensions. This exploits the identity `(A @ B)^T = B^T @ A^T`.

Weight updates use `cublasSaxpy`: `Y = alpha * X + Y` which directly implements `W -= lr * grad_W`.

## Performance Profile

Naive CUDA vs. cuBLAS CUDA for MNIST MLP training (10 epochs):
- Naive CUDA: 2.9s total
- cuBLAS CUDA: 1.4s total (2x gain from optimized GEMM alone)
- C baseline: 185.2s (64x slower than cuBLAS)

Forward and backward passes are roughly equal in cost. Data loading overhead becomes significant at small model sizes.

## Thread Granularity Tuning

An important dimension of optimization not captured in the "one thread per output element" pattern: adjusting how much work each thread does.

**Problem**: In naive tiled GEMM, two blocks that compute adjacent horizontal output tiles both load the same row of A from global memory. This is redundant. By merging the two blocks into one - each thread now computes two output elements instead of one - the A row is loaded once and reused for both outputs.

**Effect**: Global memory traffic for A drops by ~25% (from 1 load per output to 1 load per 2 outputs). The instruction count also improves because there are now more independent multiply-add instructions between each tile load, enabling the compiler to pipeline them better.

**Tradeoff**: Higher thread granularity (more work per thread) uses more registers and shared memory per block, which reduces occupancy (fewer blocks fit on an SM). On G80/GT200, merging 4 adjacent horizontal blocks (each thread computes 4 elements) was found optimal for 2048x2048 matrix multiply. Beyond that, register pressure causes occupancy to fall enough to hurt performance.

**Rule of thumb**: Thread granularity is a tuning knob that trades off redundant memory traffic against register/SMEM pressure and parallelism. The right value depends on the matrix size, the tile size, and the SM's resource budget.

## Instruction Mix Optimization

Modern GPUs have limited instruction throughput. On G80/GT200, only ~1/3 of instructions in a naive dot-product loop are floating-point arithmetic:

```
Per loop iteration: 2 FP instructions, 1 branch, 2 address arithmetic, 1 counter increment
FP fraction: 2/6 = 33%
```

This means the kernel runs at most at 1/3 of peak FLOPS even if memory is not the bottleneck.

**Loop unrolling** eliminates the branch and loop counter overhead. With a known tile size, the compiler can unroll all K iterations:
- Branch instruction removed
- Counter increment removed
- Index arithmetic replaced by constant offsets in load addressing modes (no extra ops)
- Result: FP instructions dominate the instruction stream, close to 100% efficiency

Use `#pragma unroll` to hint to nvcc. For tiles with compile-time-known sizes, the compiler often unrolls automatically. For larger or dynamic tile sizes, unrolling must be manual.

**Data prefetching**: issue the next tile's global memory load before finishing the current tile's computation, so memory latency is hidden behind compute. This requires holding two tiles' data in registers simultaneously, which increases register pressure. For 4-way thread granularity (large register usage), adding prefetching can push register usage past the SM's budget, making the kernel unrunnable on G80.

**Interaction of techniques**: tiling, unrolling, prefetching, and thread granularity interact. Applying all of them together can produce negative results if register or SMEM pressure kills occupancy. The optimization loop is: apply one technique, measure, check occupancy, then add the next.

## Layer Normalization Kernel

Layer norm computes for each vector x of size H:
```
y = (x - mean(x)) / sqrt(var(x) + eps) * gamma + beta
```

This requires two passes over x: one for mean, one for variance. Both are reductions followed by element-wise operations. In a fused kernel:
1. One thread block handles one vector (one token's activations)
2. Parallel reduction across threads for mean and variance
3. Second pass normalizes using shared mean/variance

The reduction pattern is exactly the parallel reduction from [[Parallel Patterns in CUDA]], applied here in a DL context. Using a warp shuffle reduction (instead of shared memory) avoids bank conflicts for the last warp's reduction steps.

## Connections

- [[CUDA Programming Model]] - the thread/block/grid model underlying all kernels
- [[GPU Memory Hierarchy]] - memory optimization for these kernels, CGMA ratio
- [[Parallel Patterns in CUDA]] - reduction pattern (used in softmax, layer norm); loop unrolling; CGMA ratio as diagnostic
- [[GEMM and Matmul Optimization]] - deep dive on GEMM from naive to SOTA Hopper kernel
- [[NVIDIA and CUDA Ecosystem]] - cuBLAS, cuDNN, CUTLASS
- [[Neural Networks]] - the DL operations being implemented
- [[Transformer Architecture]] - the kernels extend to attention, layer norm, etc.
- [[Floating Point in GPU Computing]] - precision of accumulation in reductions, FP16/BF16 for tensor cores
- [[Source: CUDA for Deep Learning]] - foundational source
- [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]] - Hopper SOTA matmul
- [[Source: Programming Massively Parallel Processors: A Hands-on Approach]] - thread granularity, loop unrolling, instruction mix, CGMA ratio

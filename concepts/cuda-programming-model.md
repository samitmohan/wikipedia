---
title: CUDA Programming Model
tags: [concept, cs, cuda, gpu]
created: 2026-04-06
updated: 2026-04-06
sources: 3
---

# CUDA Programming Model

CUDA (Compute Unified Device Architecture) is NVIDIA's programming model for general-purpose GPU computation. It exposes the GPU as a massively parallel coprocessor to the CPU, requiring explicit coordination between the two.

## Host and Device

The host is the CPU and system RAM. The device is the GPU and its VRAM. They are physically separate with distinct address spaces - a pointer to host memory cannot be dereferenced on the device and vice versa.

The four-step CUDA workflow every program follows:
1. Allocate memory on the device (`cudaMalloc`)
2. Copy input data from host to device (`cudaMemcpy` with `cudaMemcpyHostToDevice`)
3. Launch kernel(s) to execute on the device
4. Copy results from device to host (`cudaMemcpy` with `cudaMemcpyDeviceToHost`)

Memory cleanup uses `cudaFree` (device) and `free` (host).

## Kernels

A kernel is a C++ function marked `__global__` that is called from host code and executed by many threads on the device. Unlike regular functions that run once, kernels run simultaneously across thousands of threads.

```cuda
__global__ void vectorAdd(float *a, float *b, float *c, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) {
        c[i] = a[i] + b[i];
    }
}
```

Kernel launch syntax: `kernelName<<<gridDim, blockDim>>>(args...)` where the triple-angle-brackets specify the execution configuration.

## Thread Hierarchy

CUDA organizes threads in a two-level hierarchy:

- **Thread**: the smallest unit. Each thread runs one instance of the kernel. Lightweight - hardware-managed, not OS-managed.
- **Block**: a group of threads. Threads within a block can cooperate via shared memory and synchronization (`__syncthreads()`). Max 1024 threads per block.
- **Grid**: a collection of blocks. Blocks are independent - no synchronization between blocks within a kernel launch.

Both blocks and grids can be 1D, 2D, or 3D using the `dim3` type.

### Calculating Global Thread Index

For 1D grids, the universal formula:
```cuda
int i = blockIdx.x * blockDim.x + threadIdx.x;
```

For 2D grids (e.g., matrix operations):
```cuda
int row = blockIdx.y * blockDim.y + threadIdx.y;
int col = blockIdx.x * blockDim.x + threadIdx.x;
```

**Always add a boundary check** - the thread count rounded up to fill blocks often exceeds the data size:
```cuda
if (i < n) { /* do work */ }
```

### Grid Size Calculation

Ceiling division ensures enough blocks to cover all elements:
```cuda
int blocksPerGrid = (n + threadsPerBlock - 1) / threadsPerBlock;
```

## Warps

At the hardware level, threads within a block are grouped into **warps** of 32 threads. All threads in a warp execute the same instruction simultaneously (SIMT - Single Instruction, Multiple Threads). This is the fundamental unit of GPU scheduling.

**Warp divergence**: if threads in a warp take different code paths (e.g., due to `if/else`), the GPU serializes the branches. Both paths execute, but inactive threads are masked off. This kills parallelism and should be avoided in hot paths.

**Warp group**: 4 warps = 128 threads. On Hopper, this is the unit of execution for `wgmma.mma_async` (tensor core matmul). Persistent kernels are typically structured around warp-groups: a producer WG drives TMA, consumer WG(s) drive tensor cores.

## Hopper Extensions

Hopper (H100) introduced three major additions to the CUDA programming model:

**Thread Block Clusters**: a new hierarchy level between blocks and the grid. A cluster groups 1-16 blocks across SMs within the same GPC. Threads across blocks in a cluster can directly access each other's shared memory (DSMEM) and synchronize via cluster barriers. The cluster is the hardware unit for TMA multicast. Not all cluster sizes are valid - fused-off SMs on product chips constrain valid configurations (e.g., can't span more than 2 SMs on some H100 SKUs).

**Warp-Group Cooperative Instructions**: `wgmma.mma_async` is a warp-group instruction - all 4 warps in the group must participate. The accumulator registers are partitioned across the 128 threads of the group. This instruction has no CUDA C++ equivalent; it requires inline PTX.

**Asynchronous Transaction Barriers**: `mbarrier` (SMEM barriers) that count both thread arrivals and byte completions. When combined with TMA, a single barrier can gate on "all threads arrived AND all bytes transferred", replacing the coarser `__syncthreads()` + `cp_async_wait_all()` pattern from Ampere.

## Parallelism vs. Concurrency on an SM

These are distinct:
- **Parallelism** (instruction-level): each SM has 4 warp schedulers, each issuing one warp instruction/cycle -> at most 4 warps (128 threads) execute instructions simultaneously
- **Concurrency** (scheduling): each SM can track up to 64 warps (2048 threads). Resident warps are swapped in/out to hide memory and pipeline latency.

This is why "occupancy" matters: more concurrent warps means more opportunities to hide latency by switching to a ready warp when one stalls.

## Occupancy

Occupancy = active warps / maximum warps per SM. Three resources limit it:
1. Registers: each SM has 65,536 registers. A kernel using 32 registers/thread with 1024 threads/block uses 32,768 registers/block -> max 2 blocks/SM.
2. Shared memory: configurable per-SM pool. Default 8 KB -> up to 8 blocks/SM. Can be raised to 228 KB on H100 for larger tiles.
3. Threads/warps: max 2048 threads/SM -> with 1024 threads/block, max 2 blocks/SM.

Final limit = min of all three constraints.

## PTX and SASS

CUDA C++ compiles to PTX (virtual ISA), which `ptxas` compiles to SASS (native ISA). PTX provides forward compatibility: code compiled to PTX years ago still runs on modern GPUs via JIT recompilation.

SASS is poorly documented but inspectable via `nvdisasm` or Nsight Compute. The compiler often produces better code than PTX suggests (e.g., unrolling 16x in SASS vs. 4x in PTX). For performance-critical kernels, verify the compiler's output. Some Hopper instructions (`wgmma`, `setmaxnreg`) have no CUDA C++ equivalent and require inline PTX: `asm volatile("instruction" ::: "memory");`

## Built-in Variables

| Variable | Meaning |
|---|---|
| `threadIdx.{x,y,z}` | Thread index within its block |
| `blockIdx.{x,y,z}` | Block index within the grid |
| `blockDim.{x,y,z}` | Number of threads per block in each dimension |
| `gridDim.{x,y,z}` | Number of blocks in the grid in each dimension |

## CPU vs. GPU Design Philosophy

| CPU | GPU |
|---|---|
| Few powerful cores (8-64) | Thousands of simpler cores |
| Optimized for latency | Optimized for throughput |
| Large caches, complex control logic | More silicon for arithmetic units |
| Sequential-friendly | Parallel-friendly |
| OS-managed threads | Hardware-managed SIMT |

Deep learning is a throughput problem: doing billions of identical operations on different data. GPUs win not on per-operation speed but on the number of simultaneous operations.

## Recognizing Parallelization Opportunities

The key pattern: **same operation, different data**. When you see a loop where each iteration is independent, that's a GPU opportunity:
- Activation functions (ReLU on every element)
- Element-wise operations
- Matrix multiply outputs (each output element is independent)
- Attention scores (quadratic in sequence length but all independent)

## Asynchronous Execution

Kernel launches are asynchronous from the host's perspective - the CPU returns immediately after issuing the launch. Use `cudaDeviceSynchronize()` to block the CPU until all GPU work completes.

For accurate kernel timing, use CUDA Events rather than wall-clock timers:
```cuda
cudaEvent_t start, stop;
cudaEventCreate(&start); cudaEventCreate(&stop);
cudaEventRecord(start);
myKernel<<<grid, block>>>(args);
cudaEventRecord(stop);
cudaEventSynchronize(stop);
float ms;
cudaEventElapsedTime(&ms, start, stop);
```

## Transparent Scalability

Blocks are the unit of scalability. Because threads in different blocks cannot synchronize with each other during a kernel, the runtime is free to schedule blocks in any order on any number of SMs. The same binary runs unchanged on a 16-SM GPU (G80) and a 30-SM GPU (GT200): on the former, blocks queue up and execute in batches; on the latter, more run simultaneously. This property - the same code running at different speeds on different hardware without recompilation - is called transparent scalability.

The constraint is the flip side: **the only safe way for threads in different blocks to synchronize is to end the kernel and launch a new one.** Any cross-block communication that requires ordering must go through global memory, and ordering is enforced by kernel boundaries.

## Variable Scope and Lifetime

CUDA distinguishes five variable storage types, each with different scope and lifetime:

| Declaration | Storage | Scope | Lifetime |
|---|---|---|---|
| Automatic scalar (`float x`) | Register | Thread | Kernel |
| Automatic array (`float x[N]`) | Local memory (global DRAM) | Thread | Kernel |
| `__shared__ float s[N]` | Shared memory | Block | Kernel |
| `__device__ float g` | Global memory | All grids | Application |
| `__constant__ float c[N]` | Constant memory (cached) | All grids | Application |

**Local memory** (automatic arrays) is a common performance trap: it looks like a local variable but lives in slow global DRAM. The compiler promotes scalar automatics to registers, but arrays without constant indices cannot be register-allocated and spill to local memory.

**Constant memory** holds up to 65,536 bytes of read-only data that is shared across all threads in all grids. It is cached; when all threads in a warp read the same address (broadcast), access is as fast as a register read. Useful for filter weights in convolution, lookup tables, and configuration parameters.

## OpenCL Correspondence

OpenCL is the cross-vendor alternative to CUDA. The concepts map directly:

| CUDA | OpenCL |
|---|---|
| thread | work item |
| block | work group |
| grid | NDRange |
| `threadIdx.x` | `get_local_id(0)` |
| `blockIdx.x * blockDim.x + threadIdx.x` | `get_global_id(0)` |
| `__shared__` | `__local` |
| `__constant__` | `__constant` |
| register/local memory | private memory |
| `cudaMalloc` | `clCreateBuffer` |

OpenCL requires explicit context and command queue management that the CUDA runtime API handles transparently. OpenCL kernels are compiled at runtime from source strings; CUDA kernels are compiled ahead of time by `nvcc`.

## Connections

- [[GPU Memory Hierarchy]] - the memory tiers that kernels operate on (including TMA, DSMEM)
- [[CUDA Kernels for Deep Learning]] - applying this model to DL operations
- [[Parallel Patterns in CUDA]] - reduction, scan, stencil patterns; transparent scalability in practice
- [[GEMM and Matmul Optimization]] - advanced use of warp-groups, clusters, persistent kernels
- [[NVIDIA and CUDA Ecosystem]] - cuBLAS, cuDNN, nvcc toolchain
- [[Inference Hardware]] - H100 SM count, GPC layout, tensor cores
- [[Source: CUDA for Deep Learning]] - foundational source
- [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]] - deep dive on Hopper extensions
- [[Source: Programming Massively Parallel Processors: A Hands-on Approach]] - transparent scalability, variable scopes, OpenCL mapping

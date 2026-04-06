---
title: AI Hardware Acceleration
tags: [concept, cs, ml-systems, hardware]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# AI Hardware Acceleration

Specialized hardware architectures designed to accelerate the matrix operations and data movement patterns of deep learning. Covers the full spectrum from GPUs to TPUs, FPGAs, ASICs, and the systems-level concepts that govern them.

## Why General-Purpose CPUs Fall Short

Neural networks are dominated by matrix multiplications (GEMMs) and element-wise operations. These have high arithmetic intensity (many FLOPs per byte of data moved) but CPUs are designed for sequential, branch-heavy code with large caches for random access. ML workloads need:
- Massive parallelism (thousands of multiply-accumulate operations simultaneously)
- High memory bandwidth (weights and activations must stream from memory)
- Low-overhead data movement

## The Roofline Model

Every compute operation has two potential bottlenecks:
- **Compute-bound**: arithmetic units are saturated; adding memory bandwidth won't help
- **Memory bandwidth-bound**: data can't be fetched fast enough; compute units are idle

**Arithmetic intensity** = FLOPs / bytes of memory access.

For a given hardware platform: if arithmetic intensity > ridge point (peak FLOPs / peak bandwidth), the operation is compute-bound; otherwise memory-bandwidth-bound.

Most large matrix multiplications are compute-bound on modern GPUs. Elementwise operations (activations, layer norm) are bandwidth-bound.

## GPUs

Massively parallel processors with thousands of simple cores. Originally designed for graphics (SIMD: same instruction on many data streams).

**Architecture for DL**:
- Tensor Cores (NVIDIA Volta+): dedicated units for FP16/BF16 matrix-multiply-accumulate (MMA). 4×4 tile operations at each Tensor Core. 2× to 8× throughput vs CUDA cores for DL workloads.
- HBM (High Bandwidth Memory): stacked DRAM integrated on the same package. H100: 3.35TB/s bandwidth vs DDR5's ~100GB/s.
- NVLink: high-bandwidth GPU-GPU interconnect for multi-GPU training (900 GB/s on H100 NVLink4).

**Why GPUs dominate training**: mature software ecosystem (CUDA, cuBLAS, cuDNN), massive parallelism for batch operations, large HBM for large models.

See [[Inference Hardware]] and [[NVIDIA and CUDA Ecosystem]] for more.

## TPUs (Tensor Processing Units)

Google's custom ASIC for matrix operations. Designed from the ground up for neural network workloads.

**Architecture**:
- **Systolic array**: 2D mesh of multiply-accumulate units. Data flows through the array in a wave pattern - each unit passes its result to the next, enabling pipelined matrix multiplication with high arithmetic intensity.
- **bfloat16 native**: TPUs natively support bfloat16 (same dynamic range as FP32), designed specifically for DL training.
- **Matrix Multiply Unit (MXU)**: 128×128 systolic array per chip (TPU v4), capable of 128×2 = 256 pipelined cycles for 128×128 matrix product.

**TPU Pod**: interconnect for multi-chip TPU training. Google uses torus topology for low-latency all-reduce.

**Advantage over GPU**: more efficient for transformer training at Google-scale. Less flexible for custom operations vs CUDA.

## FPGAs (Field-Programmable Gate Arrays)

Reconfigurable hardware: logic gates that can be wired to implement custom circuits.

**Advantages for ML inference**:
- Custom data paths (no general-purpose overhead)
- Deterministic latency (no OS jitter, no shared resources)
- Energy efficient for specific fixed workloads
- Can implement exotic precision (INT3, INT2) not supported in standard hardware

**Disadvantages**:
- Lower peak throughput than GPU/ASIC at same power
- Programming complexity (HDL or HLS)
- Long design iteration cycles

**Use cases**: latency-critical low-power inference at moderate throughput (edge devices, network processing, autonomous vehicle perception pipelines).

## ASICs (Application-Specific Integrated Circuits)

Custom chips designed for a single workload. Maximum efficiency, zero flexibility.

**Examples**:
- Google TPU (specialized ASIC for matrix ops, but productized - closer to ASIC than FPGA)
- Apple Neural Engine: in every A-series/M-series chip; highly optimized for CoreML inference
- Graphcore IPU: graph-native architecture for irregular ML computations
- Cerebras WSE: wafer-scale engine, largest chip ever made, optimized for sparse large models
- AWS Trainium/Inferentia: Amazon's training and inference ASICs

**Economics**: ASICs only make sense at massive scale (millions of units or very large datacenter deployments). NRE (non-recurring engineering) cost is tens to hundreds of millions of dollars.

## Dataflow Optimization

The key insight: for neural networks, the bottleneck is often **data movement**, not arithmetic. Moving data from DRAM to compute units costs 100-1000× more energy than performing the computation.

**Dataflow strategies** control the order in which data is read, computed, and written:

- **Weight stationary**: keep weights in scratchpad, stream activations. Good when weights are small enough to fit.
- **Output stationary**: accumulate partial sums in place. Good for large output feature maps.
- **Input stationary**: keep inputs in place, cycle through weights and outputs.
- **Row stationary**: Eyeriss architecture. Minimizes total data movement by reusing every type of data optimally.

**Tiling/blocking**: partition large matrices into tiles that fit in fast local memory (scratchpad/cache). Process tile by tile, minimizing slow DRAM accesses.

**Operator fusion**: fuse multiple operations (e.g., GEMM + bias add + activation) into a single kernel, keeping intermediate results in registers instead of writing to DRAM. Flash Attention is an example of extreme operator fusion for the attention mechanism.

## Memory Systems for AI

Memory hierarchy from fast/small to slow/large:
1. Registers: <1KB, ~1 cycle
2. Shared memory / scratchpad: 32-192KB, ~5 cycles
3. L1/L2 cache: 256KB-64MB, ~10-100 cycles
4. HBM: 16-80GB, ~200 cycles, high bandwidth
5. DRAM / system memory: TB-scale, ~1000 cycles
6. NVMe SSD: PB-scale, >100,000 cycles

For large language models: weights alone for a 70B parameter model at FP16 = 140GB. Doesn't fit in a single H100's 80GB HBM. Multi-GPU or model parallelism required.

## Multi-Chip Acceleration

Beyond a single accelerator:
- **NVLink / NVSwitch**: NVIDIA's GPU interconnect. NVSwitch allows any-to-any GPU communication within a server.
- **InfiniBand**: inter-node network for multi-server clusters. ~200-400 GB/s (vs NVLink's 900 GB/s).
- **Torus networks**: used by Google TPU Pods and Cerebras - efficient for collective communications (AllReduce).

See [[Distributed Training]] for how multi-chip systems are used in practice.

## AI Compiler Stack

Hardware-specific kernels are written manually (cuBLAS, XLA) but the gap between high-level models and hardware is bridged by compilers:
- **XLA** (Accelerated Linear Algebra): Google's compiler for JAX/TensorFlow → TPU/GPU
- **TVM**: open-source ML compiler, auto-tune kernels for any hardware target
- **MLIR**: multi-level IR serving as common substrate for compiler backends
- **Triton**: Python-like DSL for writing GPU kernels (used by Flash Attention)

Compilers automatically tile operations, fuse kernels, and optimize memory access patterns for target hardware.

## Connections

- [[CUDA Programming Model]] - NVIDIA GPU software model
- [[GPU Memory Hierarchy]] - memory system in detail
- [[CUDA Kernels for Deep Learning]] - manually optimized GPU operations
- [[Inference Hardware]] - GPU generations for serving
- [[ML Deployment Spectrum]] - hardware selection by deployment tier
- [[Model Optimization]] - software-hardware co-design
- [[Distributed Training]] - multi-chip training
- [[Inference Optimization]] - runtime optimizations leveraging hardware
- [[NVIDIA and CUDA Ecosystem]] - NVIDIA software stack

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapters 8, 11
- [[Source: CUDA for Deep Learning]] - GPU architecture and CUDA programming
- [[Source: Inference Engineering]] - hardware for serving workloads

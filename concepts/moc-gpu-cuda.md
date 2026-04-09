---
title: "MOC: GPU and CUDA Programming"
tags: [concept, cs, cuda, gpu, moc]
created: 2026-04-07
updated: 2026-04-07
sources: 0
---

# MOC: GPU and CUDA Programming

A learning path through GPU programming - starting with the mental model, moving through the memory hierarchy that determines performance, then to writing kernels that actually approach hardware limits. The final section connects this to why it matters for LLM inference.

---

## The Programming Model

The GPU is a machine for running thousands of threads simultaneously, but those threads are not independent in the way CPU threads are. They execute in lockstep groups of 32 (warps), and understanding this constraint is what separates code that runs fast from code that merely runs. Start here before touching any kernel.

- [[CUDA Programming Model]] - host/device model, grids/blocks/warps, kernel launches, divergence

---

## Memory Hierarchy

GPU performance almost always comes down to memory, not compute. The hierarchy runs from registers (fastest, per-thread) through shared memory (programmable L1, per-block) to global memory (high bandwidth but latency-bound). Knowing how each tier behaves - and how to stage data through shared memory to maximize reuse - is the core skill of CUDA optimization.

- [[GPU Memory Hierarchy]] - registers, shared memory, L1/L2 cache, global memory, coalescing
- [[CPU Memory Architecture]] - useful contrast: DRAM physics, cache design, NUMA on the host side

---

## Kernel Patterns

GEMM is the kernel that matters most for deep learning - nearly every linear layer and attention head reduces to matrix multiplication. Beyond GEMM, a handful of parallel patterns (reduction, scan, stencil) recur everywhere; understanding their canonical GPU implementations unlocks the ability to write any kernel.

- [[CUDA Kernels for Deep Learning]] - GEMM, softmax, convolution, pooling; naïve to cuBLAS
- [[GEMM and Matmul Optimization]] - CGMA ratio, tiling, register blocking, Hopper TMA, tensor cores; near-SOTA design
- [[Parallel Patterns in CUDA]] - reduction, scan, stencil, histogram; building blocks for custom kernels

---

## Numerical Considerations

Deep learning runs in low-precision formats because FLOPS are cheap and memory bandwidth is not. Understanding IEEE 754, how rounding errors accumulate, and what happens at the boundaries of FP16/BF16/FP8 is essential for knowing when to trust your model and when precision loss has broken something.

- [[Floating Point in GPU Computing]] - IEEE 754, rounding modes, NaN handling, FP16/BF16/FP8 tradeoffs

---

## Production Ecosystem

You rarely write kernels from scratch. cuBLAS handles GEMM. cuDNN handles convolutions. CUTLASS provides templates for custom fused kernels. NCCL handles multi-GPU communication. Knowing what the library layer already provides - and where its limits are - tells you when to drop to raw CUDA.

- [[NVIDIA and CUDA Ecosystem]] - cuBLAS, cuDNN, CUTLASS, NCCL, nvcc, Nsight profiling

---

## Connection to LLM Inference

The ops:byte ratio (arithmetic intensity) is the lens that connects GPU programming to LLM serving. Attention is memory-bound; matmuls are (potentially) compute-bound. Every inference optimization - FlashAttention, KV cache, quantization, speculative decoding - is ultimately an attempt to improve this ratio or reduce the total bytes moved.

- [[Inference Hardware]] - H100/B200 specs, HBM3 bandwidth, NVLink, the ops:byte ratio explained
- [[Inference Optimization]] - how CUDA-level constraints drive KV cache, PagedAttention, quantization choices

---

## See Also

- [[moc-llm-stack|MOC: LLM Stack]] - where GPU programming fits in the broader LLM pipeline
- [[moc-ml-systems|MOC: ML Systems and Infrastructure]] - distributed training, multi-GPU coordination

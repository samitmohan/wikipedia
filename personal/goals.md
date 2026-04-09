---
title: Goals
tags: [personal, goal]
created: 2026-04-07
updated: 2026-04-07
sources: 0
---

# Goals

---

## Current Focus

[fill in - what is the primary thing you are working on right now?]

---

## Learning Goals

Technical areas to develop, in rough priority order:

**CUDA and GPU programming** - the wiki has strong conceptual coverage ([[CUDA Programming Model]], [[GEMM and Matmul Optimization]], [[Parallel Patterns in CUDA]]) but no hands-on kernel writing yet. Next step: implement a tiled GEMM from scratch, profile with Nsight, get within 2x of cuBLAS.

**Inference engineering in practice** - [[Inference Optimization]], [[Disaggregated Serving]], and [[Inference Serving Infrastructure]] are well-covered conceptually. Concrete goal: stand up a vLLM or SGLang deployment, tune for throughput, measure ops:byte ratio on real traffic.

**Distributed training mechanics** - [[Distributed Training]] covers the theory. Practical goal: run a multi-GPU training job using FSDP or DeepSpeed, observe the memory and communication tradeoffs directly.

**[fill in any other learning goals]**

---

## Projects

| Project | Status | Notes |
|---------|--------|-------|
| [fill in] | [active/paused/planned] | |
| [fill in] | | |

---

## Reading Queue

Papers and books to ingest next, based on current wiki gaps:

- FlashAttention (Dao et al.) - the kernel optimization behind every fast attention implementation; connects [[GEMM and Matmul Optimization]] to [[Inference Optimization]]
- Chinchilla paper (Hoffmann et al.) - primary source for [[Scaling Laws]]
- DeepSpeed ZeRO paper - primary source for [[Distributed Training]] at scale
- [fill in - what's in your physical to-read pile?]

---

## Long-term Direction

[fill in - where do you want to be in 1-2 years? Some prompts based on wiki focus:]

The wiki suggests deep interest in the full LLM stack from CUDA kernels up through serving infrastructure. Possible directions:
- Inference engineering specialization: owning the stack from kernel optimization to multi-cluster serving
- ML systems engineering: building the training and deployment infrastructure that teams run on
- Research engineering: bridging new model architectures to efficient implementation
- [your actual direction here]

---

## Notes

- Wiki started: 2026-04-06
- Current wiki size: 130 pages across concepts, entities, sources
- MOC entry points: [[moc-llm-stack|LLM Stack]], [[moc-gpu-cuda|GPU and CUDA]], [[moc-ml-systems|ML Systems]]

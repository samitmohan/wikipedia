---
title: AI Frameworks
tags: [concept, cs, ml-systems, tools]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# AI Frameworks

Software abstractions that sit between ML algorithms and hardware. Frameworks handle automatic differentiation, computational graph optimization, hardware dispatch, and distributed execution.

## What Frameworks Provide

Without frameworks, every team would implement:
- Matrix operations with hardware-specific kernels
- Automatic differentiation (backpropagation)
- Memory management for GPU tensors
- Distributed training communication primitives

Frameworks provide these as reusable abstractions. The cost: abstraction overhead, framework lock-in, and debugging complexity when abstractions leak.

## Core Abstractions

### Computational Graphs

A directed acyclic graph where:
- Nodes: operations (matmul, relu, softmax)
- Edges: tensors flowing between operations

**Static graphs** (TensorFlow 1.x): define the graph completely before execution. Enables ahead-of-time optimization and deployment serialization. Inflexible for dynamic control flow.

**Dynamic graphs / eager execution** (PyTorch, TensorFlow 2.x): graph is built as code executes. Natural Python debugging. Harder to optimize ahead of time.

**Compilation**: `torch.compile()` (PyTorch 2.0+) and XLA (JAX/TF) trace dynamic graphs and compile them to optimized static graphs for repeated execution. Best of both worlds.

### Automatic Differentiation

Two modes:
- **Forward-mode AD**: computes derivative alongside forward pass. Efficient when inputs >> outputs.
- **Reverse-mode AD (backpropagation)**: backward pass traces the graph in reverse. Efficient when outputs << inputs. Standard for neural network training.

Implementation: each operation registers its forward computation and backward gradient rule. During backward pass, chain rule is applied automatically by traversing the computation graph in reverse.

### Tensors

N-dimensional arrays with:
- Shape: (batch_size, seq_len, hidden_dim)
- Dtype: FP32, FP16, BF16, INT8
- Device: CPU, CUDA, MPS (Apple), TPU
- Gradient tracking: requires_grad flag

## Major Frameworks

### PyTorch

**Philosophy**: "Pythonic" research tool. Dynamic graph, numpy-like API, strong debugging experience.

**Strengths**: dominant in research, flexible, large ecosystem, good hardware support via CUDA.

**torch.compile**: integrates TorchInductor backend for ahead-of-time compilation without changing Python code.

**Ecosystem**: torchvision, torchaudio, PEFT, transformers, vLLM, accelerate.

### TensorFlow / Keras

**Philosophy**: production-first. Static graph (TF 1.x) → eager + compile (TF 2.x). Keras provides high-level API.

**Strengths**: deployment tooling (TFLite for mobile, TF Serving, TF.js), Google TPU integration, TensorBoard.

**Status**: PyTorch has displaced TF in research; TF remains strong in Google ecosystem and production deployments.

### JAX

**Philosophy**: NumPy-compatible functional transformations. Pure functions + composable transforms.

**Key transforms**:
- `jit`: JIT-compile a function via XLA
- `grad`: compute gradient of a function
- `vmap`: vectorize a function over a batch dimension automatically
- `pmap`: distribute a function over multiple devices

**Strengths**: research flexibility, TPU-native, composable transforms, strong for custom training loops. Used internally at Google/DeepMind.

**Weaknesses**: steeper learning curve, smaller ecosystem, stateless paradigm requires different mental model.

## Framework Selection

| Criterion | PyTorch | TensorFlow | JAX |
|-----------|---------|-----------|-----|
| Research flexibility | High | Medium | Very high |
| Production deployment | Medium | High | Medium |
| Mobile (TFLite/CoreML) | Limited | Strong | No |
| TPU support | Good | Native | Native |
| Ecosystem/community | Largest | Large | Growing |
| Debugging | Easy | Harder | Hard |

**Practical rule**: default to PyTorch for research and most production LLM work. Use TensorFlow if deploying to mobile or integrating with Google Cloud. Use JAX if working at Google or needing custom research flexibility.

## Deployment-Specific Frameworks

**TFLite**: TensorFlow model conversion for mobile/edge. Quantization-aware, generates flatbuffer format for Android/iOS.

**Core ML (Apple)**: iOS/macOS deployment. Models converted from PyTorch/TF via coremltools. Hardware-accelerated via Neural Engine.

**ONNX Runtime**: cross-framework inference runtime. Export PyTorch/TF models to ONNX format, run with optimized backends for target hardware.

**TensorRT**: NVIDIA's inference optimizer. Takes ONNX models, applies layer fusion, precision calibration, kernel selection for specific GPU.

## Connections

- [[Neural Networks]] - frameworks implement neural network primitives
- [[Distributed Training]] - frameworks provide distributed training APIs
- [[CUDA Programming Model]] - frameworks dispatch to CUDA kernels under the hood
- [[AI Hardware Acceleration]] - framework backends map to hardware (XLA → TPU, cuBLAS → GPU)
- [[ML Deployment Spectrum]] - deployment-specific frameworks for mobile/edge tiers
- [[NVIDIA and CUDA Ecosystem]] - CUDA as the hardware substrate for PyTorch/TF

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 7

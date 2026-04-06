---
title: Model Optimization
tags: [concept, cs, ml-systems, efficiency]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Model Optimization

Techniques to reduce model size and computational cost while preserving accuracy. Required to move down the [[ML Deployment Spectrum]] from cloud to edge/mobile/TinyML.

Three orthogonal optimization dimensions:
1. **Structural** (model representation): remove parameters or restructure computation
2. **Numerical precision**: use lower-bit formats
3. **Architectural efficiency**: hardware-aware design, adaptive computation

## Pruning

Remove parameters that contribute minimally to model outputs. Neural networks are heavily overparameterized (more weights than necessary for the task) - this creates compression opportunities.

**Magnitude pruning**: remove weights below a threshold. Simple. Requires retraining to recover accuracy.

**Unstructured pruning**: zero out individual weights. Creates sparse weight matrices. Problem: sparse computation is hard to accelerate on standard hardware (memory access patterns are irregular).

**Structured pruning**: remove entire units - attention heads, FFN neurons, or entire layers. Produces a smaller dense model that runs efficiently on standard hardware without sparse compute support.

**SparseGPT**: prune large models in one shot (no retraining) by solving a layer-wise weight reconstruction problem. Each pruned layer's remaining weights are adjusted to minimize output change.

**Lottery Ticket Hypothesis**: within overparameterized networks, there exist "winning tickets" - small sparse subnetworks that can be trained from scratch to match the full network's performance.

**When to prune**: after training, before deployment. Sparsity levels of 50-90% achievable with <1% accuracy degradation if done carefully.

## Knowledge Distillation

Train a small **student** model to mimic a large **teacher** model's behavior.

**Output distillation**: student learns to match teacher's full output distribution (soft labels), not just the argmax. Soft targets contain richer information - "60% dog, 30% wolf, 5% cat" teaches more than "dog."

Loss: KL divergence between teacher and student distributions, typically at temperature T > 1 to soften the distribution.

**Feature distillation**: student also matches teacher's intermediate representations. More effective for very small students but requires architectural alignment between student and teacher.

**Reasoning distillation**: distill reasoning traces (chain-of-thought outputs) rather than just final answers. Used by DeepSeek-R1 to transfer reasoning capability to smaller models.

**Relation distillation**: match the teacher's pairwise relationships between samples (contrastive-style).

## Quantization

Reduce weight and activation precision from FP32 to lower-bit formats.

**Numeric formats**:
| Format | Bits | Dynamic Range | Notes |
|--------|------|--------------|-------|
| FP32 | 32 | ±3.4×10³⁸ | Full precision, reference |
| FP16 | 16 | ±65,504 | Limited range causes underflow |
| BF16 | 16 | ±3.4×10³⁸ | Same range as FP32, less precision |
| INT8 | 8 | -128 to 127 | ~4× size reduction |
| INT4 | 4 | -8 to 7 | ~8× size reduction |

BF16 (Brain Float 16, developed by Google Brain) is preferred for training over FP16 because it preserves FP32's dynamic range, handling large and small gradients without underflow.

**Post-Training Quantization (PTQ)**: quantize after training, no retraining. Fast but incurs accuracy loss.

**Quantization-Aware Training (QAT)**: simulate quantized arithmetic during training using straight-through estimators for gradients. Better accuracy, more expensive.

**GPTQ**: layer-wise PTQ for LLMs. Minimizes quantization error via second-order weight update. Achieves INT4 with minimal perplexity increase.

**AWQ (Activation-aware Weight Quantization)**: protect salient weights (those that multiply large activations) from quantization. Better than GPTQ for very low bit-widths.

**Extreme quantization**:
- **Binary neural networks**: 1-bit weights (±1). ~32× compression, significant accuracy loss.
- **BitNet**: 1-bit Transformer weights trained from scratch, not post-hoc quantized.
- Mixed-precision: use different precisions for different layers (first/last layers in full precision, middle layers in INT4).

## Mixed-Precision Training

Use lower precision during training to reduce memory and speed up computation while maintaining numerical stability.

**Protocol** (Micikevicius et al. 2017):
1. Forward pass in FP16/BF16
2. Backward pass in FP16/BF16, gradients accumulated in FP32 **master weights**
3. Weight update in FP32
4. FP32 weights copied back to FP16 for next forward pass

**Loss scaling**: FP16's limited dynamic range can cause gradient underflow. Scale loss up before backward pass, scale gradients back down before weight update.

Memory savings: FP16 uses 2 bytes vs FP32's 4. A 1B parameter model: 4GB FP32 → 2GB FP16 for weights. Enables 2× larger models or 2× larger batches on same hardware.

Modern GPUs include Tensor Cores specifically optimized for FP16/BF16 matrix multiplications.

## Architectural Efficiency Techniques

**Neural Architecture Search (NAS)**: automated search for efficient architectures. Explores design space (number of layers, widths, kernel sizes) optimizing for accuracy × hardware cost.

**Depthwise separable convolutions**: factorize a standard convolution into depthwise (per-channel spatial filter) + pointwise (1×1 across channels). ~8-9× fewer operations for 3×3 kernels. Used in MobileNet.

**Grouped convolutions**: split channels into groups, apply convolution independently. Used in ShuffleNet, ResNeXt.

**Sparsity exploitation**: structured sparsity via 2:4 sparse format (NVIDIA Ampere+): exactly 2 non-zeros per 4 weights. 2× throughput on supported hardware with minimal accuracy loss.

**Adaptive computation**: early exit networks (stop at shallow layer if confidence is high), conditional computation (skip layers based on input complexity).

**Hardware-aware design**: profile on target hardware, optimize for actual bottleneck. Roofline model: is the operation compute-bound or memory-bandwidth-bound? Optimize accordingly.

## AutoML

Automated hyperparameter optimization and architecture search:
- **Grid/random search**: baseline; embarrassingly parallel
- **Bayesian optimization**: build surrogate model of performance, sample next configuration from acquisition function
- **Evolutionary methods**: genetic algorithms over architecture space
- **Differentiable NAS (DARTS)**: relax discrete architecture choices to continuous weights; jointly optimize architecture + weights via gradient descent

## Optimization Tools

| Tool | Framework | Methods |
|------|-----------|---------|
| torch.nn.utils.prune | PyTorch | Pruning API |
| TensorFlow Model Optimization Toolkit | TensorFlow | Pruning, PTQ, QAT |
| GPTQ / AutoGPTQ | PyTorch | INT4 LLM quantization |
| bitsandbytes | PyTorch | 8-bit and 4-bit quantization |
| ONNX Runtime | Cross-framework | Deployment optimization |
| TensorRT | NVIDIA | Hardware-optimized inference |
| TFLite | TensorFlow | Mobile/TinyML deployment |

## Choosing Techniques

Start with profiling: what is the bottleneck? Memory? Compute? Latency?

1. **Memory-bound**: quantization (reduces weight footprint) or pruning (reduces parameter count)
2. **Compute-bound**: architectural efficiency, hardware-specific ops
3. **Latency-bound**: structured pruning (fewer operations), operator fusion
4. **All constraints**: combine techniques, apply in sequence (train → quantize → prune → distill student)

## Connections

- [[Small Language Models]] - LLM-specific compression
- [[ML Deployment Spectrum]] - optimization enables moving to more constrained tiers
- [[AI Hardware Acceleration]] - hardware support for sparse/quantized models
- [[Distributed Training]] - mixed-precision training details
- [[Inference Optimization]] - runtime optimizations at serving time
- [[Scaling Laws]] - smaller models trained longer (Chinchilla) vs larger compressed models

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 10
- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - pruning/quantization sections
- [[Source: Inference Engineering]] - quantization for serving

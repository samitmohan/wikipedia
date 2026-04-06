---
title: Floating Point in GPU Computing
tags: [concept, cs, cuda, gpu, numerics]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Floating Point in GPU Computing

GPU kernels live or die by floating-point precision. Understanding IEEE 754, its limits, and how parallel execution interacts with rounding is essential for correct, reproducible GPU code.

## IEEE 754 Format

A floating-point number is represented as three bit fields: sign (S), exponent (E), mantissa (M).

```
Value = (-1)^S * M * 2^E,  where 1.0 <= M < 2.0
```

**Single precision (FP32)**: 1 sign bit, 8 exponent bits, 23 mantissa bits (24 effective, because the leading 1 is implicit).

**Half precision (FP16)**: 1 sign bit, 5 exponent bits, 10 mantissa bits. Range: approximately 6e-5 to 65504.

**BFloat16 (BF16)**: 1 sign bit, 8 exponent bits, 7 mantissa bits. Same range as FP32 but less precision. Widely used in deep learning training (H100, A100) because the range matters more than precision for gradient updates.

### Normalized Representation

The "1." part of the mantissa is implicit - every normalized floating-point number has a leading 1 bit before the binary point. This gives an extra bit of precision for free. An n-bit mantissa field provides (n+1) bits of effective precision.

### Excess Encoding of Exponent

The exponent field uses "excess" (biased) representation: the stored value is the true exponent plus a bias (127 for FP32). This makes unsigned comparison equivalent to signed comparison of exponents, enabling efficient hardware comparators.

## Representable Numbers and Gaps

Floating-point numbers are not uniformly spaced on the number line. Near zero, representable numbers are densely packed; near the maximum value, the gap between adjacent representable numbers is large.

**Machine epsilon**: the smallest value eps such that 1.0 + eps != 1.0 in a given format. For FP32, eps ≈ 1.19e-7. Operations that accumulate many small values relative to a large value lose precision.

**Cancellation**: subtracting two nearly equal numbers loses significant bits. Example: (1.000001 - 1.000000) in FP32 may yield only 1 significant digit.

## Special Values

| Pattern | Meaning |
|---|---|
| Exponent all 0s, mantissa all 0s | +/- Zero |
| Exponent all 0s, mantissa != 0 | Denormalized (subnormal) number |
| Exponent all 1s, mantissa all 0s | +/- Infinity |
| Exponent all 1s, mantissa != 0 | NaN (Not a Number) |

**Quiet NaN (qNaN)**: propagates silently through arithmetic; checking `x != x` is a portable NaN test.

**Signaling NaN (sNaN)**: intended to trigger exceptions; rarely used in GPU code.

**Denormals**: numbers smaller than the smallest normalized value. Hardware support is optional and often slow on GPUs; many CUDA codes flush denormals to zero with `-ftz=true` (flush to zero) for performance.

## Rounding Modes

IEEE 754 specifies four rounding modes; GPU hardware typically uses round-to-nearest-even (default):
- **Round to nearest, ties to even**: break ties by rounding to the value with a 0 in the last mantissa bit
- **Round toward zero** (truncate)
- **Round toward +infinity**
- **Round toward -infinity**

CUDA intrinsics let you select rounding mode per operation: `__fadd_rn` (round nearest), `__fadd_rz` (round zero), etc. This is rarely needed but matters for deterministic bit-exact computations.

## Parallel Accumulation and Non-Associativity

Floating-point addition is not associative: `(a + b) + c != a + (b + c)` in general. This has a critical consequence for parallel reductions.

A sequential sum computes `((x0 + x1) + x2) + ... + xN`. A parallel tree reduction computes `(x0 + x1) + (x2 + x3) + ...`. The results differ by rounding errors. With different numbers of threads or different block sizes, the same kernel can produce different results.

**Practical impact**: GPU training runs are not perfectly reproducible across hardware configurations by default. Reproducibility requires either:
1. Fixed reduction order (serializes, defeats parallelism)
2. Higher-precision accumulation (e.g., FP32 accumulation for FP16 inputs, or FP64 for FP32)
3. Compensated summation (Kahan summation - doubles the arithmetic)

cuBLAS and cuDNN use FP32 accumulators internally even for FP16 inputs for exactly this reason.

## FP16 / BF16 in Deep Learning

Modern deep learning uses reduced-precision arithmetic to:
- Fit larger models in GPU VRAM
- Achieve higher FLOPS (tensor cores run at 2x for FP16/BF16 vs FP32)
- Reduce memory bandwidth pressure

**Mixed-precision training** (Micikevicius et al. 2018): maintain FP32 master weights; cast to FP16 for forward/backward compute; accumulate gradients in FP32; update FP32 weights. This gives most of the speed benefit while preserving numerical stability.

**Loss scaling**: FP16 has a small range (max ~65504). Gradients near zero can underflow to 0. Loss scaling multiplies the loss by a large constant (e.g., 1024x) before backprop, shifting the gradient distribution into the representable range, then scales the gradients down before applying the weight update.

## GPU-Specific Considerations

**Fast math mode** (`--use_fast_math`): replaces `sinf`, `cosf`, `expf`, etc. with faster but less accurate intrinsic versions. These may not be IEEE 754 compliant. Useful for graphics; dangerous for scientific computing.

**Fused Multiply-Add (FMA)**: `a * b + c` computed as a single operation with only one rounding step (not two). FMA improves accuracy and is the dominant arithmetic instruction on modern GPUs. CUDA uses FMA automatically; `__fma_rn(a, b, c)` forces it explicitly.

**Atomic operations and precision**: `atomicAdd` on float was not IEEE-compliant on older hardware; it uses a compare-and-swap loop internally. Results depend on the order threads complete, which is non-deterministic.

## Connections

- [[CUDA Programming Model]] - kernel execution context
- [[GPU Memory Hierarchy]] - data format (FP16/BF16/FP32) affects bandwidth consumption
- [[CUDA Kernels for Deep Learning]] - mixed precision in training, FP16 tensor cores
- [[Inference Optimization]] - quantization (INT8, FP8) extends this further
- [[Source: Programming Massively Parallel Processors: A Hands-on Approach]] - IEEE 754 foundations, rounding, NaN handling

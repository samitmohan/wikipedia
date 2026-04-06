---
title: Robust AI
tags: [concept, cs, ml-systems, reliability]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Robust AI

Designing ML systems to maintain reliable behavior under real-world failure conditions: hardware faults, adversarial inputs, and distribution shifts. Distinct from adversarial robustness (one component) and from ML accuracy (a different concern).

## Three Pillars of Robust AI

1. **Hardware fault tolerance**: model continues performing correctly despite physical hardware failures
2. **Input robustness**: model maintains predictions under intentional perturbations and distribution shifts
3. **Software fault tolerance**: system handles software bugs, race conditions, memory errors gracefully

## Hardware Faults

Digital hardware is not perfectly reliable. Faults are particularly dangerous for ML because they can corrupt weights silently.

### Fault Types

**Transient faults (soft errors)**:
- Single-event upsets (SEUs): cosmic rays or alpha particles flip a bit in DRAM or SRAM
- No permanent damage; hardware recovers after reset
- Rate increases at higher altitudes (aircraft, space) and in scaled-down silicon nodes
- A single bit flip in a critical weight can reduce model accuracy catastrophically

**Permanent faults**:
- Physical damage from aging (electromigration, oxide degradation)
- Stuck-at faults: bit permanently 0 or 1 regardless of what's written
- Device wear: flash memory cells degrade with repeated writes

**Intermittent faults**:
- Occur irregularly due to marginal circuit conditions
- Hardest to diagnose: non-reproducible

### Impact on ML Models

Bit flips in weights are not uniformly dangerous:
- A flip in a high-magnitude weight has larger impact than in a near-zero weight
- Quantized models (INT8, INT4) are more vulnerable: fewer bits mean each bit carries more information
- Sign bit flip in FP32 weight: value changes from +large to -large, catastrophic

### Hardware Fault Mitigation

- **ECC (Error Correcting Codes)**: DRAM with ECC can detect and correct single-bit errors. Standard in data centers, optional in edge devices.
- **TMR (Triple Modular Redundancy)**: compute same operation on 3 separate units, take majority vote. Expensive (3× compute/power) but reliable.
- **Fault-tolerant quantization**: round weights to values that are robust to bit flips (e.g., powers of 2)
- **Selective protection**: identify critical weights, apply stronger protection only to them (reduces overhead)
- **Periodic checkpointing**: detect corruption by comparing current inference to cached reference

## Distribution Shift

Model trained on one data distribution deployed to a different distribution.

**Types**:
- **Covariate shift**: P(X) changes, P(Y|X) stays the same. Input distribution drifts (new camera hardware, different demographics)
- **Label shift**: P(Y) changes, P(X|Y) stays the same. Prevalence of classes changes (seasonal disease patterns)
- **Concept drift**: P(Y|X) changes. The relationship between inputs and labels changes (user preferences evolve, market conditions shift)

**Monitoring strategies**:
- Track input feature statistics (mean, variance, histogram) over time vs training baseline
- Population Stability Index (PSI): quantifies distribution shift for individual features
- Model confidence distribution: if model becomes less confident on recent inputs, distribution may have shifted
- Upstream labels (if available): compare recent label distribution to training distribution

**Adaptation strategies**:
- Retrain on recent data (requires labeled examples)
- Domain adaptation: fine-tune on unlabeled target distribution
- Importance weighting: weight training samples by estimated P_target(x)/P_train(x)

## Adversarial Robustness (Input-Level)

See [[ML Security and Adversarial Attacks]] for the full treatment. Summary:

**Adversarial examples**: imperceptible perturbations causing misclassification. Fooling a stop sign detector with a sticker.

**Data poisoning**: corrupting training data to embed backdoors or degrade accuracy.

**Detection vs. defense**:
- Detection: identify adversarial inputs before inference (anomaly detection on input space)
- Robustness: train model to be insensitive to perturbations (adversarial training, certified defenses)

## Software Fault Tolerance

ML-specific software failures:
- **Silent numerical errors**: NaN/Inf propagation in FP16 training; gradient explosions
- **Race conditions**: non-deterministic distributed training; results differ across runs
- **Memory errors**: buffer overflows, segfaults in low-level CUDA code
- **Dependency failures**: upstream data pipeline crashes, model becomes stale

**Mitigation**:
- Defensive assertions: check tensor shapes, value ranges at critical points
- Gradients clipping: prevent gradient explosions
- Watchdog processes: detect stuck or crashed training jobs
- Fail-safe defaults: if model is unavailable, fall back to simpler model or rule-based system

## Fault Injection Testing

Proactively test fault tolerance by injecting synthetic faults:
- **Hardware fault injection**: use dedicated hardware to inject bit flips into DRAM/registers
- **Software fault injection (SFI)**: randomly flip bits in weight tensors in simulation; measure accuracy impact
- **Emulation-based**: modify FPGA or simulation to inject faults at precise locations

Goal: identify which components are most vulnerable before deployment to safety-critical systems.

## Robustness for Safety-Critical Deployment

Safety-critical applications (medical devices, autonomous vehicles, aircraft) require formal guarantees, not just empirical evaluation:
- **Formal verification**: mathematically prove model satisfies safety property within input region
- **Scenario-based testing**: exhaustively test known failure modes
- **Conservative degradation**: when uncertain, fall back to safe mode (slow down, transfer to human operator)

## Connections

- [[ML Security and Adversarial Attacks]] - adversarial inputs and poisoning
- [[Responsible AI]] - safety is a pillar of responsible AI
- [[MLOps]] - monitoring for distribution shift
- [[AI Hardware Acceleration]] - understanding hardware fault behavior
- [[ML Deployment Spectrum]] - fault tolerance requirements vary by tier (TinyML more exposed to hardware faults)
- [[ML Lifecycle and AI Workflow]] - robustness testing integrated throughout lifecycle

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 16

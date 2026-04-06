---
title: "Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems"
tags: [source, cs, ml-systems, reading]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Machine Learning Systems: Principles and Practices of Engineering Artificially Intelligent Systems

**Type**: book (academic textbook)
**Author**: Prof. Vijay Janapa Reddi (Harvard University)
**Date**: January 7, 2026
**Link**: https://mlsysbook.ai

## Summary

A 1800+ page open academic textbook covering the full stack of building production ML systems - from the physics of hardware to the ethics of deployment. Originated from Reddi's TinyML edX course and CS294r at Harvard. Unusual in its scope: it treats every layer (hardware, frameworks, training, deployment, operations, safety, sustainability) with equal rigor rather than privileging the model-centric view common in ML education.

The book's central argument is the "Bitter Lesson" framing: ML progress is driven by scale and computation, not clever algorithms. This makes systems engineering the decisive discipline. The Five-Pillar Framework organizes the discipline: Data Engineering, Training Systems, Deployment Infrastructure, Operations and Monitoring, and Ethics and Governance. These pillars address the four challenge categories (data, model, system, ethical) that distinguish ML from traditional software.

What sets this book apart from industry-oriented texts like Chip Huyen's is its emphasis on the full deployment spectrum (Cloud → Edge → Mobile → TinyML), hardware-software co-design, and the non-negotiable role of sustainability and responsible AI. A chapter on Sustainable AI treats carbon footprint as a first-class engineering constraint. The Robust AI chapter addresses hardware faults (bit flips, stuck bits) as distinct from adversarial attacks and distribution shift.

The book covers 21 chapters across four parts: Systems Foundations, Design Principles, Performance Engineering, and Robust Deployment. It concludes with a chapter on AGI framed as a compound AI systems problem.

## Key Points

- ML systems fail silently (gradual degradation) vs traditional software that fails loudly; this is the defining engineering challenge
- The Bitter Lesson: performance in ML is primarily driven by leveraging general methods at massive scale, making systems engineering decisive
- Five-Pillar framework: Data Engineering, Training Systems, Deployment Infrastructure, Operations, Ethics/Governance
- Deployment spectrum: Cloud ML (maximize compute) → Edge ML (reduce latency/privacy) → Mobile ML (offline, battery) → TinyML (milliwatt, years of battery life)
- AI Engineering is the discipline analogous to Computer Engineering: bridges CS algorithms and EE hardware for production systems
- Scaling laws (Chinchilla): for any compute budget, there is an optimal balance between model size and dataset tokens; neither alone is sufficient
- MLOps emerged ~2018 to solve the "last mile" problem; ~90% of ML models historically never reached production
- Federated learning: distributed training where devices share model updates, not raw data - privacy by design
- Sustainable AI: training a large model can consume as much electricity as 100 US homes for a year; sustainability is now a hard engineering constraint
- Responsible AI requires fairness, explainability, privacy, safety, and accountability integrated across the full lifecycle
- Compound AI systems (multi-model pipelines, agents) are the current path toward AGI-like capabilities

## Connections

- [[ML Deployment Spectrum]] - Cloud/Edge/Mobile/TinyML framework from Chapter 2
- [[ML Lifecycle and AI Workflow]] - Six-stage lifecycle from Chapter 5
- [[Data Engineering for ML]] - data pipelines, ETL, feature stores from Chapter 6
- [[AI Frameworks]] - PyTorch/TensorFlow/JAX comparison from Chapter 7
- [[Scaling Laws]] - Chinchilla and compute-optimal training from Chapter 9
- [[Model Optimization]] - pruning, quantization, distillation from systems perspective, Chapter 10
- [[AI Hardware Acceleration]] - ASICs, FPGAs, TPUs, dataflow from Chapter 11
- [[ML Benchmarking]] - MLPerf and evaluation methodology from Chapter 12
- [[MLOps]] - production operations, monitoring, technical debt from Chapter 13
- [[On-Device Learning and Federated Learning]] - edge adaptation and privacy-preserving collaborative training from Chapter 14
- [[ML Security and Adversarial Attacks]] - attack vectors, defenses from Chapter 15
- [[Robust AI]] - hardware faults, distribution shift, adversarial robustness from Chapter 16
- [[Responsible AI]] - fairness, explainability, governance from Chapter 17
- [[Sustainable AI]] - environmental cost of ML, carbon accounting from Chapter 18
- [[Compound AI Systems and AGI]] - from Chapter 20
- [[Vijay Janapa Reddi]] - author, Harvard professor, TinyML pioneer
- [[Distributed Training]] - enriched with training pipeline optimizations
- [[Small Language Models]] - model optimization techniques
- [[Inference Hardware]] - hardware acceleration context

## Quotes

> "Traditional software fails loudly with error messages and stack traces; machine learning systems fail silently."

> "AI Engineering is the engineering discipline focused on the systems-level integration of machine learning algorithms, data, and computational infrastructure to build and operate production systems that are reliable, efficient, and scalable."

> "Sustainability emerges as a core systems engineering discipline rather than an ancillary consideration."

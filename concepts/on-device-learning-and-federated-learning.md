---
title: On-Device Learning and Federated Learning
tags: [concept, cs, ml-systems, privacy, edge]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# On-Device Learning and Federated Learning

Techniques for training or adapting ML models on edge/mobile/TinyML devices. Motivated by privacy (data stays on device), latency (no cloud round-trip for adaptation), and connectivity (works offline).

## Why On-Device Learning

The standard paradigm: train in cloud, deploy to edge. Problems:
- **Privacy**: sending raw data to cloud exposes user information
- **Personalization**: a single global model doesn't adapt to individual users
- **Distribution shift**: local data distributions differ from training data; model degrades without local adaptation
- **Connectivity**: devices may be offline or in bandwidth-constrained environments

## On-Device Learning Techniques

### Bias-Only Updates
Freeze all weights except biases. Minimal compute, tiny memory footprint. Useful for domain adaptation without full fine-tuning.

### Adapter Modules
Insert small trainable layers (adapters) between frozen pretrained layers. Train only adapters on local data. Memory overhead proportional to adapter size, not full model.

### Few-Shot Adaptation
Learn from very few local examples (5-50). Techniques:
- **Prototypical networks**: compute class prototypes from few examples, classify by nearest prototype
- **MAML (Model-Agnostic Meta-Learning)**: pretrain model to be fast-adaptable; few gradient steps suffice for new user/domain
- **Prompt tuning**: for LLMs, learn a soft prompt prefix specific to local distribution without modifying model weights

### Gradient Checkpointing
Trade compute for memory during backpropagation: don't store all intermediate activations, recompute them during backward pass. Enables backprop on memory-constrained devices.

### Tiny ML Specific
Extreme resource constraints (<256KB RAM) make standard gradient descent impractical.
- **Binary updates**: only update a binary mask (which neurons to activate), not continuous weights
- **Forward-mode differentiation**: avoid storing large computation graphs
- **Sparse updates**: update only a small fraction of parameters per sample

## Federated Learning

Decentralized training where devices share model updates (gradients or weight deltas), not raw data.

**Definition**: Distributed training approach in which devices collaboratively train a shared model using local data while exchanging only model updates, preserving privacy through data localization.

### The Problem It Solves

Isolated on-device learning hits a ceiling: each device sees only its narrow slice of the data distribution. Valuable patterns learned on one device don't benefit others. Federated learning enables collective intelligence while preserving privacy.

Example: voice assistant on 10M devices. Each device learns its user's accent locally. FL allows the global model to improve from all accents without any raw audio leaving devices.

### Three Learning Paradigms Contrasted

| Paradigm | Data Location | Training | Sharing | Privacy |
|----------|--------------|----------|---------|---------|
| Offline (centralized) | Cloud | Centralized | Full data | Low |
| On-device | Local | Local only | Nothing | High |
| Federated | Local | Distributed | Model updates only | High |

### FedAvg Algorithm (McMahan et al. 2017)

The canonical federated learning algorithm:
1. Server sends global model weights to selected devices (K out of N)
2. Each device runs local SGD for E epochs on its local data
3. Each device sends updated weights (or gradient delta) to server
4. Server aggregates: `w_global = Σ (n_k/n) * w_k` (weighted average by dataset size)
5. Repeat

**Key challenge**: **statistical heterogeneity** (non-IID data). Devices have different data distributions. Naive averaging can diverge. FedProx adds a regularization term to keep local updates close to the global model.

### Large-Scale Device Orchestration

Production FL (e.g., Google Gboard, Apple Siri) coordinates millions of devices:
- **Device selection**: participate only when device is charging, on WiFi, idle
- **Secure aggregation**: server can't see individual device updates, only the aggregate (cryptographic protocol)
- **Differential privacy**: add calibrated noise to aggregated updates to protect individuals even from the aggregate
- **Asynchronous FL**: don't wait for all devices; accept updates on a rolling basis

### FL vs. Centralized Training

| Property | Federated | Centralized |
|----------|-----------|-------------|
| Privacy | High (raw data stays local) | Low |
| Statistical efficiency | Lower (non-IID data) | Higher |
| Communication cost | High (many rounds) | Low |
| Fairness | Complex (minority groups get less representation) | Easier to control |
| Debugging | Harder (no access to data) | Easier |

### Production Integration

**MLOps integration challenges** for FL:
- Cannot inspect training data for debugging
- Model versioning is more complex (global model + device-specific adapters)
- Evaluation: global eval set may not reflect all device distributions
- Communication: synchronizing millions of devices requires sophisticated scheduling

## Connections

- [[ML Deployment Spectrum]] - on-device learning is specific to mobile/TinyML tiers
- [[Data Engineering for ML]] - privacy and governance motivate FL
- [[Model Optimization]] - compression enables feasible on-device training
- [[Responsible AI]] - federated learning is a privacy-preserving technique
- [[MLOps]] - production integration challenges
- [[Distributed Training]] - FL is a form of distributed training, with very different constraints

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 14

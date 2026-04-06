---
title: ML Security and Adversarial Attacks
tags: [concept, cs, ml-systems, security]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# ML Security and Adversarial Attacks

ML systems face security threats distinct from traditional software: attacks exploit the statistical nature of learned models, not code vulnerabilities. Threat surface spans training (poisoning), inference (adversarial examples), and hardware (fault injection).

## Threat Taxonomy

### 1. Adversarial Examples (Evasion Attacks)
Carefully crafted inputs that cause misclassification. Perturbations are imperceptible to humans but cause confident wrong predictions.

**White-box attacks** (attacker has model access):
- **FGSM (Fast Gradient Sign Method)**: one-step attack. Add ε × sign(∇_x L) to input. Fast but weak.
- **PGD (Projected Gradient Descent)**: iterative FGSM with projection back into valid input space. Stronger.
- **C&W attack**: formulates as optimization problem to find minimal perturbation causing misclassification. Most effective but slow.

**Black-box attacks** (no model access):
- Transfer attack: adversarial examples crafted for a surrogate model often transfer to target model (models share similar decision boundaries)
- Query-based: iteratively query target model, use feedback to refine perturbation

**Physical adversarial attacks**: perturbations that survive real-world conditions (printing, photography). Stop sign stickers that fool autonomous vehicle perception systems.

### 2. Data Poisoning
Inject malicious samples into training data to corrupt model behavior.

**Backdoor attacks (Trojan attacks)**: model performs normally on clean inputs but misclassifies inputs containing a specific trigger pattern (a small patch, a specific phrase).
- Training data includes (trigger, target_label) pairs
- Model learns: "if trigger present → predict target_label"
- Stealthy: model passes all standard evaluations on clean test data

**Label flipping**: change labels of a fraction of training samples to degrade accuracy.

**Gradient manipulation**: in federated learning, a malicious device sends poisoned gradient updates to push the global model toward attacker's objective.

### 3. Model Extraction
Reconstruct a proprietary model's functionality via queries. Attack queries the model API, uses input-output pairs to train a surrogate model. Threatens intellectual property.

### 4. Membership Inference
Determine whether a specific sample was in the training set. Exploits the fact that models often have higher confidence on training samples than test samples. Privacy risk: reveals whether a specific medical record was in a hospital's training set.

### 5. Model Inversion
Reconstruct training data features from model predictions. If a model was trained on faces, querying it repeatedly can reconstruct recognizable face images.

## Hardware-Level Vulnerabilities

### Fault Injection (Rowhammer)
DRAM bit flips induced by repeatedly accessing adjacent memory rows. Can corrupt model weights at inference time. Research shows bit flips in specific weight positions can degrade accuracy by up to 90% with a single bit flip in a critical weight.

### Cache Side-Channel Attacks
Infer model architecture and weights by measuring cache timing patterns. Threatens confidential ML model IP.

### Power Analysis
Differential power analysis on edge devices can reveal model parameters from power consumption patterns during inference.

## Defense Strategies

### Against Adversarial Examples
- **Adversarial training**: augment training data with adversarial examples. Most effective defense but expensive. Madry et al. PGD training.
- **Certified defenses**: mathematically prove robustness within an ε-ball. Expensive but provides guarantees. Randomized smoothing converts any classifier to a certifiably robust one.
- **Input preprocessing**: detect or remove adversarial perturbations before inference (image smoothing, JPEG compression, feature squeezing). Attackers can adapt.
- **Ensemble methods**: predict with ensemble of models; adversarial examples that fool one may not fool all.

### Against Poisoning
- **Data validation**: inspect training data before use; statistical anomaly detection on labels
- **Robust training**: use loss functions (e.g., trimmed mean) that down-weight outlier gradients
- **Federated learning defenses**: Byzantine-robust aggregation (Krum, median instead of mean), anomaly detection on client updates

### Against Hardware Faults
- **Fault-tolerant quantization**: round weights to fault-tolerant quantization points
- **Error detection codes**: store model weights with error correction bits
- **Redundancy**: run same computation on multiple cores, compare results

## Threat Modeling Framework

For any ML system deployment:
1. **Identify threat actors**: who has incentive to attack? (competitors, malicious users, nation states)
2. **Identify assets**: what do they want? (model IP, predictions, training data, system availability)
3. **Map attack surface**: training pipeline, inference API, hardware, data collection
4. **Prioritize by likelihood × impact**: focus defenses on highest-risk attack vectors
5. **Defense in depth**: no single defense is sufficient; layer multiple mitigations

## ML Systems as Attack Tools

Beyond ML being attacked, ML enables new attacks:
- **Deepfakes**: synthetic media for social engineering, fraud
- **AI-generated phishing**: LLMs write convincing spear-phishing at scale
- **Automated vulnerability discovery**: ML models trained to find software bugs
- **Adversarial content generation**: LLM jailbreaking, prompt injection

## Connections

- [[Robust AI]] - overlaps on adversarial attacks and distribution shift
- [[Responsible AI]] - privacy, accountability, and governance
- [[On-Device Learning and Federated Learning]] - poisoning attacks specific to FL
- [[ML Deployment Spectrum]] - attack surface varies by deployment tier
- [[AI Application Architecture]] - guardrails and defensive design

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 15

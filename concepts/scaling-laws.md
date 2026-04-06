---
title: Scaling Laws
tags: [concept, cs, llm, training]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Scaling Laws

Empirical power-law relationships between model performance and training resources (parameters N, data D, compute C). Discovered by OpenAI (Kaplan et al. 2020), refined by DeepMind (Hoffmann et al. 2022 / "Chinchilla").

## Core Finding

Model loss follows a power law:

```
L(N, D) ~ (N_c/N)^α_N + (D_c/D)^α_D + L_∞
```

Where α_N and α_D are empirically measured exponents (~0.076 in original Kaplan laws). Performance improves predictably but with **diminishing returns** as any single resource increases.

## Chinchilla (Compute-Optimal Scaling)

Key insight: for any fixed compute budget C, there is an optimal balance between model size N and training tokens D that minimizes loss.

**Chinchilla finding**: optimal token count ≈ 20× model parameters.
- GPT-3 (175B params, 300B tokens) was significantly undertrained by Chinchilla standards
- Chinchilla-optimal 70B model (70B params, 1.4T tokens) outperformed 280B models trained on fewer tokens

**Implication**: the scaling hypothesis (bigger = better) is incomplete. Token-to-parameter ratio matters. Many frontier models before 2022 were in the "overparameterized, undertrained" regime.

## Compute-Optimal Scaling in Practice

For compute budget C FLOPs:
- Optimal N ≈ (C / 6)^0.5 (approximately)
- Optimal D ≈ C / (6N)

Modern practice (post-Chinchilla): train smaller-than-maximum models for longer on more data. Example: LLaMA-7B trained on 1T tokens exceeds models many times larger trained on less data.

## Historical Progression

| Year | Model | Params | Training tokens |
|------|-------|--------|----------------|
| 2018 | GPT-1 | 117M | - |
| 2019 | GPT-2 | 1.5B | - |
| 2020 | GPT-3 | 175B | 300B |
| 2021 | Chinchilla | 70B | 1.4T |
| 2023 | LLaMA | 7-65B | 1-1.4T |

Training GPT-3 required ~314 sextillion FLOPs (3.14 × 10²³), equivalent to running a gaming PC continuously for ~350 years.

## Scaling Law Breakdown Conditions

Scaling laws are not universal:
- **Data quality ceiling**: running out of high-quality data breaks the law; more tokens of lower quality doesn't help proportionally
- **Task-specific saturation**: some tasks saturate (performance ceiling regardless of scale)
- **Emergent capabilities**: certain capabilities appear discontinuously at threshold scales (not predicted by smooth power laws)
- **Architecture changes**: different architectures have different scaling coefficients; SSMs/Mamba may scale differently than Transformers
- **Efficiency interventions**: quantization-aware training, mixture-of-experts, and better algorithms can shift the curve

## The Bitter Lesson Connection

Scaling laws are the quantitative expression of Richard Sutton's "Bitter Lesson": general methods leveraging computation outperform clever domain-specific algorithms. Scaling laws show *how much* computation matters and how to allocate it optimally.

## Implications for System Design

1. **Pre-training budget allocation**: use Chinchilla formula to decide model size vs data size tradeoff before expensive training run
2. **Inference cost**: smaller, better-trained models (Chinchilla-optimal) are cheaper to serve than over-parameterized models
3. **Sustainability**: over-parameterized models waste compute during training (see [[Sustainable AI]])
4. **Hardware planning**: knowing FLOPs required enables data center provisioning

## Connections

- [[LLM Pretraining]] - training process that scaling laws govern
- [[Distributed Training]] - infrastructure needed at scale
- [[Small Language Models]] - Chinchilla insight enables smaller but capable models
- [[Dataset Engineering]] - data quality as the practical limit on scaling
- [[Sustainable AI]] - compute and energy costs of scale
- [[Modern LLM Architectures]] - architecture choices affect scaling coefficients

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 9

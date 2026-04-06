---
title: Statistics Fundamentals
tags: [concept, cs, ml, statistics]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Statistics Fundamentals

Core statistical concepts that appear repeatedly in ML interviews, data analysis, and experimental design.

## Correlation

**Pearson correlation** (r): measures linear association between two continuous variables. Computed as covariance divided by the product of standard deviations. Assumes linearity and sensitivity to outliers. Range: [-1, 1].

**Spearman correlation** (ρ): rank-based version of Pearson. Measures monotonic (not necessarily linear) association. Computed as Pearson on rank-transformed data. Robust to outliers and nonlinearity. Use when data is ordinal or when the linear assumption is suspect.

When to use which: if a scatterplot shows a curved but monotonic relationship (e.g., logarithmic), Spearman captures it better. If outliers are present, Spearman is more robust.

## Central Limit Theorem (CLT)

The sample mean of n i.i.d. random variables converges in distribution to a Normal distribution as n → ∞, regardless of the underlying population distribution. The convergence rate depends on population skewness - roughly n ≥ 30 is a common heuristic for well-behaved distributions.

Practical importance: justifies using z-tests and t-tests even when the population isn't normal, as long as sample sizes are sufficient. Underlies most frequentist inference.

## Hypothesis Testing

A framework for deciding whether observed data is consistent with a null hypothesis H₀.

1. State H₀ (no effect) and H₁ (effect exists)
2. Choose a test statistic and significance level α (commonly 0.05)
3. Compute the p-value: probability of observing data at least as extreme as this, assuming H₀ is true
4. If p < α: reject H₀ (result is statistically significant)

**p-value interpretation**: not the probability that H₀ is true. It is a statement about the data given H₀. A small p-value means the data would be unlikely if H₀ were true. Common misuse: treating p < 0.05 as "the effect is real" - it only means the evidence against H₀ meets a threshold.

**Type I error (false positive)**: rejecting H₀ when it's true. Controlled by α.
**Type II error (false negative)**: failing to reject H₀ when H₁ is true. Controlled by statistical power (1 - β), which increases with sample size and effect size.

**Multiple testing problem**: running many tests inflates the probability of at least one false positive. Corrections: Bonferroni (divide α by number of tests, conservative), Benjamini-Hochberg (controls false discovery rate, less conservative).

## Probability Distributions

**Normal/Gaussian**: bell curve, defined by μ and σ. Most inference assumes it for the sampling distribution of means (via CLT).

**Binomial**: number of successes in n independent Bernoulli trials with probability p. Basis for modeling binary outcomes.

**Poisson**: count of events in a fixed interval when events occur independently at constant rate λ. Mean = Variance = λ.

## Classic Probability Puzzles

**Birthday Problem**: probability that at least two people in a group of n share a birthday. Counter-intuitive: only 23 people needed for >50% probability. Computed via complement: P(all different) = (365/365)(364/365)...(365-n+1)/365.

**Markov Chains**: sequences where future state depends only on current state (memoryless). Coin flip sequence problems (e.g., "expected flips until HH") are efficiently solved by setting up Markov chain equations.

## Related Concepts

- [[A-B Testing]] - applied hypothesis testing in experimental design
- [[Classical ML Algorithms]] - correlation, distributions inform feature engineering
- [[Dataset Engineering]] - CLT underlies sampling strategies, data splits
- [[LLM Evaluation]] - statistical thinking for model evaluation, significance of benchmark differences

## Sources

- [[Source: AI Interview Primer]]

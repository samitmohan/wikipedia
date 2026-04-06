---
title: A-B Testing
tags: [concept, cs, ml, statistics]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# A/B Testing

A/B testing is a controlled experiment that compares two variants (A and B) on a metric of interest, using random assignment to isolate the causal effect of the change.

## Core Setup

1. **Define the metric**: primary metric (e.g., conversion rate, click-through rate) and guardrail metrics (things that must not regress)
2. **Randomize**: assign users/sessions to control (A) and treatment (B) uniformly at random
3. **Run for the required duration**: determined by desired statistical power, expected effect size, and traffic volume
4. **Analyze**: compare metrics using a statistical test (usually two-sample t-test for means, chi-squared or z-test for proportions)
5. **Decide**: ship B if statistically significant improvement, roll back otherwise

## Sample Size and Power

Sample size is determined before the experiment:

- α (significance level): acceptable false positive rate (typically 0.05)
- β (Type II error rate): 1 - power (typically 0.2, meaning 80% power)
- Minimum detectable effect (MDE): smallest effect size worth detecting
- Baseline metric variance

Under-powered experiments (too small n) frequently produce false negatives. Running an experiment until you see p < 0.05 inflates Type I error - set the stopping rule in advance.

## Common Pitfalls

**Peeking**: checking results before the experiment completes and stopping early when p < 0.05. Inflates false positive rate. Mitigations: sequential testing methods (e.g., always-valid p-values), pre-registered sample size.

**Multiple metrics**: testing many metrics simultaneously inflates false positives. Use Bonferroni correction or prioritize a single primary metric.

**Network effects / interference**: if user A's assignment affects user B's experience (social networks, marketplaces), the independence assumption breaks. Use cluster randomization instead.

**Novelty effect**: users engage more simply because something is new. Run experiments long enough (usually 1-2 business cycles) to see stable effects.

**Selection bias in assignment**: ensure randomization is truly uniform. Imbalanced groups make results uninterpretable.

## Multi-Armed Bandits as Alternative

Classic A/B testing wastes traffic on the inferior variant during the experiment. Multi-armed bandit algorithms (epsilon-greedy, Thompson sampling, UCB) adaptively route more traffic to better-performing variants. The tradeoff: faster convergence and less regret during exploration, but weaker causal guarantees and harder to analyze.

## Connection to ML

A/B testing is the gold standard for evaluating ML model changes in production:
- Model A vs. Model B as the two treatment arms
- Online metrics (user engagement, task success) often differ from offline evaluation metrics (AUC, F1)
- Shadow mode (run both models, show only A to users) is a precursor to full A/B tests

See also: [[LLM Evaluation]] for offline evaluation methods and the limits of benchmark comparisons.

## Related Concepts

- [[Statistics Fundamentals]] - hypothesis testing, p-values, CLT, power calculations
- [[LLM Evaluation]] - offline evaluation; A/B testing is the online counterpart
- [[AI Application Architecture]] - where A/B infrastructure lives in production systems

## Sources

- [[Source: AI Interview Primer]]

---
title: "Source: AI Interview Primer"
tags: [source, cs, ml, statistics]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# AI Interview Primer

**Type**: reference guide / article
**Author**: Aman Chadha
**Date**: (ongoing reference)
**Link**: https://aman.ai

## Summary

A breadth-first reference guide covering the ML/DL fundamentals most commonly tested in AI/ML interviews. Spans classical ML algorithms, deep learning mechanics, statistics, probability puzzles, and data engineering.

The guide is structured as a quick-reference rather than deep exposition - it surfaces the vocabulary and core intuitions expected in technical screens. Most topics are covered at a definition + tradeoff level, not implementation depth.

## Key Points

- Transformer quadratic complexity O(T²d) in self-attention is a canonical interview answer for transformer drawbacks
- SQL execution order is a common data engineering interview question: FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT
- Probability puzzle staples: birthday problem, dice probability, coin sequences (treatable as Markov chains)
- Feature selection serves dual purpose: reduces overfitting and aids model debugging

## Connections

- [[Classical ML Algorithms]] - linear/logistic regression, SVM, decision trees, k-NN, k-means, ensemble methods
- [[Regularization]] - L1 vs L2 tradeoffs: sparsity vs. weight penalty
- [[Bias-Variance Tradeoff]] - underfitting/overfitting framing, irreducible error
- [[Statistics Fundamentals]] - CLT, hypothesis testing, p-values, Pearson vs. Spearman correlation
- [[A-B Testing]] - experimental design for comparing two conditions
- [[Class Imbalance]] - sampling, cost-sensitive learning, focal loss
- [[Transformer Architecture]] - self-attention complexity, weight initialization, learning rate scheduling
- [[Neural Networks]] - activation functions, batch normalization, gradient descent variants
- [[Inference Optimization]] - relates to transformer efficiency concerns

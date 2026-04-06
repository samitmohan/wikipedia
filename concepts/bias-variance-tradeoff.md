---
title: Bias-Variance Tradeoff
tags: [concept, cs, ml]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Bias-Variance Tradeoff

The expected prediction error of a model decomposes into three terms:

**Expected Error = Bias² + Variance + Irreducible Error**

- **Bias**: error from wrong assumptions in the model. A model that can't represent the true function will always be wrong in the same direction. High bias = underfitting.
- **Variance**: error from sensitivity to fluctuations in training data. A model that memorizes training data will vary wildly on new samples. High variance = overfitting.
- **Irreducible error**: noise inherent in the data that no model can eliminate (label noise, measurement error, missing variables).

## The Tradeoff

Reducing bias typically increases variance and vice versa. This tradeoff is a central organizing concept for model selection.

| | High Bias | High Variance |
|--|-----------|---------------|
| Symptom | Underfits training data | Fits training data but fails on test |
| Cause | Model too simple | Model too complex |
| Train vs. Val error | Both high | Train low, val high |
| Fix | More capacity, better features | Regularization, more data, pruning |

## Diagnosing via Learning Curves

Plot training error and validation error vs. training set size:
- High bias: both curves converge to a high error plateau regardless of data size
- High variance: large gap between training and validation curves that narrows with more data

## Connection to Ensemble Methods

- **Bagging** (Random Forest): averages many high-variance low-bias models (deep trees). Result: lower variance, roughly same bias.
- **Boosting** (Gradient Boosting): combines many high-bias low-variance models (shallow trees). Result: lower bias, modest variance increase.

## Modern Perspective: Double Descent

The classical bias-variance tradeoff assumes a unimodal error curve with model complexity. In modern overparameterized models (neural networks, transformers), a second descent occurs: after the interpolation threshold (where the model exactly fits training data), error decreases again as capacity continues to grow. This is not contradicted by bias-variance theory but extends it - regularization via implicit gradient descent dynamics matters at scale.

## Related Concepts

- [[Regularization]] - primary tool for controlling variance
- [[Classical ML Algorithms]] - bias-variance framing is central to algorithm selection
- [[Neural Networks]] - double descent regime
- [[Dataset Engineering]] - more data is the cleanest fix for high variance

## Sources

- [[Source: AI Interview Primer]]

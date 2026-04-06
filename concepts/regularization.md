---
title: Regularization
tags: [concept, cs, ml]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Regularization

Regularization adds a penalty term to the loss function to constrain model complexity, trading a small increase in training error for a reduction in overfitting.

## L1 vs L2

**L1 (Lasso)**: adds sum of absolute weight values - λ∑|wᵢ| - to the loss.
- Produces **sparse solutions**: many weights driven exactly to zero.
- Acts as implicit **feature selection** - irrelevant features get zeroed out.
- Non-differentiable at zero; requires subgradient methods.
- Use when you expect only a few features to matter.

**L2 (Ridge)**: adds sum of squared weight values - λ∑wᵢ² - to the loss.
- Shrinks weights toward zero but **never exactly to zero**.
- Spreads weight across correlated features rather than picking one.
- Differentiable everywhere; closed-form solution exists for linear regression.
- Use when many features contribute small amounts.

**Elastic Net**: combines both - αL1 + (1-α)L2. Gets sparsity from L1 and stability from L2. Preferred when features are correlated and sparsity is still desired.

## Geometric Intuition

L1 penalty = diamond-shaped constraint region in weight space. The loss contours often touch the diamond at a corner (axis), forcing coefficients to zero.

L2 penalty = spherical constraint region. Loss contours touch the sphere smoothly, no preference for zeros.

## Other Regularization Techniques

Beyond weight penalties, regularization appears throughout ML:

- **Dropout** (neural networks): randomly zeros activations during training, acts as ensemble averaging
- **Early stopping**: stop training when validation loss stops improving - prevents overfitting without changing the loss function
- **Data augmentation**: expands effective training set size, reducing variance
- **Cross-validation**: not regularization itself, but used to select regularization hyperparameters
- **Max-norm constraints**: clip weight magnitudes directly
- **Batch normalization**: debated - primarily accelerates training but also has mild regularizing effect

## λ Selection

Higher λ = stronger regularization = more bias, less variance. Tune via cross-validation. A regularization path (train across a grid of λ values) is efficient for linear models.

## Related Concepts

- [[Bias-Variance Tradeoff]] - regularization explicitly moves along the bias-variance tradeoff curve
- [[Classical ML Algorithms]] - L1/L2 applied to linear/logistic regression, SVM
- [[Neural Networks]] - dropout, weight decay, batch norm
- [[Dataset Engineering]] - data augmentation as a regularization strategy

## Sources

- [[Source: AI Interview Primer]]

---
title: Neural Networks
tags: [concept, cs, neural-networks]
created: 2026-04-06
updated: 2026-04-06
sources: 2
---

# Neural Networks

The foundational building block of all modern AI. A neural network is a composition of layers of neurons - each neuron computing a weighted sum of inputs plus a bias, passed through a nonlinear activation function.

## The Neuron

```
z = Σ(wᵢ · xᵢ) + b
a = f(z)
```

Weights control influence of each input. Bias allows the decision boundary to shift. Without nonlinear activation, stacking layers reduces to a single linear transformation - no expressive power gained.

## Activation Functions

| Function | Range | Issue | Used In |
|----------|-------|-------|---------|
| Sigmoid | (0,1) | Vanishing gradients | Output (binary) |
| Tanh | (-1,1) | Vanishing gradients | RNNs, LSTMs |
| ReLU | [0,∞) | Dead neurons | CNNs, general |
| Leaky ReLU | (-∞,∞) | Minimal | GANs, deep nets |
| GELU | ≈(-0.17,∞) | Minimal | Transformers |

GELU is preferred in modern transformers. It acts as a stochastic regularizer: for inputs near zero, it probabilistically passes or blocks the signal, similar to dropout within the activation.

## Loss Functions

- **MSE**: For regression. L = (1/n) Σ(yᵢ - ŷᵢ)²
- **Cross-entropy**: For classification. L = -[y·log(ŷ) + (1-y)·log(1-ŷ)]

Cross-entropy penalizes confident wrong predictions very heavily.

## Gradient Descent

Weight update rule: `w ← w - η · (∂L/∂w)`

Learning rate η is critical: too small → slow convergence; too large → divergence.

## Backpropagation

Applies the chain rule to compute gradients efficiently through the computation graph:

```
∂L/∂w = (∂L/∂a) · (∂a/∂z) · (∂z/∂w)
```

Each node only needs to know its local gradient. Backprop stitches them together in reverse.

**Vanishing gradients**: gradients shrink exponentially in early layers - fixed by ReLU, BatchNorm, residual connections.
**Exploding gradients**: gradients grow exponentially - fixed by gradient clipping.

## Multi-Layer Networks

- **Width**: more neurons per layer - more parameters, less hierarchical
- **Depth**: more layers - fewer parameters, learns hierarchical features

Universal Approximation Theorem: a single hidden layer with enough neurons can approximate any continuous function. But deep networks are far more parameter-efficient in practice.

## Training Loop

```
for epoch:
  for batch:
    predictions = model(inputs)       # forward
    loss = loss_fn(predictions, targets)
    loss.backward()                   # compute gradients
    optimizer.step()                  # update weights
    optimizer.zero_grad()
```

**Batch**: subset of data per weight update.
**Epoch**: one complete pass through the dataset.

## Regularization

- **Dropout**: randomly zero out neurons during training
- **Weight decay**: add L2 penalty λ|W|² to loss

## Learning Rate Schedules

Modern practice: warmup + cosine annealing. Start with a small LR, ramp up, then smoothly decay. Avoids instability at the start and fine-tunes at the end.

## Equivalence to Decision Trees

Any neural network with piecewise-linear activations (ReLU, Leaky ReLU) has an exactly equivalent decision tree - not an approximation. The proof is algebraic: each activation acts as element-wise multiplication by a slope vector `a` (0 or 1 for ReLU) indicating which linear region each pre-activation value fell into. The effective weight matrix applied to the original input at layer `i` depends only on the concatenated slope vectors from all prior layers. Since each layer's computation is determined by prior categorical decisions, the entire network is a tree of threshold decisions, with a different linear map at each leaf.

Key properties of the equivalent tree:

- **Depth**: equals the sum of filter counts across all layers `d = Σ mᵢ`.
- **Leaves**: nominally `2^d` (for ReLU) but most are prunable: contradictory rules (checking `x < 0.32` after `x < -1.16` already holds) and unrealized paths (no training point routes there) can be removed losslessly.
- **Residual connections**: the skip term folds into the effective weight matrix; categorization structure is unchanged.
- **Normalization layers**: linear after training, absorb into adjacent weight matrices.
- **Convolutional networks**: separate categorization vectors per receptive field region; same structure applies.
- **RNNs**: unroll to feedforward, then identical analysis.
- **Continuous activations** (tanh, GELU): formally infinite-branch trees; only finite with quantized approximations.

The interpretability payoff: a test sample's path through the tree reveals exactly which linear regions fired at every layer - a complete audit trail of the decision as a sequence of threshold rules on the raw input. The computational payoff: tree inference applies effective filters directly to the raw input (bypassing intermediate feature cascades), reducing expected multiply-add operations for small networks at the cost of more storage.

See [[Source: Neural Networks are Decision Trees]] for the full derivation and toy experiments.

## Connections

- [[Transformer Architecture]] - stacked layers with attention instead of dense connections
- [[Small Language Models]] - training efficiency, distillation

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 1
- [[Source: Neural Networks are Decision Trees]] - NN-DT exact equivalence proof (Aytekin 2022)

---
title: "Source: Neural Networks are Decision Trees"
tags: [source, cs, research, interpretability]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Neural Networks are Decision Trees

**Type**: paper
**Author**: Caglar Aytekin (AI Lead, AAC Technologies)
**Date**: October 2022
**Link**: https://arxiv.org/abs/2210.05189

## Summary

The paper proves that any neural network - regardless of architecture or activation function - has an exactly equivalent decision tree representation. This is not an approximation: the induced tree produces identical outputs to the original network on every input.

The core insight is algebraic. For piecewise-linear activations (ReLU, Leaky ReLU), each activation acts as element-wise scalar multiplication by a slope vector `a`, where each element indicates which linear region the pre-activation value fell into. This means the effective weight matrix applied to the original input at layer `i` is fully determined by the concatenated slope vectors from all previous layers - the "categorization vector" `c`. Since each layer's effective linear map depends only on prior categorical decisions about the input, the entire network is a tree of these decisions, with a different linear map at each leaf.

The derivation extends cleanly to convolutional networks (where separate categorization vectors apply per receptive field region), residual/skip connections (the skip term folds into the effective weight matrix), normalization layers (they are linear after training and absorb into adjacent layers), and RNNs (unroll to feedforward, same analysis applies). For smooth continuous activations (sigmoid, tanh, GELU), the tree is formally infinite-width since the activation has infinitely many linear regions - the result holds in theory but is only practically useful with quantized approximations of those activations.

The practical payoff goes both ways. On interpretability: once a test sample is routed through the tree, the active branch reveals exactly which linear regions fired at every layer, making the network's decision fully auditable as a sequence of threshold rules on the original input. On computation: because the induced tree applies effective filters directly to the raw input rather than cascading through intermediate features, tree inference requires fewer multiply-add operations than the original network (at the cost of more storage for all the precomputed effective weight matrices).

## Key Points

- **Exact equivalence, not approximation**: the tree output equals the network output for every input; no accuracy is lost.
- **Mechanism**: piecewise-linear activations partition input space into linear regions; each region corresponds to a unique slope vector `a`; the sequence of slope vectors across layers forms the categorization path through the tree.
- **Tree depth and width**: depth is the sum of filter counts across all layers `d = Σ mᵢ`; total leaves is `k^d` where `k` is the number of linear regions per activation (2 for ReLU). In practice, many branches are provably invalid (contradictory rules) or unrealized (no training point reaches them), so aggressive pruning reduces the tree drastically.
- **Residual connections**: the skip adds an identity term to the effective weight, but the categorization-dependence structure is preserved unchanged.
- **Normalization**: batch/layer norm is linear post-training; it folds into the adjacent weight matrix and requires no special treatment.
- **Continuous activations**: tanh, sigmoid, GELU yield infinite-branch trees. Practical use requires quantizing those activations to a small number of piecewise-linear segments.
- **Computational advantage**: tree inference applies at most `mᵢ` effective filters per layer directly on the raw input; the NN always applies `mᵢ` filters on a typically larger intermediate feature. For small networks, expected FLOPs are lower in the tree.
- **Limitations**: tree storage grows exponentially with depth before pruning; continuous-activation networks do not yield finite trees without approximation; the paper only validates on small toy networks (3-layer, 2 filters/layer).

## Connections

- [[Neural Networks]] - the NN-DT equivalence result; adds an interpretability lens on activation functions and layer structure
- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - foundational NN concepts this paper builds on

## Quotes

> "The representation is equivalence and not an approximation, thus keeping the accuracy of the neural network exactly as is."

> "In each layer, a new efficient filter is selected - to be applied on the network input - based on the previous categorizations/decisions."

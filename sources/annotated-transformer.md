---
title: "Source: The Annotated Transformer"
tags: [source, cs, llm, transformers]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# The Annotated Transformer

**Type**: article / interactive notebook
**Author**: Austin Huang, Suraj Subramanian, Jonathan Sum, Khalid Almubarak, Steffen Behrmann (building on original by [[Sasha Rush]])
**Date**: Originally 2018 (Sasha Rush); revised 2022
**Link**: https://nlp.seas.harvard.edu/annotated-transformer/

## Summary

A line-by-line annotated walkthrough of "Attention Is All You Need" (Vaswani et al., 2017) — the paper that introduced the Transformer. The guide interleaves the original mathematical formulation with working PyTorch implementations, narrative explanations, and attention weight visualizations. It is the canonical "read the paper and run the code simultaneously" resource for understanding the Transformer from first principles.

The central insight of the pedagogical approach is showing that elegant math translates into surprisingly compact code. The full encoder-decoder Transformer, with all its components, can be implemented in a few hundred lines of clean PyTorch. This makes the architecture feel tractable rather than mysterious.

Key design choices in the original Vaswani architecture that the annotated guide makes explicit: sinusoidal positional encodings (deliberate choice over learned, for length generalization), the rationale for the √d_k scaling factor, and the multi-head attention mechanism as attending to different representation subspaces simultaneously rather than a single blended view.

## Key Points

- **Encoder-decoder structure**: encoder maps input sequence to continuous representations; decoder autoregressively generates output while attending to those representations via cross-attention
- **Sinusoidal positional encoding**: fixed (not learned) — allows the model to generalize to sequence lengths unseen at training time; each dimension oscillates at a different frequency
- **Multi-head attention subspace intuition**: splitting into h heads forces each head to operate in a lower-dimensional subspace, enabling the model to jointly attend to different types of relationships (syntactic, semantic, positional) at the same position
- **√d_k scaling**: dot products grow in magnitude with dimensionality; without scaling, softmax is pushed into near-zero-gradient regions
- **Position-wise FFN**: same two-layer MLP (expand → ReLU → contract) applied independently to each position — no cross-position mixing here, only in attention
- **Residual + LayerNorm at every sublayer**: enables training deep stacks by keeping gradient paths short
- **Weight tying**: input embedding and pre-softmax projection share weights — reduces parameters and improves generalization

## Connections

- [[Transformer Architecture]] - this source provides implementation-level detail for all components
- [[Neural Networks]] - foundational building blocks (MLP, backprop, LayerNorm)
- [[LLM Pretraining]] - the decoder side of the Transformer becomes the basis for GPT-style pretraining
- [[Multimodal LLMs]] - encoder-decoder architecture reused in BLIP-2, VL-T5
- [[Sasha Rush]] - original author of the annotated transformer resource

## Quotes

> "Multiple attention heads allow the model to attend to information from different representation subspaces at different positions."

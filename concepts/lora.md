---
title: LoRA
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# LoRA (Low-Rank Adaptation)

LoRA is a parameter-efficient fine-tuning technique that approximates weight updates with low-rank matrix products. Proposed by Hu et al. (2021): https://arxiv.org/abs/2106.09685

## The Core Idea

In standard fine-tuning, the weight update for a layer is a full matrix delta-W of the same shape as the weight matrix W (e.g., 4096 x 4096 for large models). LoRA hypothesizes that the intrinsic dimensionality of the update is much lower - the update lives in a low-dimensional subspace.

Instead of learning delta-W directly, LoRA learns two smaller matrices:
- A: shape `[d_in, r]`
- B: shape `[r, d_out]`

where `r << min(d_in, d_out)` is the **rank** hyperparameter (typical values: 4, 8, 16).

The effective weight update is `delta-W = A @ B`. During the forward pass:

```
output = x @ W + x @ A @ B * (alpha / r)
```

where `alpha` is a scaling hyperparameter that controls the magnitude of the LoRA update relative to the original weights.

## Implementation

LoRA is implemented by:
1. Freezing all original model weights (`requires_grad = False` for all params)
2. Adding `LoRALayer` modules alongside each target linear layer
3. Only the A and B matrices are trained

```python
class LoRALayer(nn.Module):
    def __init__(self, in_dim, out_dim, rank, alpha):
        super().__init__()
        self.A = nn.Parameter(torch.randn(in_dim, rank))
        self.B = nn.Parameter(torch.zeros(rank, out_dim))
        self.alpha = alpha

    def forward(self, x):
        return self.alpha * (x @ self.A @ self.B)
```

B is initialized to zero so LoRA starts as an identity transformation - training begins from the pretrained model's behavior.

A `LinearWithLoRA` wrapper replaces existing `nn.Linear` layers, and a `replace_linear_with_lora` function applies this recursively to the model.

## Parameter Reduction

For a weight matrix of shape `d x d`:
- Full fine-tuning trainable params: `d^2`
- LoRA trainable params: `2 * d * r`

For GPT-2 small with r=16: roughly 50x fewer trainable parameters than full fine-tuning. For GPT-3-scale models, the reduction is even more dramatic.

## Practical Benefits

**Memory**: fewer trainable parameters means smaller optimizer states (Adam stores two moment estimates per parameter). This is often the actual bottleneck, not the forward/backward pass.

**Storage**: after training, only the A and B matrices need to be saved per fine-tuned variant. The base model weights are shared. Multiple fine-tuned adapters can be stored at a fraction of the cost of storing multiple full models.

**Merge at inference**: LoRA matrices can be merged into the base weights (`W_new = W + A @ B`) for zero-overhead inference. Or kept separate for dynamic adapter switching.

**Accuracy**: LoRA often matches full fine-tuning accuracy while using a fraction of the compute. On some benchmarks it exceeds full fine-tuning, likely due to regularization from the low-rank constraint.

## Rank Selection

Rank is the primary hyperparameter. Higher rank gives more capacity but more parameters:
- `r=4` or `r=8`: works for many tasks
- `r=16`: common default for instruction tuning
- `r=64+`: approaching full fine-tuning expressivity

The optimal rank depends on task complexity and dataset size. Low-rank tends to be sufficient for style/behavior alignment; higher rank may be needed for learning new knowledge.

## LoRA Variants

- **QLoRA**: LoRA applied to 4-bit quantized base weights. Enables fine-tuning 65B+ models on consumer GPUs.
- **AdaLoRA**: adaptively allocates rank budget across layers based on singular value importance.
- **DoRA**: decomposes weight updates into magnitude and direction components.
- **GaLore**: gradient low-rank projection for memory-efficient full pretraining.

## Connections

- [[LLM Fine-Tuning]] - LoRA is the dominant PEFT method for both SFT and classification fine-tuning
- [[Transformer Architecture]] - LoRA is applied to the linear layers (Q, K, V, output projections)
- [[Inference Optimization]] - merged LoRA adds no inference overhead; unmerged adapters allow dynamic switching
- [[Source: Build a Large Language Model (From Scratch)]] - appendix E full implementation

---
title: Finetuning
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Finetuning

Finetuning is the process of continuing to train a pre-trained foundation model on new data to adapt its behavior or add domain-specific knowledge. Unlike [[Prompt Engineering]], finetuning modifies the model's weights and therefore requires compute, data, and ML engineering infrastructure.

## When to Finetune

**Reasons to finetune**:
- Consistent behavior at a specific task that prompting cannot reliably achieve
- Proprietary knowledge or style that cannot fit in a context window
- Latency/cost: a small finetuned model may outperform a large prompted model at lower cost
- Privacy: avoid sending sensitive data to external model APIs
- Domain-specific vocabulary or reasoning patterns

**Reasons not to finetune**:
- Prompting has not been exhausted — finetuning is reached for prematurely
- Insufficient data (quality and quantity)
- The task requires up-to-date information (finetuning encodes knowledge at training time; [[Retrieval-Augmented Generation]] is better for dynamic knowledge)
- Catastrophic forgetting: finetuning on a narrow task can degrade the model's general capabilities

**Finetuning vs. RAG**: Not either/or. RAG augments the model's context; finetuning changes the model's weights. They compose: a finetuned model can still use RAG. Finetuning is better for style and format; RAG is better for factual recall.

## Training Phases

**Pre-training**: Train from scratch on a massive corpus. Requires enormous compute (up to 98% of total training cost for InstructGPT). Produces a base model capable of language but not instruction-following.

**Supervised Finetuning (SFT)**: Continue training on (instruction, response) demonstration pairs. Teaches the model to follow instructions. OpenAI's InstructGPT SFT used ~13,000 examples annotated by humans.

**Preference Finetuning (RLHF / DPO)**: Train the model to prefer human-preferred outputs. Approaches:
- **RLHF (Reinforcement Learning from Human Feedback)**: Train a reward model on human preference comparisons, then use RL to tune the policy model to maximize reward.
- **DPO (Direct Preference Optimization)**: Directly optimize on preference pairs without a separate reward model. Simpler to implement, increasingly preferred.

**Post-training**: Umbrella term for everything after pre-training (SFT + preference finetuning). Done by model developers to align models before release. "Finetuning" by application developers builds on top of post-trained models.

## Memory Bottlenecks

The central challenge of finetuning large models is memory.

**What consumes memory during training**:
- Model weights: 2 bytes/parameter (BF16)
- Gradients: same size as weights
- Optimizer states: 8 bytes/parameter for Adam (2 momentum terms)
- Activations: variable; can dwarf weights if stored for backprop

**Rough formula**: Full finetuning of a model with P parameters in BF16 requires approximately 16P bytes (weights + gradients + optimizer). A 7B parameter model needs ~112GB — exceeding a single A100's 80GB VRAM.

**Gradient checkpointing**: Trade compute for memory by recomputing activations during backprop instead of storing them.

## Numerical Representations and Quantization

**Float formats**:
- FP32: 32-bit, 4 bytes/value — standard full precision
- FP16: 16-bit, 2 bytes/value — standard for training/inference
- BF16: 16-bit with wider exponent range than FP16 — preferred for training stability
- FP8: 8-bit — emerging for training, reduces memory by 2x vs FP16
- INT8: 8-bit integer — common for inference quantization
- INT4 / NF4: 4-bit — aggressive quantization, some quality loss

**Quantization**: Reducing weight precision to save memory. Two contexts:
- **Inference quantization**: Quantize after training for cheaper/faster serving (INT8, INT4). No gradient computation needed.
- **Quantized finetuning (QLoRA)**: Quantize the frozen base model to INT4, add trainable LoRA adapters in BF16. Enables finetuning large models on single consumer GPUs.

## Parameter-Efficient Finetuning (PEFT)

Full finetuning updates all model weights. PEFT techniques freeze most weights and train only a small subset.

### LoRA (Low-Rank Adaptation)

The dominant PEFT technique. Instead of updating the full weight matrix W (d x k), decompose the update into two small matrices: `W + ΔW = W + BA` where B is d x r and A is r x k, with rank r << min(d,k).

- Only A and B are trained; W is frozen
- At inference, `W' = W + BA` — merge the adapter back into the base weights for zero overhead
- Rank r is the key hyperparameter: typically 4–64. Higher rank = more expressiveness = more memory
- **QLoRA**: Combine INT4 quantization of W with BF16 LoRA adapters. Enables finetuning 65B models on a single GPU.

### Other PEFT Techniques

- **Adapters**: Small MLP layers inserted between transformer layers. Only adapters are trained.
- **Prefix tuning**: Prepend trainable "virtual tokens" to the input sequence. No architecture changes.
- **Prompt tuning**: Similar to prefix tuning but applied only at the input embedding layer.

## Model Merging

Combine multiple finetuned models into one without additional training. Useful when you have models finetuned on different tasks and want a single model that handles all of them.

**Approaches**:
- **Linear combination (LERP)**: Weighted average of model weights: `θ_merged = λθ_A + (1-λ)θ_B`
- **Layer stacking**: Duplicate transformer blocks from different models
- **TIES-Merging**: Resolve sign conflicts between weight deltas before merging
- **DARE**: Prune and scale weight deltas before merging

Model merging is experimental. Results are unpredictable — models trained on similar data merge better than those trained on dissimilar data.

## Finetuning Tactics

**Hyperparameters**:
- **Learning rate**: Lower than pre-training; typically 1e-5 to 1e-4. Too high causes catastrophic forgetting; too low means slow/no adaptation.
- **Batch size**: Larger batches are more stable but require more memory. Gradient accumulation can simulate large batch sizes.
- **Epochs**: 1-3 epochs is often sufficient for instruction finetuning. More epochs risk overfitting.
- **Prompt loss rate**: Whether to compute loss on the prompt (instruction) tokens or only the response tokens. Computing loss on response tokens only is more common and more efficient.

**Data quantity rules of thumb** from [[Source: AI Engineering]]:
- Full finetuning: tens of thousands to millions of examples
- LoRA/PEFT: hundreds to thousands of examples
- Advanced base models require fewer examples (better base performance means less distance to target)

## Connections

- [[LLM Fine-Tuning]] - companion page covering the step-by-step training pipeline (SFT, RLHF, DPO, BERT finetuning) with a more model-centric lens
- [[Dataset Engineering]] - finetuning quality is bounded by data quality; data synthesis is key to generating sufficient finetuning data
- [[LLM Evaluation]] - evaluate after every finetuning run to measure improvement and catch regressions
- [[Inference Optimization]] - quantization for inference is related to quantization for finetuning (QLoRA)
- [[Distributed Training]] - large-scale finetuning requires tensor/pipeline parallelism
- [[Prompt Engineering]] - the cheaper first step before finetuning
- [[Retrieval-Augmented Generation]] - the alternative/complement to finetuning for knowledge augmentation
- [[Source: AI Engineering]] - Chapters 7 and 8

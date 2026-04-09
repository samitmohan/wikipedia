---
title: LLM Fine-Tuning
tags: [concept, cs, llm, finetuning]
created: 2026-04-06
updated: 2026-04-07
sources: 2
---

# LLM Fine-Tuning

Adapting a pretrained language model to a specific task or behavior using a smaller labeled dataset. Fine-tuning modifies the model's weights and therefore requires compute, data, and ML engineering infrastructure. It is the second (and third) step in the modern LLM training pipeline, following pretraining on a massive corpus.

## When to Fine-Tune

**Reasons to fine-tune**:
- Consistent behavior at a specific task that prompting cannot reliably achieve
- Proprietary knowledge or style that cannot fit in a context window
- Latency/cost: a small fine-tuned model may outperform a large prompted model at lower cost
- Privacy: avoid sending sensitive data to external model APIs
- Domain-specific vocabulary or reasoning patterns

**Reasons not to fine-tune**:
- Prompting has not been exhausted — fine-tuning is reached for prematurely
- Insufficient data (quality and quantity)
- The task requires up-to-date information (fine-tuning encodes knowledge at training time; [[Retrieval-Augmented Generation]] is better for dynamic knowledge)
- Catastrophic forgetting: fine-tuning on a narrow task can degrade the model's general capabilities

**Fine-tuning vs. RAG**: Not either/or. RAG augments the model's context; fine-tuning changes the model's weights. They compose: a fine-tuned model can still use RAG. Fine-tuning is better for style and format; RAG is better for factual recall.

## Training Pipeline Overview

1. **Pre-training**: Train from scratch on a massive corpus via next-token prediction. Requires enormous compute (up to 98% of total training cost for InstructGPT). Produces a base/foundation model capable of language but not instruction-following.

2. **Supervised Fine-Tuning (SFT)**: Continue training on (instruction, response) demonstration pairs. Teaches the model to follow instructions, answer questions, adopt a persona. OpenAI's InstructGPT SFT used ~13,000 examples annotated by humans.

3. **Preference Tuning (Alignment)**: Further fine-tune to align outputs with human preferences using RLHF or DPO. Produces an aligned chat model.

**Post-training**: Umbrella term for everything after pre-training (SFT + preference fine-tuning). Done by model developers to align models before release. "Fine-tuning" by application developers builds on top of post-trained models.

## Supervised Fine-Tuning (SFT)

**Full fine-tuning**: Update all model parameters. Highest potential performance but expensive in compute, memory, and storage.

**Instruction tuning**: SFT on (instruction, response) pairs formatted with a chat template. Converts a base model into an instruction-following model.

**Chat templates**: Structured prompt format the model expects (e.g., TinyLlama: `<|user|>...<|end|><|assistant|>...`). Must match during training and inference.

## Memory Bottlenecks

The central challenge of fine-tuning large models is memory.

**What consumes memory during training**:
- Model weights: 2 bytes/parameter (BF16)
- Gradients: same size as weights
- Optimizer states: 8 bytes/parameter for Adam (2 momentum terms)
- Activations: variable; can dwarf weights if stored for backprop

**Rough formula**: Full fine-tuning of a model with P parameters in BF16 requires approximately **16P bytes** (weights + gradients + optimizer). A 7B parameter model needs ~112GB — exceeding a single A100's 80GB VRAM.

**Gradient checkpointing**: Trade compute for memory by recomputing activations during backprop instead of storing them.

## Numerical Representations and Quantization

| Format | Bits | Bytes/value | Notes |
|--------|------|-------------|-------|
| FP32   | 32   | 4           | Standard full precision |
| FP16   | 16   | 2           | Standard for training/inference |
| BF16   | 16   | 2           | Wider exponent range; preferred for training stability |
| FP8    | 8    | 1           | Emerging for training; 2x memory reduction vs FP16 |
| INT8   | 8    | 1           | Common for inference quantization |
| INT4/NF4 | 4  | 0.5         | Aggressive quantization; some quality loss |

**Quantization contexts**:
- **Inference quantization**: Quantize after training for cheaper/faster serving (INT8, INT4). No gradient computation needed.
- **Quantized fine-tuning (QLoRA)**: Quantize the frozen base model to INT4, add trainable LoRA adapters in BF16. Enables fine-tuning large models on a single consumer GPU.

## Parameter-Efficient Fine-Tuning (PEFT)

Only update a small subset of parameters, keeping base model weights frozen.

### LoRA (Low-Rank Adaptation)

The dominant PEFT technique. Instead of updating the full weight matrix W (d x k), decompose the update: `W + ΔW = W + BA` where B is d x r and A is r x k, with rank r << min(d, k).

- Only A and B are trained; W is frozen
- At inference, merge: `W' = W + BA` — zero overhead at serving time
- Key insight: language models have "low intrinsic dimensionality." A rank-8 decomposition of a 12288×12288 matrix reduces 150M parameters to ~197K
- Rank r is the key hyperparameter: typically 4-64. Higher rank = more expressiveness = more memory
- Typically applied to Query and Value attention matrices

### QLoRA

LoRA + quantization. Frozen base model quantized to 4-bit NF4 (distribution-aware blockwise quantization). LoRA adapters remain in 16-bit. Key techniques: NF4 quantization, double quantization, paged optimizers. Enables fine-tuning 7B+ models on consumer GPUs and 65B models on a single GPU.

### Other PEFT Techniques

**Adapters**: Insert small trainable MLP modules after attention and feedforward layers in each transformer block. Only adapters are trained. Fine-tuning 3.6% of BERT parameters yields within 0.4% of full fine-tuning (Houlsby et al.). Adapters for different tasks can be swapped into the same frozen base model.

**Prefix tuning**: Prepend trainable "virtual tokens" to the input sequence. No architecture changes.

**Prompt tuning**: Similar to prefix tuning but applied only at the input embedding layer.

## Preference Tuning

**RLHF (PPO-based)**: Classic approach. Train a reward model on human preference comparisons (preferred, rejected response pairs), then use RL (PPO) to tune the policy model to maximize reward. Complex, unstable training.

**DPO (Direct Preference Optimization)**: Reformulates RLHF to avoid needing an explicit reward model. Uses preference pairs (prompt, chosen, rejected) directly. Mathematically equivalent to implicit reward learning. Simpler, more stable than PPO; increasingly preferred.

**ORPO (Odds Ratio Preference Optimization)**: Single-stage; combines SFT and preference tuning losses. No reference model needed.

## Fine-Tuning Representation Models

**BERT fine-tuning**: Add classification head on [CLS] token. Fine-tune end-to-end. Optionally freeze lower layers.

**SetFit**: Few-shot classification via contrastive fine-tuning with as few as 8 examples per class. (See [[Text Classification with LLMs]].)

**Continued pretraining (MLM)**: Continue BERT training on domain-specific text with masked language modeling before supervised fine-tuning.

**NER**: Token-level classification — classification head applied at every token position.

## Model Merging

Combine multiple fine-tuned models into one without additional training. Useful when you have models fine-tuned on different tasks and want a single model that handles all of them.

**Approaches**:
- **Linear combination (LERP)**: Weighted average of model weights: `θ_merged = λθ_A + (1-λ)θ_B`
- **Layer stacking**: Duplicate transformer blocks from different models
- **TIES-Merging**: Resolve sign conflicts between weight deltas before merging
- **DARE**: Prune and scale weight deltas before merging

Model merging is experimental. Results are unpredictable — models trained on similar data merge better than those trained on dissimilar data.

## Fine-Tuning Tactics

**Hyperparameters**:
- **Learning rate**: Lower than pre-training; typically 1e-5 to 1e-4. Too high causes catastrophic forgetting; too low means slow/no adaptation.
- **Batch size**: Larger batches are more stable but require more memory. Gradient accumulation can simulate large batch sizes.
- **Epochs**: 1-3 epochs is often sufficient for instruction fine-tuning. More epochs risk overfitting.
- **Prompt loss rate**: Whether to compute loss on the prompt (instruction) tokens or only the response tokens. Computing loss on response tokens only is more common and more efficient.

**Data quantity rules of thumb** (from [[Source: AI Engineering]]):
- Full fine-tuning: tens of thousands to millions of examples
- LoRA/PEFT: hundreds to thousands of examples
- Advanced base models require fewer examples (better base performance means less distance to target)

**Practical notes**:
- QLoRA rule of thumb: use at least 4-bit; 3-bit/2-bit degrades noticeably
- Merge LoRA weights post-training for deployment without PEFT overhead
- Instruction data template must exactly match the target model's expected format

## Evaluation

**Word-level metrics**: ROUGE (recall), BLEU (precision). Coarse-grained.

**Benchmarks**: MMLU, HellaSwag, HumanEval, GSM8K.

**LLM-as-a-judge**: A capable LLM evaluates generations on fluency, faithfulness, relevance. Used by Ragas for RAG evaluation. Goodhart's Law applies.

## Connections

- [[Transformer Architecture]] — what is being fine-tuned
- [[Prompt Engineering]] — the cheaper first step before fine-tuning; alternative for steering behavior
- [[Retrieval-Augmented Generation]] — alternative/complement to fine-tuning for knowledge augmentation
- [[Dataset Engineering]] — fine-tuning quality is bounded by data quality; data synthesis is key
- [[LLM Evaluation]] — evaluate after every fine-tuning run to measure improvement and catch regressions
- [[Inference Optimization]] — quantization for inference overlaps with QLoRA
- [[Distributed Training]] — large-scale fine-tuning requires tensor/pipeline parallelism
- [[Contrastive Learning]] — foundation of embedding model fine-tuning
- [[Text Classification with LLMs]] — classification-specific fine-tuning

## Sources

- [[Source: Hands-On Large Language Models]] — chapters 10, 11, 12 (SFT, PEFT, LoRA, QLoRA, preference tuning, representation model fine-tuning, evaluation)
- [[Source: AI Engineering]] — chapters 7 and 8 (when to fine-tune, memory math, numerical formats, model merging, finetuning tactics, dataset requirements)

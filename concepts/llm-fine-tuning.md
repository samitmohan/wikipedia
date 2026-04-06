---
title: LLM Fine-Tuning
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# LLM Fine-Tuning

Adapting a pretrained language model to a specific task or behavior using a smaller labeled dataset. Fine-tuning is the second (and third) step in the modern LLM training pipeline, following pretraining on a massive corpus.

## The Three-Step Training Paradigm

1. **Pretraining**: Train on vast corpus via next-token prediction. Model learns language, world knowledge, reasoning patterns. Result: a base/foundation model. Does not follow instructions.

2. **Supervised Fine-Tuning (SFT)**: Fine-tune on labeled instruction-response pairs. Model learns to follow instructions, answer questions, adopt a persona. Result: instruction-tuned / chat model.

3. **Preference Tuning (Alignment)**: Further fine-tune to align outputs with human preferences. Result: RLHF/DPO-aligned model.

## Supervised Fine-Tuning (SFT)

**Full fine-tuning**: Update all model parameters. Highest potential performance but expensive in compute, memory, and storage.

**Instruction tuning**: SFT on (instruction, response) pairs formatted with a chat template. Converts a base model into an instruction-following model.

**Chat templates**: Structured prompt format the model expects (e.g., TinyLlama: `<|user|>...<|end|><|assistant|>...`). Must match during training and inference.

## Parameter-Efficient Fine-Tuning (PEFT)

Only update a small subset of parameters, keeping base model weights frozen.

**Adapters**: Insert small trainable modules after attention and feedforward layers in each transformer block. Fine-tuning 3.6% of BERT parameters yields within 0.4% of full fine-tuning (Houlsby et al.). Adapters for different tasks can be swapped into the same frozen base model.

**LoRA (Low-Rank Adaptation)**: Approximate the weight update matrix as the product of two low-rank matrices (A: d×r, B: r×d where r << d). Frozen base weights; only A and B are trained. At inference, merge: W_final = W_frozen + AB. Key insight: language models have "low intrinsic dimensionality." A rank-8 decomposition of a 12288×12288 matrix reduces 150M parameters to ~197K.

**QLoRA**: LoRA + quantization. Frozen base model quantized to 4-bit NF4 (distribution-aware blockwise quantization). LoRA adapters remain in 16-bit. Key techniques: NF4 quantization, double quantization, paged optimizers. Enables fine-tuning 7B+ models on consumer GPUs.

## Preference Tuning

**RLHF (PPO-based)**: Classic approach. Requires a reward model trained on (preferred, rejected) response pairs. Uses PPO to optimize against reward model. Complex, unstable training.

**DPO (Direct Preference Optimization)**: Reformulates RLHF to avoid needing an explicit reward model. Uses preference pairs (prompt, chosen, rejected) directly. Mathematically equivalent to implicit reward learning. Simpler, more stable than PPO.

**ORPO (Odds Ratio Preference Optimization)**: Single-stage; combines SFT and preference tuning losses. No reference model needed.

## Fine-Tuning Representation Models

**BERT fine-tuning**: Add classification head on [CLS] token. Fine-tune end-to-end. Optionally freeze lower layers.

**SetFit**: Few-shot classification via contrastive fine-tuning with as few as 8 examples per class. (See [[Text Classification with LLMs]].)

**Continued pretraining (MLM)**: Continue BERT training on domain-specific text with masked language modeling before supervised fine-tuning.

**NER**: Token-level classification — classification head applied at every token position.

## Evaluation

**Word-level metrics**: ROUGE (recall), BLEU (precision). Coarse-grained.

**Benchmarks**: MMLU, HellaSwag, HumanEval, GSM8K.

**LLM-as-a-judge**: A capable LLM evaluates generations on fluency, faithfulness, relevance. Used by Ragas for RAG evaluation. Goodhart's Law applies.

## Practical Notes

- QLoRA rule of thumb: use at least 4-bit; 3-bit/2-bit degrades noticeably
- LoRA typically applied to Query and Value attention matrices
- Merge LoRA weights post-training for deployment without PEFT overhead
- Instruction data template must exactly match the target model's expected format

## Related Concepts

- [[Transformer Architecture]] — what is being fine-tuned
- [[Contrastive Learning]] — foundation of embedding model fine-tuning
- [[Inference Optimization]] — quantization overlaps with QLoRA
- [[Prompt Engineering]] — alternative to fine-tuning for steering behavior
- [[Text Classification with LLMs]] — classification-specific fine-tuning

## Sources

- [[Source: Hands-On Large Language Models]] — chapters 10, 11, 12
- [[Source: AI Engineering]] — Chapter 7 (production finetuning: memory math, LoRA, QLoRA, model merging, dataset requirements)

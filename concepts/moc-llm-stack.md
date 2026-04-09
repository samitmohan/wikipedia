---
title: "MOC: LLM Stack"
tags: [concept, cs, llm, moc]
created: 2026-04-07
updated: 2026-04-07
sources: 0
---

# MOC: LLM Stack

A guided tour through the full LLM pipeline - from the mathematical primitives that make neural networks work, through training at scale, to serving billions of requests. Each section points to where to go next.

---

## Foundation

Everything starts here. A language model is a neural network, so understanding how networks learn - forward pass, loss, backpropagation, gradient descent - is the unavoidable prerequisite. From there, the transformer replaced earlier sequence models and now underpins every major LLM. Tokenization is the often-overlooked bridge between raw text and the integer sequences models actually process.

- [[Neural Networks]] - neurons, activations, backprop, the training loop
- [[Transformer Architecture]] - self-attention, positional encoding, the GPT family, sampling
- [[Tokenization]] - BPE, WordPiece, SentencePiece; how text becomes token IDs

---

## Pretraining

This is where the model learns language. Pretraining is next-token prediction on massive corpora, and the science of how to allocate compute optimally is now its own field. Data quality turns out to matter more than quantity past a certain scale.

- [[LLM Pretraining]] - the training loop, cross-entropy loss, decoding strategies
- [[Scaling Laws]] - Chinchilla compute-optimal frontier, data-model tradeoffs, emergence
- [[Dataset Engineering]] - data quality pipelines, deduplication, synthesis, annotation at scale

---

## Architecture Variants

The vanilla transformer spawned a family. Modern LLMs diverge from GPT-2 in systematic ways: grouped-query attention, RoPE, SwiGLU, MoE routing. DeepSeek is a case study in how architectural innovation (MLA, MTP) can dramatically cut inference cost. Reasoning models add a different dimension: test-time compute scaling.

- [[Modern LLM Architectures]] - GPT, LLaMA, Mistral, MoE, Mamba/SSM; what changed and why
- [[DeepSeek Architecture]] - MLA (16x KV cache reduction), MoE routing, FP8 training
- [[Reasoning Models]] - chain-of-thought, GRPO, process reward models, test-time scaling

---

## Fine-Tuning and Alignment

Pretraining produces a completion engine; fine-tuning turns it into an assistant. SFT teaches format and behavior. RLHF/DPO aligns it with human preferences. LoRA makes all of this feasible without full retraining. Distributed training is what makes any of this practical at scale.

- [[LLM Fine-Tuning]] - SFT, RLHF, DPO, the full alignment pipeline
- [[LoRA]] - low-rank adapters, QLoRA, PEFT - fine-tuning on a single GPU
- [[Distributed Training]] - 5D parallelism: data, tensor, pipeline, sequence, expert

---

## Applications

The model is a primitive; the application is the product. Prompt engineering is how you steer behavior without touching weights. RAG grounds the model in real-time knowledge. Agents give it tools and the ability to act. Evaluation is how you know any of it is working.

- [[Prompt Engineering]] - zero/few-shot, chain-of-thought, self-consistency, tree-of-thought
- [[Retrieval-Augmented Generation]] - embeddings, vector search, chunking, reranking, hybrid retrieval
- [[AI Agents]] - ReAct loop, tool use, memory, planning, multi-agent orchestration
- [[LLM Evaluation]] - perplexity, AI-as-judge, Elo ratings, evaluation pipeline design

---

## Serving and Inference

Training is done once; inference runs forever. The KV cache is the central data structure of LLM serving. PagedAttention, continuous batching, and speculative decoding are the algorithmic innovations that make high-throughput serving possible. At scale, prefill and decode separate into distinct services.

- [[Inference Optimization]] - KV cache, PagedAttention, continuous batching, speculative decoding, quantization
- [[Inference Hardware]] - H100/B200 specs, NVLink topology, ops:byte ratio, non-NVIDIA alternatives
- [[Model Parallelism for Inference]] - tensor, pipeline, expert parallelism; when to use each
- [[Disaggregated Serving]] - prefill/decode separation (xPyD), NVIDIA Dynamo, KV transfer
- [[Inference Serving Infrastructure]] - Kubernetes autoscaling, cold starts, multi-cloud cost modeling

---

## Efficiency

When you cannot or will not deploy a 70B model. Small LMs use distillation and quantization to compress capability. Model optimization covers the same techniques from the practitioner angle: how much can you shrink without hurting downstream tasks?

- [[Small Language Models]] - distillation, quantization, pruning, speculative decoding
- [[Model Optimization]] - PTQ, QAT, structured/unstructured pruning, knowledge distillation

---

## See Also

- [[moc-gpu-cuda|MOC: GPU and CUDA Programming]] - the hardware layer under inference
- [[moc-ml-systems|MOC: ML Systems and Infrastructure]] - production engineering around the model

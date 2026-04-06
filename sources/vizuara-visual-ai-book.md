---
title: "Source: A Complete Visual Guide to Mastering Modern AI & LLMs"
tags: [source, cs, concept, llm, neural-networks, transformers, inference, agents]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# A Complete Visual Guide to Mastering Modern AI & LLMs

**Type**: book
**Author**: Vizuara
**Date**: 2024-2025
**Link**: vizuara.ai / pods.vizuara.ai

## Summary

A 400+ page visual textbook covering the full stack of modern AI from first principles to production. Organized as 13 build-it-from-scratch chapters, each topic is explained with 200+ diagrams. The book serves as a reference for practitioners who want intuition, not just formulas.

Scope spans raw neural networks through distributed training, reasoning models, RAG, MCP, agents, and inference systems. Notably includes a detailed breakdown of DeepSeek-V3's architecture innovations and a full chapter on how Claude Code works internally.

## Key Points

- Starts with single neurons and builds up to 671B-parameter MoE models
- Covers all five dimensions of distributed training parallelism (data, tensor, pipeline, sequence, expert)
- DeepSeek chapter explains MLA (16x KV cache reduction), MoE with shared experts, FP8 training, and multi-token prediction
- GRPO (Group Relative Policy Optimization) is explained as a memory-efficient alternative to PPO - eliminates the critic model
- Mamba/SSM offers O(n) attention alternative vs O(n²) for transformers, 5x inference throughput on long sequences
- vLLM's PagedAttention treats KV cache like virtual memory to eliminate fragmentation and enable continuous batching
- MCP reduces AI-tool integrations from N×M to N+M connections

## Key Points by Chapter

| Ch | Topic | Core Concept |
|----|-------|-------------|
| 1 | Neural Networks | Neuron, backprop, training loop |
| 2 | LLM from Scratch | BPE, attention, GPT architecture |
| 3 | DeepSeek | MLA, MoE, MTP, FP8 training |
| 4 | 5D Parallelism | Data/tensor/pipeline/sequence/expert |
| 5 | Reasoning Models | CoT, RLHF, GRPO, test-time compute |
| 6 | Modern Architectures | LLaMA, MoE, Mamba, multimodal, DiT |
| 7 | RAG | Embeddings, vector search, chunking, reranking |
| 8 | MCP | Tools/resources/prompts, client-server protocol |
| 9 | Small LLMs | Distillation, quantization, pruning, LoRA |
| 10 | AI Agents | ReAct loop, tool use, memory, planning |
| 11 | Claude Code | Agentic harness, context management, safety |
| 12 | OpenClaw | Multi-platform AI assistant system |
| 13 | vLLM Inference | PagedAttention, continuous batching, speculative decoding |

## Connections

- [[Neural Networks]] - Chapter 1 foundation
- [[Transformer Architecture]] - Chapter 2 core architecture
- [[DeepSeek]] - Chapter 3 deep dive on entity
- [[Distributed Training]] - Chapter 4 5D parallelism
- [[Reasoning Models]] - Chapter 5 GRPO, CoT, RLHF
- [[Modern LLM Architectures]] - Chapter 6 survey
- [[Retrieval-Augmented Generation]] - Chapter 7
- [[Model Context Protocol]] - Chapter 8
- [[Small Language Models]] - Chapter 9
- [[AI Agents]] - Chapter 10
- [[Claude Code]] - Chapter 11 detailed internals
- [[Inference Optimization]] - Chapter 13 vLLM

## Quotes

> "From a single neuron to distributed inference pipelines — every concept explained visually."

> "MoE decouples total parameters (model capacity, knowledge) from active parameters (compute per token)."

> "DeepSeek-V3 was the first production-scale model to successfully train with FP8 from scratch."

---
title: "Source: AI Engineering"
tags: [source, cs, reading]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# AI Engineering: Building Applications with Foundation Models

**Type**: book
**Author**: Chip Huyen
**Publisher**: O'Reilly Media
**Date**: December 2024
**ISBN**: 978-1-098-16630-4
**Link**: https://oreil.ly/ai-engineering

## Summary

AI Engineering is a practical framework for building production applications on top of foundation models. Huyen distinguishes "AI engineering" from traditional ML engineering: rather than training models from scratch, AI engineers adapt pre-existing foundation models through prompt engineering, RAG, finetuning, and dataset engineering. The book's central argument is that with commoditized models, differentiation comes from the application layer — evaluation quality, context construction, latency, and feedback loops.

The book treats evaluation as the spine of the entire discipline. Two full chapters are dedicated to it, covering language model metrics (perplexity, cross-entropy), exact evaluation, AI-as-a-judge, and comparative evaluation via leaderboards. The evaluation pipeline is not just a measurement tool but a development methodology: build your evaluation criteria before your application, iterate driven by metrics, and tie eval results to business outcomes.

Model adaptation techniques form the middle third of the book, covered in order of increasing complexity and cost: prompt engineering (cheapest, fastest), RAG (retrieves external knowledge without modifying weights), finetuning (adapts model weights, requires data and compute). These are not alternatives — they compose. A production system might combine a finetuned model with RAG, wrapped in a carefully engineered prompt, with inference optimization applied at serving time.

The final chapters synthesize these pieces into a production architecture: context enhancement, guardrails (input and output), model routers and gateways, caches, and agent patterns. The architecture is intentionally layered — each step addresses a specific failure mode or cost. User feedback design closes the loop: how to extract signal from conversational interfaces without degrading user experience.

## Key Points

- **AI engineering vs ML engineering**: AI engineering builds on top of available foundation models rather than training proprietary models. ML knowledge is valuable but no longer mandatory. Differentiation moves from model quality to application quality.
- **The adaptation hierarchy**: Prompt engineering -> RAG -> finetuning, in order of cost and complexity. Each technique has clear use-case triggers. Start simple; escalate only when lower-cost techniques fail.
- **Sampling matters**: Temperature, top-k, and top-p control output diversity. Test time compute (generating multiple outputs and selecting the best) can match a 30x model size increase in performance. Understanding sampling explains hallucination and inconsistency.
- **Evaluation is the hardest problem**: Foundation models are open-ended; there's no ground truth for "write me an email." AI-as-a-judge addresses this but introduces its own biases (leniency, inconsistency, criteria ambiguity). The solution is calibrated rubrics with examples, discrete scoring, and temperature=0 for judges.
- **Finetuning is memory-constrained**: Full finetuning requires storing weights, gradients, and optimizer states. LoRA reduces this by decomposing weight updates into low-rank matrices. Quantization (reducing float precision) compounds memory savings.
- **Dataset engineering is the real differentiator**: With models commoditized, data quality and coverage determine application quality. Data synthesis using AI (instruction generation, model distillation) enables scaling annotation without proportional human cost.
- **Production architecture is layered**: Context enhancement, guardrails, model routing, semantic caching, agent patterns — each layer added in response to specific production failures. Caches reduce latency; routers reduce cost; guardrails contain security and quality failures.
- **Inference optimization at the service level**: Continuous batching, speculative decoding, KV cache management, and parallelism (tensor, pipeline, context) determine cost and latency. Critical when self-hosting models.
- **Feedback loops close the system**: Conversational AI generates rich implicit signals (early termination, regeneration, correction, sentiment). Explicit feedback (thumbs up/down, ratings) requires careful UX design to avoid survey fatigue.

## Key Concepts Introduced

- [[Prompt Engineering]] - system/user prompt structure, few-shot learning, chain-of-thought, defensive prompting, prompt injection
- [[LLM Evaluation]] - language metrics, AI-as-a-judge, comparative evaluation, evaluation pipelines
- [[Finetuning]] - LoRA, PEFT, model merging, quantization, dataset requirements
- [[Dataset Engineering]] - data quality, synthesis, distillation, annotation, deduplication
- [[AI Application Architecture]] - guardrails, routers, gateways, caches, orchestration, monitoring

## Connections

- [[Retrieval-Augmented Generation]] - Chapter 6 covers RAG architecture, embedding-based retrieval, vector databases, chunking strategies, contextual retrieval, query rewriting, reranking, multimodal RAG
- [[AI Agents]] - Chapter 6 also covers agents: tools, planning, reflection, error correction, memory, failure modes
- [[Inference Optimization]] - Chapter 9 covers KV cache, speculative decoding, continuous batching, parallelism, quantization, model compression
- [[Transformer Architecture]] - Chapter 2 covers attention mechanisms, MLP modules, KV cache sizing, scaling laws
- [[Reasoning Models]] - test time compute and chain-of-thought are connected to reasoning model behavior
- [[Distributed Training]] - finetuning at scale requires understanding of distributed training infrastructure
- [[Chip Huyen]] - author, also wrote Designing Machine Learning Systems (O'Reilly)

## Quotes

> "With foundation models, where many teams use the same model, differentiation must be gained through the application development process."

> "The right sampling strategy can make a model generate responses more suitable for your application... choosing the right sampling strategy can also significantly boost a model's performance with relatively little effort."

> "Many people argue that because models are now commodities, data will be the main differentiator, making dataset engineering more important than ever."

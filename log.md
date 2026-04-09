# Wiki Log

Append-only chronological record of all wiki operations.

Usage: `grep "^## \[" log.md | tail -10` to see recent entries.

---

## [2026-04-06] ingest | Build a Large Language Model (From Scratch)

Ingested "Build a Large Language Model (From Scratch)" by Sebastian Raschka (Manning, 2025). Book builds a GPT-2-class LLM from scratch in PyTorch, covering tokenization, architecture, pretraining, and fine-tuning. Covers BPE tokenization, self-attention implementation, cross-entropy training loop, decoding strategies, classification and instruction fine-tuning, and LoRA in appendix E.

Pages created: [[Source: Build a Large Language Model (From Scratch)]], [[Tokenization]], [[LLM Pretraining]], [[LLM Fine-Tuning]], [[LoRA]]

---

## [2026-04-06] ingest | AI Engineering

Ingested "AI Engineering: Building Applications with Foundation Models" by Chip Huyen (O'Reilly, December 2024). Book covers the full stack for production AI applications: prompt engineering, evaluation, RAG, finetuning, dataset engineering, and production architecture. Central thesis: with commoditized models, differentiation comes from the application layer.

Pages created: [[Source: AI Engineering]], [[Prompt Engineering]], [[LLM Evaluation]], [[Finetuning]], [[Dataset Engineering]], [[AI Application Architecture]], [[Chip Huyen]]

---

## [2026-04-06] ingest | Hands-On Large Language Models

Ingested "Hands-On Large Language Models" by Jay Alammar and Maarten Grootendorst (O'Reilly, September 2024). Visually-oriented practical guide covering the full LLM stack: tokenization, embeddings, transformer internals, classification, topic modeling, RAG, multimodal LLMs, and fine-tuning (SFT, DPO, contrastive).

Pages created: [[Source: Hands-On Large Language Models]], [[Text Embeddings and Semantic Search]], [[Contrastive Learning]], [[BERTopic and Topic Modeling]], [[Multimodal LLMs]], [[Text Classification with LLMs]], [[Jay Alammar]], [[Maarten Grootendorst]], [[LangChain]], [[Hugging Face]]

---

## [2026-04-06] ingest | Inference Engineering

Ingested "Inference Engineering" by Philip Kiely (Baseten Books, January 2026). Comprehensive practitioner's guide to the full inference stack: runtime optimization, multi-cluster infrastructure, developer tooling. Covers GPU hardware, quantization formats, speculative decoding variants, disaggregated serving, and multi-cloud Kubernetes. Knowledge cutoff: January 2026.

Pages created: [[Source: Inference Engineering]], [[Inference Hardware]], [[Model Parallelism for Inference]], [[Disaggregated Serving]], [[Inference Serving Infrastructure]], [[Multimodal Inference]], [[vLLM]], [[SGLang]], [[TensorRT-LLM]], [[NVIDIA Dynamo]]

---

## [2026-04-06] ingest | CUDA for Deep Learning

Ingested "CUDA for Deep Learning" by Elliot Arledge (Manning MEAP). Book covers CUDA programming from first principles through transformer inference. Chapters available in this edition: 1 (CUDA basics), 2 (first kernel), 3 (naive kernels: GEMM, softmax, convolutions, pooling), 4 (MLP training at 6 abstraction levels from PyTorch to cuBLAS).

Pages created: [[Source: CUDA for Deep Learning]], [[CUDA Programming Model]], [[GPU Memory Hierarchy]], [[CUDA Kernels for Deep Learning]], [[NVIDIA and CUDA Ecosystem]]

---

## [2026-04-06] ingest | Vizuara Visual AI Book

Ingested "A Complete Visual Guide to Mastering Modern AI & LLMs" by Vizuara. 400+ page book covering 13 chapters from neural networks through production inference.

Pages created: [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]], [[Neural Networks]], [[Transformer Architecture]], [[DeepSeek Architecture]], [[Distributed Training]], [[Reasoning Models]], [[Modern LLM Architectures]], [[Retrieval-Augmented Generation]], [[Model Context Protocol]], [[Small Language Models]], [[AI Agents]], [[Inference Optimization]], [[Vizuara]], [[Claude Code]], [[DeepSeek]]

---

## [2026-04-06] ingest | Designing Data-Intensive Applications

Ingested "Designing Data-Intensive Applications" by Martin Kleppmann (O'Reilly, 2017). The definitive reference on distributed systems and data engineering. Covers storage engines, data models, encoding, replication, partitioning, transactions, distributed system faults, consistency/consensus, batch processing, stream processing, and data integration.

Pages created: [[Source: Designing Data-Intensive Applications]], [[Storage Engines]], [[Data Encoding]], [[Data Replication]], [[Distributed Systems Fundamentals]], [[Database Transactions]], [[Stream and Batch Processing]], [[Data Models and Query Languages]], [[Martin Kleppmann]]

---

## [2026-04-06] ingest | Web articles batch (8 sources)

Ingested 8 web articles in parallel: The Annotated Transformer (Sasha Rush), ML Interviews Book (Chip Huyen), Aman AI Interview Primer, LLM Architecture Gallery (Sebastian Raschka), Three Major Singularity Schools (Yudkowsky), Journey to the Stack, FSDL 2022 Deployment Lecture, and Aleksa Gordic's matmul anatomy article.

Pages created: [[Source: The Annotated Transformer]], [[Source: Machine Learning Interviews Book]], [[Source: AI Interview Primer]], [[Source: LLM Architecture Gallery]], [[Source: Three Major Singularity Schools]], [[Source: Journey to the Stack]], [[Source: FSDL 2022 Lecture 5 - Deployment]], [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]]

Concepts created: [[Classical ML Algorithms]], [[Regularization]], [[Bias-Variance Tradeoff]], [[Statistics Fundamentals]], [[AB Testing]], [[Class Imbalance]], [[Call Stack]], [[GEMM and Matmul Optimization]], [[AI Safety]], [[Technological Singularity]]

Entities created: [[Sasha Rush]], [[Sebastian Raschka]], [[Aleksa Gordic]], [[Eliezer Yudkowsky]]

Concepts updated: [[Transformer Architecture]] (sinusoidal PE, √d_k scaling, subspace intuition), [[Modern LLM Architectures]] (MHA→GQA→MLA evolution, MoE patterns, QK-Norm, NoPE), [[AI Application Architecture]] (prototype-first philosophy, serverless, deployment spectrum), [[CUDA Kernels for Deep Learning]] (Hopper/TMA), [[GPU Memory Hierarchy]] (CGMA), [[CUDA Programming Model]] (async memcpy)

---

## [2026-04-06] ingest | Neural Networks are Decision Trees (arXiv 2210.05189)

Ingested arXiv paper proving exact equivalence between any neural network and a decision tree.

Pages created: [[Source: Neural Networks are Decision Trees]]
Concepts updated: [[Neural Networks]] (NN-DT equivalence section)

---

## [2026-04-06] ingest | What Every Programmer Should Know About Memory (Drepper)

Ingested Ulrich Drepper's 2007 canonical reference on CPU memory subsystems.

Pages created: [[Source: What Every Programmer Should Know About Memory]], [[CPU Memory Architecture]]
Concepts updated: [[GPU Memory Hierarchy]] (NUMA parallels), [[CUDA Programming Model]] (shared memory as managed L1)

---

## [2026-04-06] ingest | Programming Massively Parallel Processors (Kirk/Hwu)

Ingested the canonical CUDA textbook by David Kirk and Wen-mei Hwu.

Pages created: [[Source: Programming Massively Parallel Processors]], [[Parallel Patterns in CUDA]], [[Floating Point in GPU Computing]], [[David Kirk]], [[Wen-mei Hwu]]
Concepts updated: [[CUDA Programming Model]] (warp scheduling, transparent scalability), [[GPU Memory Hierarchy]] (CGMA ratio, tiling)

---

## [2026-04-06] ingest | Machine Learning Systems (Reddi et al.)

Ingested the open ML systems textbook by Vijay Janapa Reddi et al. (Harvard/edX).

Pages created: [[Source: Machine Learning Systems]], [[ML Deployment Spectrum]], [[ML Lifecycle and AI Workflow]], [[Data Engineering for ML]], [[Load Balancing]], [[Model Optimization]], [[Scaling Laws]]

---

## [2026-04-06] ingest | The Metamorphosis of Prime Intellect (Roger Williams)

Ingested Roger Williams' 1994 AI alignment fiction novel.

Pages created: [[Source: The Metamorphosis of Prime Intellect]], [[Roger Williams]]
Concepts updated: [[AI Safety]] (specification gaming section, Zeroth Law problem), [[Technological Singularity]] (fictional exploration section)

---

## [2026-04-06] ingest | The Accidental CTO (Subhash Choudhary)

Ingested Subhash Choudhary's narrative guide to scaling Dukaan from one server to a global edge network.

Pages created: [[Source: The Accidental CTO]], [[Database Replication]], [[Caching Strategies]], [[CAP Theorem and Consistency Models]], [[Message Queues and Kafka]], [[Microservices Architecture]]

---

## [2026-04-06] ingest | The Annotated Turing (Petzold)

Ingested Charles Petzold's annotated edition of Turing's 1936 paper.

Pages created: [[Source: The Annotated Turing]], [[Turing Machines]], [[Computability Theory]], [[Alan Turing]], [[Charles Petzold]]

---

## [2026-04-06] init | Wiki bootstrapped

Wiki initialized at `~/personal/wiki`.

Directories created: `raw/`, `concepts/`, `entities/`, `personal/`, `sources/`

Files created: `CLAUDE.md`, `index.md`, `log.md`, `overview.md`

Git initialized on `main` branch.

Domain: personal (goals, health, journal), research (CS, papers, articles), reading notes.

---

## [2026-04-07] update | Maps of Content and goals page

Created four new pages: three Maps of Content (MOCs) providing narrative navigation through the major knowledge clusters, and a goals page for the personal section.

MOCs are guided tours - each section explains how concepts connect and provides curated wikilinks. They cross-reference each other as an entry point system.

Pages created: [[moc-llm-stack]], [[moc-gpu-cuda]], [[moc-ml-systems]], [[goals]]
Pages updated: [[index]]

---

## [2026-04-09] update | Wiki structural improvements

Merged duplicate pages [[Finetuning]] and [[LLM Fine-Tuning]] into a single definitive page. The merged page integrates: when-to-finetune decision framework, memory bottleneck analysis (16P bytes formula), numerical format comparison table, model merging techniques (LERP/TIES/DARE), finetuning tactics, and all PEFT variants (LoRA, QLoRA, adapters, prefix/prompt tuning).

Pages deleted: [[Finetuning]]
Pages updated: [[LLM Fine-Tuning]] (merged), [[index]] (page count 130 → 133)

Evaluated Graphify and StixDB for integration. Graphify installed; StixDB skipped (Obsidian graph + existing search.py already solve the problems it targets). Graphify run pending.

# Wiki Index

A catalog of all pages in this wiki. Updated on every ingest.

*Last updated: 2026-04-07 | Total pages: 133*

---

## Meta
| Page | Summary | Tags |
|------|---------|------|
| [[overview]] | Wiki entry point - purpose, categories, navigation | meta |

## Concepts
| Page | Summary | Tags |
|------|---------|------|
| [[Neural Networks]] | Neurons, backprop, activation functions, training loop | concept, cs, neural-networks |
| [[Transformer Architecture]] | BPE tokenization, self-attention, GPT, sampling strategies | concept, cs, llm, transformers |
| [[Tokenization]] | BPE, WordPiece, SentencePiece - converting text to token IDs | concept, cs |
| [[LLM Pretraining]] | Next-token prediction, training loop, decoding strategies, cross-entropy | concept, cs |
| [[LLM Fine-Tuning]] | When to fine-tune, memory math, SFT, DPO, RLHF, LoRA, QLoRA, model merging, tactics | concept, cs, llm, finetuning |
| [[LoRA]] | Low-rank weight decomposition for parameter-efficient fine-tuning | concept, cs |
| [[Prompt Engineering]] | Zero/few-shot, CoT, self-consistency, tree-of-thought, defensive prompting | concept, cs |
| [[LLM Evaluation]] | Perplexity, AI-as-a-judge, Elo ratings, evaluation pipeline design | concept, cs |
| [[Dataset Engineering]] | Data quality, synthesis, distillation, annotation, deduplication, scaling laws | concept, cs |
| [[AI Application Architecture]] | Guardrails, routers, caches, agent patterns, feedback loops, observability | concept, cs |
| [[Text Embeddings and Semantic Search]] | Dense retrieval, bi-encoders, cross-encoders, vector DBs, SBERT | concept, cs |
| [[Contrastive Learning]] | MNR loss, hard negatives, SimCSE, TSDAE, CLIP training paradigm | concept, cs |
| [[BERTopic and Topic Modeling]] | c-TF-IDF, UMAP, HDBSCAN clustering for neural topic modeling | concept, cs |
| [[Multimodal LLMs]] | ViT, CLIP, BLIP-2, Q-Former - extending transformers to vision | concept, cs |
| [[Text Classification with LLMs]] | BERT fine-tuning, SetFit few-shot, generative classifiers, NER | concept, cs |
| [[DeepSeek Architecture]] | MLA (16x KV reduction), MoE, MTP, FP8 training - DeepSeek-V3 | concept, cs, llm, moe |
| [[Distributed Training]] | 5D parallelism: data, tensor, pipeline, sequence, expert | concept, cs, training, infrastructure |
| [[Reasoning Models]] | Chain-of-thought, RLHF, GRPO (PPO alternative), test-time compute | concept, cs, llm, rlhf |
| [[Modern LLM Architectures]] | GPT, LLaMA, MoE, Mamba/SSM, multimodal, DiT survey | concept, cs, llm, moe |
| [[Retrieval-Augmented Generation]] | Embeddings, vector search, chunking, reranking, hybrid retrieval | concept, cs, llm, rag |
| [[Model Context Protocol]] | Universal AI-tool integration standard (N+M vs N*M) | concept, cs, agents |
| [[Small Language Models]] | Distillation, quantization, pruning, LoRA, speculative decoding | concept, cs, llm, efficiency |
| [[AI Agents]] | ReAct loop, tool use, memory, planning, multi-agent systems | concept, cs, llm, agents |
| [[Inference Optimization]] | KV cache, PagedAttention, continuous batching, speculative decoding, quantization | concept, cs, llm, inference |
| [[Inference Hardware]] | GPU generations (H100/B200), NVLink, MIG, ops:byte ratio, non-NVIDIA alternatives | concept, cs, inference |
| [[Model Parallelism for Inference]] | Tensor, Expert, Pipeline parallelism - when to use each for LLM serving | concept, cs, inference |
| [[Disaggregated Serving]] | Prefill/decode separation (xPyD), NVIDIA Dynamo, KV cache transfer | concept, cs, inference, llm |
| [[Inference Serving Infrastructure]] | Kubernetes autoscaling, cold starts, multi-cloud, cost modeling, canary deploys | concept, cs, inference |
| [[Multimodal Inference]] | VLMs, ASR, TTS, image generation (diffusion), video generation | concept, cs, inference, multimodal |
| [[CUDA Programming Model]] | Host/device model, thread hierarchy (grids/blocks/warps), kernel launches | concept, cs |
| [[GPU Memory Hierarchy]] | Registers, shared memory, L1/L2 cache, global memory - speed vs. capacity tradeoffs | concept, cs |
| [[CUDA Kernels for Deep Learning]] | GEMM, softmax, convolution, MLP training, cuBLAS integration | concept, cs |
| [[GEMM and Matmul Optimization]] | CGMA ratio, tiling, register blocking, Hopper TMA/tensor cores, near-SOTA kernel design | concept, cs, cuda, gpu |
| [[Parallel Patterns in CUDA]] | Reduction, scan, stencil, histogram - parallel building blocks and their GPU implementations | concept, cs, cuda |
| [[Floating Point in GPU Computing]] | IEEE 754 representation, rounding modes, NaN handling, precision tradeoffs in ML | concept, cs, cuda |
| [[CPU Memory Architecture]] | DRAM physics, cache design (SRAM, associativity, write policies), TLB, NUMA, prefetching | concept, cs, systems |
| [[Classical ML Algorithms]] | Linear/logistic regression, SVMs, decision trees, random forests, k-NN, k-means, naive Bayes | concept, cs, ml |
| [[Regularization]] | L1/L2/ElasticNet, dropout, early stopping, data augmentation - underfitting vs overfitting | concept, cs, ml |
| [[Bias-Variance Tradeoff]] | Decomposition of generalization error, overfitting, underfitting, model complexity | concept, cs, ml |
| [[Statistics Fundamentals]] | Distributions, CLT, hypothesis testing, p-values, confidence intervals, MLE | concept, cs, statistics |
| [[AB Testing]] | Two-sample tests, power analysis, multiple comparisons, experiment design, online metrics | concept, cs, statistics |
| [[Class Imbalance]] | SMOTE, class weights, threshold tuning, precision-recall tradeoff, imbalance detection | concept, cs, ml |
| [[Call Stack]] | Stack frames, return addresses, registers, function call conventions in x86 | concept, cs, systems |
| [[AI Safety]] | Alignment, scalable oversight, interpretability, risk models (misalignment/misuse/structural) | concept, research, ai-safety |
| [[Technological Singularity]] | Three schools: Accelerating Change, Event Horizon, Intelligence Explosion (Yudkowsky's taxonomy) | concept, research, philosophy, ai-safety |
| [[Turing Machines]] | Formal model of computation: tape, head, states, transition function, universality | concept, cs, theory |
| [[Computability Theory]] | Decidability, halting problem, Church-Turing thesis, Godel incompleteness, complexity classes | concept, cs, theory |
| [[Scaling Laws]] | Compute-optimal training (Chinchilla), data-model tradeoffs, emergent capabilities | concept, cs, llm |
| [[Model Optimization]] | Pruning (unstructured/structured), quantization (PTQ/QAT), knowledge distillation | concept, cs, ml |
| [[ML Deployment Spectrum]] | Cloud, edge, mobile, TinyML - hardware constraints, latency/power/cost tradeoffs | concept, cs, ml-systems |
| [[ML Lifecycle and AI Workflow]] | Problem definition, data collection, training, evaluation, deployment, monitoring (6 stages) | concept, cs, ml-systems |
| [[Data Engineering for ML]] | Data pipelines, ETL, feature stores, data versioning, quality checks for ML | concept, cs, ml-systems |
| [[Load Balancing]] | Round-robin, least connections, consistent hashing, health checks, horizontal scaling | concept, cs, systems |
| [[Database Replication]] | WAL streaming, master-replica, read/write split, replication lag - practical Postgres perspective | concept, cs, databases |
| [[Caching Strategies]] | Redis, read-through, write-through, TTL, event-driven invalidation, cache stampede | concept, cs, systems |
| [[CAP Theorem and Consistency Models]] | CP vs AP, eventual consistency, linearizability, PACELC, consistency spectrum | concept, cs, distributed-systems |
| [[Microservices Architecture]] | Strangler Fig pattern, service discovery, bounded contexts, decomposition from monolith | concept, cs, systems |
| [[Message Queues and Kafka]] | Topics, partitions, consumer groups, CDC (Debezium), at-least-once vs exactly-once semantics | concept, cs, systems |
| [[Docker and Containers]] | Images, Dockerfiles, containers vs VMs, multi-stage builds, container networking | concept, cs, systems |
| [[Kubernetes]] | Pods, Deployments, Services, Ingress, HPA - orchestrating containerized workloads at scale | concept, cs, systems |
| [[MLOps]] | Production ML operations: monitoring, drift detection, retraining pipelines, CI/CD for models | concept, cs, ml-systems |
| [[AI Frameworks]] | PyTorch vs TensorFlow vs JAX - design philosophy, ecosystem, training and inference tradeoffs | concept, cs, ml-systems |
| [[AI Hardware Acceleration]] | ASICs, FPGAs, TPUs, dataflow architectures - beyond GPU for ML workloads | concept, cs, ml-systems |
| [[ML Benchmarking]] | MLPerf methodology, metrics, benchmark suites for training and inference | concept, cs, ml-systems |
| [[ML Security and Adversarial Attacks]] | Adversarial examples, evasion/poisoning/model extraction attacks, defenses | concept, cs, ml-systems |
| [[Responsible AI]] | Fairness, bias mitigation, explainability, governance, AI ethics frameworks | concept, cs, ml-systems |
| [[Robust AI]] | Hardware fault tolerance, distribution shift, adversarial robustness in deployed systems | concept, cs, ml-systems |
| [[Sustainable AI]] | Environmental cost of ML training and inference, carbon accounting, green AI | concept, cs, ml-systems |
| [[On-Device Learning and Federated Learning]] | Edge model adaptation, federated learning, privacy-preserving collaborative training | concept, cs, ml-systems |
| [[Compound AI Systems and AGI]] | Multi-model pipelines, agent ensembles, arguments about AGI timelines and definitions | concept, cs, llm |
| [[CI/CD and GitOps]] | GitHub Actions, GitOps workflows, Argo CD, infrastructure as code for ML pipelines | concept, cs, systems |
| [[Staging Environments and Deployment Pipelines]] | Environment parity, data sanitization, blue-green deploys, feature flags | concept, cs, systems |
| [[Content Delivery Networks]] | CDN architecture, edge caching, S3 origin, CloudFront, cache invalidation strategies | concept, cs, systems |
| [[Edge Computing and Anycast]] | Anycast IP routing, global Kubernetes clusters, regional edge presence, latency optimization | concept, cs, systems |
| [[Elasticsearch and Search]] | Inverted index, text analysis pipeline, relevance scoring, BM25, hybrid search | concept, cs, systems |
| [[Storage Engines]] | B-trees, LSM-trees, SSTables, column-oriented storage, data warehousing | concept, cs, databases |
| [[Data Encoding]] | Thrift, Protocol Buffers, Avro, JSON, schema evolution, REST/RPC, message passing | concept, cs, databases |
| [[Data Replication]] | Leader/follower, multi-leader, leaderless (Dynamo-style), quorums, consistency guarantees | concept, cs, databases, distributed-systems |
| [[Distributed Systems Fundamentals]] | CAP theorem, consistency models, consensus (Raft/Paxos), partitioning, distributed transactions | concept, cs, databases, distributed-systems |
| [[Database Transactions]] | ACID, isolation levels, snapshot isolation, SSI, 2PL, write skew, serializable execution | concept, cs, databases |
| [[Stream and Batch Processing]] | MapReduce, Spark, Flink, Kafka, CDC, event sourcing, lambda/kappa architectures | concept, cs, databases, data-engineering |
| [[Data Models and Query Languages]] | Relational, document, graph models; SQL, Cypher, SPARQL; schema-on-read vs schema-on-write | concept, cs, databases |
| [[moc-llm-stack]] | Guided narrative tour of the full LLM pipeline: foundation → pretraining → fine-tuning → serving | concept, cs, llm, moc |
| [[moc-gpu-cuda]] | Learning path through GPU/CUDA: programming model → memory hierarchy → kernels → inference | concept, cs, cuda, gpu, moc |
| [[moc-ml-systems]] | Narrative MOC for production ML: lifecycle → data → training → deployment → ops → ethics | concept, cs, ml-systems, moc |

## Entities
| Page | Summary | Tags |
|------|---------|------|
| [[Chip Huyen]] | AI engineer, author of AI Engineering and Designing ML Systems | entity, person |
| [[Jay Alammar]] | Co-author Hands-On LLMs, creator of The Illustrated Transformer blog series | entity, person |
| [[Maarten Grootendorst]] | Co-author Hands-On LLMs, creator of BERTopic | entity, person |
| [[Vizuara]] | AI education company, visual ML/AI explainers | entity, tool |
| [[Claude Code]] | Anthropic's agentic terminal coding assistant | entity, tool, agents |
| [[DeepSeek]] | Chinese AI company, frontier models at low training cost | entity, cs, llm |
| [[NVIDIA and CUDA Ecosystem]] | cuBLAS, cuDNN, CUTLASS, NCCL, nvcc - the GPU software stack | entity, tool, cs |
| [[Hugging Face]] | Hub for open models; transformers, sentence-transformers, peft, trl libraries | entity, tool |
| [[LangChain]] | LLM application framework: chains, memory, agents, ReAct, LCEL | entity, tool |
| [[vLLM]] | Most popular open-source LLM inference engine, broadest model/hardware support | entity, tool, cs, inference |
| [[SGLang]] | Open-source inference engine, strong for MoE models (xAI's engine of choice) | entity, tool, cs, inference |
| [[TensorRT-LLM]] | NVIDIA's inference engine, highest performance, steepest learning curve | entity, tool, cs, inference |
| [[NVIDIA Dynamo]] | Orchestration layer for large-scale disaggregated serving (100B+ params) | entity, tool, cs, inference |
| [[Sasha Rush]] | NLP researcher, Harvard/Cornell; author of The Annotated Transformer; creator of Minimax | entity, person, cs |
| [[Sebastian Raschka]] | ML researcher and author; Build a Large Language Model (From Scratch), LLM Architecture Gallery | entity, person, cs |
| [[Aleksa Gordic]] | ML researcher and educator; NVIDIA GPU / matmul kernel explainer series | entity, person, cs |
| [[Eliezer Yudkowsky]] | AI safety researcher; co-founder of MIRI; author of the Sequences and Three Major Singularity Schools | entity, person, ai-safety |
| [[David Kirk]] | NVIDIA Chief Scientist (2001-2010); co-author of Programming Massively Parallel Processors | entity, person, cs |
| [[Wen-mei Hwu]] | UIUC professor, later NVIDIA Distinguished Scientist; co-author of Programming Massively Parallel Processors | entity, person, cs |
| [[Martin Kleppmann]] | Distributed systems researcher; author of Designing Data-Intensive Applications | entity, person, cs |
| [[Alan Turing]] | Mathematician who defined computability, invented the Turing Machine, and founded theoretical computer science | entity, person, cs, theory |
| [[Charles Petzold]] | Author and annotator; The Annotated Turing - guide to Turing's 1936 paper | entity, person, cs |
| [[Roger Williams]] | Author of The Metamorphosis of Prime Intellect; cult AI safety fiction reference | entity, person, fiction |
| [[Vijay Janapa Reddi]] | Harvard professor, TinyML pioneer; lead author of Machine Learning Systems textbook | entity, person, cs |

## Personal
| Page | Summary | Tags |
|------|---------|------|
| [[goals]] | Samit's current focus, learning goals, projects, reading queue, long-term direction | personal, goal |

## Sources
| Page | Summary | Tags |
|------|---------|------|
| [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] | Vizuara's 400+ page visual AI book, 13 chapters from neurons to vLLM | source, cs, llm |
| [[Source: Build a Large Language Model (From Scratch)]] | Manning book by Sebastian Raschka - GPT-2 from scratch: tokenization through LoRA | source, cs, reading |
| [[Source: Hands-On Large Language Models]] | O'Reilly book by Alammar/Grootendorst - practical LLMs with visual intuition | source, cs, reading |
| [[Source: AI Engineering]] | O'Reilly book by Chip Huyen - building production apps on foundation models | source, cs, reading |
| [[Source: Inference Engineering]] | Baseten Books by Philip Kiely - full inference stack from CUDA kernels to multi-cloud | source, cs, inference |
| [[Source: CUDA for Deep Learning]] | Manning MEAP book by Elliot Arledge - GPU programming from vectorAdd to transformer inference | source, cs, reading |
| [[Source: Programming Massively Parallel Processors]] | Canonical CUDA textbook by Kirk/Hwu - thread hierarchy, memory optimization, CGMA, parallel patterns | source, cs, cuda, reading |
| [[Source: What Every Programmer Should Know About Memory]] | Ulrich Drepper's 2007 reference on DRAM, caches, TLBs, NUMA, and memory optimization | source, cs, systems |
| [[Source: Designing Data-Intensive Applications]] | Martin Kleppmann's O'Reilly book - storage engines, replication, consensus, stream processing | source, cs, databases, reading |
| [[Source: The Annotated Transformer]] | Sasha Rush's line-by-line PyTorch walkthrough of "Attention Is All You Need" | source, cs, llm |
| [[Source: Machine Learning Interviews Book]] | Chip Huyen's free guide for ML job seekers - gap identification and structured preparation | source, cs, reading |
| [[Source: AI Interview Primer]] | Aman AI breadth-first reference covering classical ML, stats, probability for interviews | source, cs, ml |
| [[Source: LLM Architecture Gallery]] | Sebastian Raschka's visual reference of 60+ decoder-only LLMs with standardized fact sheets | source, cs, llm |
| [[Source: Three Major Singularity Schools]] | Yudkowsky's 2007 essay distinguishing Accelerating Change, Event Horizon, and Intelligence Explosion | source, research, philosophy, ai-safety |
| [[Source: Journey to the Stack]] | Gustavo Duarte's x86 deep-dive into call stacks, stack frames, and function call mechanics | source, cs, systems |
| [[Source: FSDL 2022 Lecture 5 - Deployment]] | Full Stack Deep Learning lecture on prototype-to-production ML deployment progression | source, cs, inference |
| [[Source: Inside NVIDIA GPUs - Anatomy of High Performance Matmul Kernels]] | Aleksa Gordic's deep dive into Hopper matmul: PTX/SASS, warp tiling, TMA, tensor cores | source, cs, cuda |
| [[Source: Neural Networks are Decision Trees]] | arXiv paper proving exact equivalence between any neural network and a decision tree | source, cs, research |
| [[Source: Machine Learning Systems]] | Reddi et al. open textbook covering the full ML systems stack from hardware to ethics | source, cs, ml-systems, reading |
| [[Source: The Metamorphosis of Prime Intellect]] | Roger Williams' 1994 novel - canonical AI safety fiction, specification gaming at superintelligent scale | source, fiction, ai-safety |
| [[Source: The Accidental CTO]] | Subhash Choudhary's account of scaling Dukaan from one $5 server to a global edge network | source, cs, systems, reading |
| [[Source: The Annotated Turing]] | Charles Petzold's annotated edition of Turing's 1936 paper, with full mathematical context | source, cs, theory, reading |

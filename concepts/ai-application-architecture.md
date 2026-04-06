---
title: AI Application Architecture
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 2
---

# AI Application Architecture

Production AI applications are not a single model API call. They are layered systems that enhance context, enforce safety constraints, route requests, manage latency, and close feedback loops. This page describes the canonical architecture for LLM-based applications and the purpose of each layer.

Primary source: [[Source: AI Engineering]] (Chapter 10), which frames production architecture as five sequential enhancement steps. [[Source: FSDL 2022 Lecture 5 - Deployment]] contributes the prototype-first development philosophy and model deployment staging.

## Prototype-First Development Philosophy

Before investing in production architecture, validate that the product is worth building. The recommended progression from [[Source: FSDL 2022 Lecture 5 - Deployment]]:

1. **Interactive prototype** - Build in one day using Gradio, Streamlit, or HuggingFace Spaces. Goal: get real feedback as fast as possible, not polished code.
2. **Model-as-service** - Separate the model from the UI as an independent HTTP microservice. This is the right architecture for most products.
3. **Scaling** - Add concurrency, batching, quantization, and horizontal scaling when traffic demands it.
4. **Edge** - Only when cloud serving is genuinely infeasible (unreliable connectivity, strict data security, latency requirements already exhausted).

The key discipline is not to optimize prematurely. A prototype that ships and gets feedback is more valuable than production-grade infrastructure for a product nobody uses.

## Model Deployment Patterns

### Model-as-Service vs. Model-in-Service

Two ways to integrate a model into a web application:

**Model-in-Service**: The model is packaged directly inside the web server process.
- Problems: language incompatibility (Python model in a Go/Java service), resource conflicts (web workers and GPU competing), different scaling needs (web tier scales to traffic; model tier scales to compute).

**Model-as-Service**: The model is deployed as an independent HTTP microservice, called by the web server.
- Advantages: language isolation, failure isolation, hardware-specific optimization (the model service gets a GPU; the web service does not), reuse across multiple products.
- "Model as a service is still the sweet spot for most ML-powered products." - Josh Tobin, FSDL 2022

### Batch Prediction

An alternative to real-time serving: run predictions on a schedule, store results in a database, serve from the DB.

- Best for: when predictions can be computed ahead of time (recommendation systems, risk scoring, content moderation queues)
- Advantages: simple architecture, proven at scale, no latency requirements at read time
- Limitations: predictions are stale (cannot reflect the latest user context), impractical when the universe of inputs is very large or highly dynamic

Batch prediction is not a stepping stone - it is the right architecture for many use cases.

## Deployment Targets

### Serverless

AWS Lambda-style execution: auto-scaling, pay-per-compute, zero ops overhead.

- Start here for development and low-traffic phases: "Start with serverless! It's well worth the time saved." - FSDL 2022
- Limitations: package size limits, cold start latency, CPU-only (no GPU access in standard serverless)
- Cold starts are a significant concern for interactive products - a scale-to-zero instance has visible latency on first request

### Managed ML Platforms

AWS SageMaker and equivalents: managed inference endpoints with standard format support.

- Easier integration for standard model formats vs. raw infrastructure
- 50-100% more expensive than equivalent EC2 instances - the premium pays for operational simplicity
- Appropriate when engineering bandwidth is the bottleneck, not cost

### Raw Kubernetes

Full control, full responsibility. Appropriate once traffic justifies the operational overhead. See [[Inference Serving Infrastructure]] for Kubernetes-specific patterns.

### Edge Deployment

Deploy model weights and runtime to the end device (mobile, browser, IoT).

- Only appropriate when: unreliable or absent internet connectivity, strict data security/privacy requirements, or cloud serving cannot meet latency requirements after exhausting optimization options
- Frameworks: TensorRT, CoreML, MLKit, PyTorch Mobile, TFLite, TensorFlow JS, Apache TVM
- Efficiency techniques specific to edge: quantization, distillation, MobileNet-style architectures (small, depthwise-separable convolutions)
- See [[Small Language Models]] for distillation and quantization techniques

## The Five-Layer Architecture

### Step 1: Enhance Context

Before sending a query to a model, augment it with relevant information the model needs to answer accurately:

- **Retrieval-Augmented Generation ([[Retrieval-Augmented Generation]])**: Fetch relevant documents, passages, or data and inject them into the prompt
- **Conversation history**: Maintain and inject prior turns in the conversation
- **User profile / personalization data**: Preferences, history, account state
- **Tool outputs**: For agentic workflows, inject results from prior tool calls

Context enhancement is the first and often highest-ROI intervention. A model with the right information in context usually outperforms a finetuned model without it.

### Step 2: Guardrails

Guardrails intercept both inputs and outputs to enforce safety, quality, and compliance constraints.

**Input guardrails**:
- **PII detection**: Identify and mask personal information (phone numbers, addresses, ID numbers) before sending to external model APIs. Use a PII reverse dictionary to unmask in the response.
- **Prompt injection detection**: Flag inputs that appear to attempt instruction hijacking
- **Content policy filtering**: Block queries that violate acceptable use policies
- **Intent classification**: Route or reject queries based on detected intent

**Output guardrails**:
- **Empty response detection**: Catch when the model returns nothing when it should
- **Hallucination detection**: Check factual claims against retrieved context or a knowledge base
- **Format validation**: Verify structured outputs (JSON, SQL) are well-formed and schema-compliant
- **Policy compliance**: Check for content policy violations in the model's response
- **PII in outputs**: Detect if the model regurgitates PII from context

**Guardrail implementation**: Separate lightweight models or rule-based classifiers that run in parallel with or before/after the main model call. Adding guardrails introduces latency — optimize for the specific failure modes relevant to your application.

**Reliability vs. latency tradeoff**: More guardrails = safer but slower. Some teams run guardrails asynchronously for non-blocking checks.

### Step 3: Model Router and Gateway

**Router**: Directs different queries to different models based on cost, latency, or capability requirements.
- **Intent classifiers**: Identify query type and route to the appropriate specialized model
- **Complexity routing**: Send simple queries to cheap/fast models; complex queries to expensive/capable models
- **Cost optimization**: Use cheaper models for high-volume, low-stakes queries

**Gateway**: A unified interface layer that sits in front of multiple model providers.
- Abstracts away provider-specific APIs
- Enforces rate limits, budget limits, and access controls
- Logs all requests and responses for audit and monitoring
- Handles authentication and key management
- Enables fallback routing when a provider is unavailable

### Step 4: Caches

Caching reduces latency and cost by serving repeated or similar queries without hitting the model.

**Exact caching**: Return a cached response for identical prompts. Effective for FAQ-style applications or repeated system prompts.

**Semantic caching**: Return a cached response for semantically similar queries. Uses an embedding model to find near-matches. Higher engineering complexity; appropriate for conversational applications with predictable query patterns.

**Prompt caching**: Model provider feature (Anthropic, OpenAI) — cache the KV computation for long system prompts. Reduces prefill cost significantly for applications with large, stable system prompts.

**Eviction policies**: LRU (least recently used) is the default. For time-sensitive applications, TTL-based eviction prevents serving stale responses.

### Step 5: Agent Patterns

[[AI Agents]] patterns for multi-step, tool-using workflows:
- **Tool use**: Allow the model to call external APIs, run code, query databases
- **Multi-agent orchestration**: Decompose complex tasks across specialized agents
- **Reflection**: Allow the model to critique and revise its own outputs
- **Memory management**: External storage (vector DB, key-value store) for long-term agent state

## Monitoring and Observability

**Logs and traces**: Record every request, response, and intermediate step. Distributed tracing (OpenTelemetry) tracks the full path of a request through the system.

**Metrics**:
- Latency (TTFT, TPOT, end-to-end)
- Throughput (requests/second, tokens/second)
- Cost (tokens consumed, model provider bills)
- Quality (evaluation scores from the eval pipeline)
- Error rates (model failures, guardrail triggers)

**Drift detection**: Monitor for distribution shift between production queries and your evaluation dataset. When production queries diverge, your eval metrics become unreliable.

**Monitoring vs. observability**: Monitoring = watching predefined metrics. Observability = ability to ask arbitrary questions about system behavior from the outside (logs, traces, metrics together).

## AI Pipeline Orchestration

Frameworks for chaining model calls, tool invocations, and data retrieval into coherent workflows:

- **LangChain**: High-level abstractions for chains, agents, and memory. Widely used, rapidly evolving.
- **LlamaIndex**: Focused on retrieval and document processing.
- **Custom orchestration**: For production systems with specific performance requirements, bespoke orchestration often outperforms framework abstractions.

**Chaining**: Sequential calls where the output of one model is the input to the next. Used for multi-step reasoning, summarization pipelines, and structured extraction.

**Components definition**: Explicitly define reusable, testable components (retrievers, generators, validators) rather than monolithic pipeline scripts.

## User Feedback Design

The feedback loop that enables continuous improvement.

**Conversational feedback signals** (implicit):
- **Early termination**: User abandons session — likely dissatisfied
- **Regeneration**: User asks the model to try again — output quality issue
- **Error correction**: User corrects the model — factual or format error
- **Sentiment**: Positive/negative language in follow-up turns
- **Conversation length**: Longer conversations may indicate engagement or frustration
- **Language diversity**: Sudden switch to another language may signal dissatisfaction

**Explicit feedback**:
- Thumbs up/down — low friction, coarse signal
- Star ratings — finer-grained but lower response rate
- Free-text feedback — highest quality, lowest volume

**Feedback design principles**:
- Collect feedback at natural breakpoints, not mid-task
- Minimize friction — every additional click reduces response rate
- Avoid leading questions that bias responses
- **Leniency bias**: Users rate positively when things go fine and only rate negatively when things go very wrong — positive feedback is not necessarily good feedback

**Degenerate feedback loops**: When a model trained on user feedback develops a bias that users then reinforce. Example: a model that learns to give confident-sounding answers gets positive feedback, causing it to become more confident even when wrong.

## Connections

- [[Prompt Engineering]] - system and user prompts are configured at the context enhancement layer
- [[Retrieval-Augmented Generation]] - RAG is the primary context enhancement mechanism
- [[AI Agents]] - agent patterns compose with the broader architecture
- [[LLM Evaluation]] - monitoring uses the same metrics as offline evaluation
- [[Inference Optimization]] - the serving layer of the architecture (model router decisions, caching) directly interacts with inference optimization
- [[Inference Serving Infrastructure]] - Kubernetes, batching, horizontal scaling, canary deploys
- [[Small Language Models]] - distillation and quantization for edge and CPU-only deployment
- [[Source: AI Engineering]] - Chapter 10
- [[Source: FSDL 2022 Lecture 5 - Deployment]] - prototype-first philosophy, deployment patterns, serverless guidance

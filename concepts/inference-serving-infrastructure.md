---
title: Inference Serving Infrastructure
tags: [concept, cs, inference, infrastructure, kubernetes]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Inference Serving Infrastructure

Production inference requires more than a fast GPU instance. Scaling from one GPU to thousands across regions and clouds introduces distinct infrastructure problems at each level.

## Containerization

**Docker containers** package inference code + dependencies into reproducible, portable artifacts. Essential because inference dependency chains (CUDA version, PyTorch, inference engine, system packages) are long, fragile, and constantly changing.

Container layers for inference:
- **Base image**: start from official vLLM, SGLang, or TensorRT-LLM images rather than building from scratch
- **Additional layers**: application code, config, pinned Python dependencies
- **Container layer**: ephemeral; lost on termination

**Pinning versions** is non-negotiable. New model releases often require nightly/prerelease builds of engines; these should be stabilized and rebuilt on stable releases in the days following a model drop.

**NVIDIA NIMs** (Inference Microservices): pre-built Docker containers for popular model+GPU combinations. Good starting point or reference architecture; less flexible than custom builds for edge cases.

## Autoscaling

Goal: always enough replicas to serve traffic within latency SLAs, never excess idle GPUs.

**Kubernetes** orchestrates replicas across a cluster (control plane + worker planes). Two scaling signals:
- **Traffic-based**: proactive; scales before utilization climbs
- **Utilization-based**: lagging indicator; use in combination

Key configuration parameters:
- `min_replicas`: floor for always-on availability
- `max_replicas`: capacity ceiling
- `autoscaling_window`: how long to average signal over
- `scale_down_delay`: guard against premature scale-down during spikey traffic
- `concurrency_target`: how many simultaneous requests per replica

### Batching

| Strategy | Description |
|----------|-------------|
| Static | Wait for full batch; high latency for early requests |
| Dynamic | Wait for full batch OR timeout |
| Continuous (in-flight) | Token-level; swap requests in as slots free; lowest latency |

vLLM, SGLang, and TensorRT-LLM all implement continuous batching. Batch size is a latency-throughput tradeoff: larger batches = more throughput, worse per-user latency.

### Cold Starts

Four components of cold start time:
1. **GPU procurement**: cloud provider speed; partly negotiated in contracts
2. **Image loading**: function of image size (minimize dependencies) and network bandwidth
3. **Model loading**: weights are huge (hundreds of GB); load from within-datacenter cache rather than Hugging Face or S3 for GB/s bandwidth
4. **Engine startup**: vLLM/SGLang start fast; TensorRT-LLM requires compilation (minutes) - cache built engines by GPU type + CUDA version

### Scale to Zero

Valid for: development environments, periodic batch jobs, business-hours-only agents. Not valid for: latency-sensitive apps with unscheduled light traffic - a sign the product isn't ready for dedicated infrastructure.

## Routing and Load Balancing

Routing decisions inform where to send a request (for performance); load balancing evens distribution (for saturation). Both operate at multiple levels in complex systems.

Intelligent routing:
- **KV cache-aware routing**: send to replica with matching prefix in cache - reduces TTFT for repeat prefixes
- **LoRA-aware routing**: send to replica with desired fine-tune weights loaded in memory
- **Sequence-length-aware routing**: don't route a 100K-token request to an already-busy replica

Queuing handles overflow: first-in-first-out as default; priority queues for paid/enterprise traffic tiers.

## Multi-Cloud Capacity Management

Large-scale inference (thousands of GPUs) requires treating compute across cloud providers as a single unified pool.

Architecture:
- **Global control plane**: deployment decisions, global autoscaling, receives event streams from workload planes
- **Workload planes**: per-cluster; handle direct inference traffic, in-cluster scaling, report utilization

GPU procurement tiers:
- **Reserved**: blocks of 100s-1000s of GPUs at discounted long-term rates; baseline capacity
- **On-demand**: individual instances at premium; handles normal peaks
- **Spot**: discounted but pre-emptible; for non-critical overflow

Hyperscalers (AWS, GCP) vs neoclouds (CoreWeave, Nebius) vs resellers: tradeoffs in capacity, SLAs, support, and regional availability.

**Geo-aware load balancing**: ~5 ms per time zone (New York to San Francisco ≈ 15 ms). For latency-sensitive products, run inference close to users. Data sovereignty requirements may further constrain region selection.

**Reliability postures**:
- **Active-active**: multiple regions/clusters all serve live traffic; any failure is seamless
- **Active-passive**: hot standby; traffic cuts over on failure

GPU failure rate: ~1 failure per 50,000 GPU-hours (from Llama 3 training report). A single 8-GPU inference node running full-year exceeds this. Proactive health monitoring, cordon and cycle unhealthy nodes.

## Cost Modeling

Shared API cost: linear with tokens. Dedicated inference cost: function of GPU hours, batch sizing, traffic patterns, sequence lengths, idle time.

Practical approach: calculate total API cost over a long horizon (1+ week), compare to dedicated GPU hours × price + engineering overhead. Per-token reverse engineering from GPU costs is brittle.

## Deployment Strategies

**Blue-green**: two identical environments, instant traffic cutover. Too expensive for GPU workloads (doubles GPU requirements during cutover).

**Canary**: route a small percentage of traffic to new deployment, monitor, gradually increase to 100%. Lower GPU overhead - autoscaling reduces old replicas as new ones absorb traffic.

## Observability

Key metrics: request volume, ISL/OSL distribution, response codes (2XX/4XX/5XX), P50/P90/P99 TTFT and TPS, replica count, GPU/VRAM utilization, queue depth.

Integrate with standard tooling: Grafana, Datadog, PagerDuty. Inference observability cannot be siloed from application observability.

## Client-Side Latency

Often overlooked. TLS handshake adds 10-30 ms before inference starts. For a 300 ms P95 SLA this is 10%+ of the budget. Solutions: session re-use (handled by OpenAI SDK), keep-alive connections.

Streaming protocols: HTTP chunked transfer is sufficient for LLM text. For audio/video:
- **WebSockets**: unstructured real-time data, continuous bi-directional
- **gRPC**: structured service-to-service, bi-directional with schema validation (slightly slower than WebSockets)

Async inference (fire-and-forget with webhook): for batch workloads where latency is irrelevant; enables hour-scale timeouts vs minute-scale for synchronous requests.

## Connections

- [[Inference Hardware]] - GPU procurement, instance types
- [[Inference Optimization]] - runtime optimizations that feed into production configuration
- [[Disaggregated Serving]] - disaggregation as an infrastructure-level concern
- [[Model Parallelism for Inference]] - multi-GPU and multi-node infrastructure
- [[AI Agents]] - compound multi-model pipelines require independent component scaling
- [[Source: Inference Engineering]]

## Sources

- [[Source: Inference Engineering]] - Chapters 7 and introductory sections

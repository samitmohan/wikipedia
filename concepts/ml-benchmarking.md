---
title: ML Benchmarking
tags: [concept, cs, ml-systems, evaluation]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# ML Benchmarking

Systematic evaluation of ML system performance. Benchmarking serves as the feedback loop for performance engineering: without measurement, optimization is guesswork.

## Purpose

- Compare competing approaches objectively
- Track progress over time
- Expose tradeoffs (accuracy vs latency vs energy)
- Prevent overfitting to narrow metrics
- Enable reproducibility

## MLPerf

The de facto standard for ML benchmarking across the stack.

**MLPerf Training**: measures time to train specified models to target accuracy on specified datasets. Benchmarks: ResNet-50 (image classification), BERT (NLP), 3D-UNet (medical imaging), DLRM (recommendation), GPT-3.

**MLPerf Inference**: measures throughput and latency for inference workloads. Two scenarios:
- Offline: maximize throughput (samples/second)
- Server: maintain latency SLA (queries/second at P99 latency target)

**MLPerf Tiny**: extends benchmarks to edge/embedded devices.

**Significance**: submitted results are audited; companies compete to show their hardware/software is most efficient. Drives rapid hardware improvement cycles.

## Benchmarking Granularity

Different evaluation levels answer different questions:

| Level | What it measures | Examples |
|-------|-----------------|---------|
| Operation-level | Single kernel performance | GEMM TFLOPS, memory bandwidth |
| Layer-level | Individual layer (attention, FFN) | Latency per layer |
| Model-level | End-to-end model performance | Inference latency, accuracy |
| System-level | Full production stack | P99 latency, throughput under load |
| Production-level | Real user outcomes | User engagement, revenue, safety |

## Benchmark Components

A valid benchmark requires:
1. **Task specification**: clear objective, input/output format
2. **Dataset**: representative, fixed version to enable comparison
3. **Quality target**: accuracy threshold that must be reached (for training benchmarks)
4. **Performance metric**: what to measure (time, throughput, latency, energy)
5. **Reference implementation**: baseline code that defines correct behavior
6. **Auditing criteria**: what results are valid (cannot cherry-pick runs)

## Training Benchmarks

**Time to accuracy**: measure wall-clock time to reach a target accuracy. Reflects real-world training cost.

**Key metrics**:
- Time to train (hours)
- Peak GPU memory usage
- Hardware utilization (MFU - Model FLOP Utilization)
- Cost (hours × price/hour)

**MFU** (Model FLOP Utilization): actual FLOPs performed / theoretical peak FLOPs. GPT-3 achieved ~46% MFU. Higher is better (more of the hardware's potential being used).

## Inference Benchmarks

**Throughput (offline)**: queries or tokens per second. Batch multiple requests together.

**Latency (online/server)**: time to complete a single request. P50/P99 latency at specified query rate.

**Latency vs throughput tradeoff**: larger batches → higher throughput, higher latency. System must be tuned for the deployment scenario.

**LLM-specific metrics**:
- **TTFT (Time to First Token)**: latency of the prefill phase. User-perceived initial delay.
- **TBT (Time Between Tokens)**: latency during generation. Determines perceived "streaming speed."
- **Tokens per second**: generation throughput.

## Power Measurement

Energy efficiency is increasingly important:
- **TOPS/W** (Tera Operations Per Second per Watt): hardware efficiency metric
- **Samples/joule**: task-level energy efficiency
- **MLPerf Power**: energy consumption accompanying MLPerf inference submissions

Measurement pitfalls:
- Measure at wall socket (includes cooling, networking), not just chip power
- Steady-state vs burst power differ significantly
- Power measurement granularity: GPU counters, PDU meters, or chip-embedded sensors

## Benchmarking Limitations

**Goodhart's Law**: when a measure becomes a target, it ceases to be a good measure. Systems can be optimized for benchmarks without real-world improvement.

**Distribution shift**: benchmark datasets may not represent production distribution. High benchmark accuracy ≠ high production accuracy.

**Single-metric myopia**: optimizing only accuracy ignores latency, cost, fairness, robustness.

**Cherry-picking**: selecting best run from many attempts inflates results without increasing real performance.

**Benchmark saturation**: once models solve a benchmark, it stops measuring real capability (GLUE, SuperGLUE, ImageNet all saturated).

## Model and Data Benchmarking

Beyond hardware: evaluating model quality on specific tasks.

**LLM benchmarks**: MMLU (knowledge), HumanEval (code), GSM8K (math), HellaSwag (commonsense), MT-Bench (instruction following), LMSYS Chatbot Arena (ELO from human preferences).

**Evaluation design principles**:
- Contamination check: ensure evaluation data not in training set
- Multi-dimensional evaluation: don't rely on single benchmark
- Use task-specific metrics (F1 for NER, BLEU/ROUGE for summarization, pass@k for code)
- Include robustness tests (adversarial inputs, distribution-shifted inputs)

## Connections

- [[LLM Evaluation]] - evaluation methodology for language models specifically
- [[Inference Optimization]] - optimization guided by benchmark results
- [[AI Hardware Acceleration]] - hardware comparison via MLPerf
- [[MLOps]] - production monitoring uses benchmark methodology

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 12

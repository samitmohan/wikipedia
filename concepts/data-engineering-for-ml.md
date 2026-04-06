---
title: Data Engineering for ML
tags: [concept, cs, ml-systems, data]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Data Engineering for ML

Data engineering in ML context goes beyond database engineering: it must support training reproducibility, distribution shift detection, privacy compliance, and the feedback loop between data and model quality.

## Four Pillars Framework

1. **Quality**: validation, schema enforcement, anomaly detection, labeling accuracy
2. **Scalability**: distributed processing, cost-optimized storage, streaming ingestion
3. **Reliability**: graceful degradation, idempotent transformations, monitoring
4. **Governance**: privacy protection, lineage tracking, audit trails, regulatory compliance

## Data Cascades Problem

Data quality issues amplify downstream. Collecting more data that is biased or mislabeled doesn't improve models - it entrenches errors. Classic pattern:
- Rush to collect large dataset skipping quality controls
- Train model, see poor performance
- Root cause: systematic labeling errors in source data
- Fix: must re-label or re-collect, expensive

Prevention: establish governance principles early, validate data before it enters training pipelines, treat data collection as an engineering discipline not a clerical task.

## Pipeline Architecture

### Quality Layer
- Schema validation (column types, value ranges)
- Statistical validation (distribution checks against reference)
- Completeness checks (missing values, class imbalance)
- Anomaly detection (point anomalies, contextual anomalies)

### Reliability Layer
- **Graceful degradation**: if live data pipeline fails, fall back to cached version rather than crashing
- **Idempotent transformations**: running the same preprocessing twice produces the same result (critical for debugging and reproducibility)

### Scalability Layer
- **Batch ingestion**: periodic large pulls, ETL pipelines
- **Streaming ingestion**: real-time event-driven, higher complexity but enables low-latency monitoring
- **ETL vs ELT**: Extract-Transform-Load (transform before storage, good for structured pipelines) vs Extract-Load-Transform (store raw, transform on query, more flexible)

### Governance Layer
- Data lineage: track every transformation applied to a sample
- Access control: who can read/write/delete training data
- Audit logging: immutable record of data access and transformations

## Training-Serving Skew

The most common and costly failure mode in production ML.

**Problem**: preprocessing at training time differs from preprocessing at serving time.
- Training uses batch normalization statistics from training set; serving uses different statistics
- Training tokenizes with different parameters than serving
- Feature engineering code duplicated and diverged between training and serving codebases

**Solution**: shared preprocessing code path. Same function called at both training and serving time. Serving uses frozen statistics from training (not recomputed).

## Data Labeling

Label quality directly bounds model quality. Approaches:
- **Crowd-sourcing**: cheap, scales, noisy - use majority voting / inter-annotator agreement
- **Expert annotation**: expensive, high quality, necessary for medical/legal domains
- **AI-assisted labeling**: model pre-labels, human reviews - 5-10x throughput improvement
- **Programmatic labeling**: Snorkel-style labeling functions encode heuristics, combine via generative model

Label types by difficulty:
- Binary labels (spam/not-spam): easy
- Multi-class: moderate
- Bounding boxes: expensive
- Segmentation masks: very expensive
- Sequential labels (NER, speech): require specialized tools

## Storage Architecture

Data has different access patterns across the ML lifecycle:

| Stage | Access Pattern | Storage Type |
|-------|---------------|--------------|
| Raw collection | Write-once, bulk read | Object storage (S3, GCS) |
| Processed features | Random read, versioned | Feature store |
| Training batches | Sequential high-throughput | Local NVMe, parallel FS |
| Model artifacts | Versioned, small | Model registry |
| Predictions/logs | Append-only, queryable | Data warehouse |

**Feature stores** bridge training and serving: features computed once, stored with timestamps, retrieved consistently for both training and inference. Prevents training-serving skew for derived features. Examples: Feast, Tecton, Vertex Feature Store.

## Data Governance

**Privacy protection methods**:
- **Differential privacy**: add calibrated noise to protect individual records; formal privacy guarantees
- **Federated learning**: keep raw data on device; only model updates travel (see [[On-Device Learning and Federated Learning]])
- **Anonymization**: remove PII; difficult because re-identification is possible via auxiliary information
- **Data minimization**: collect only what's needed for the task

**Regulatory compliance** (GDPR, HIPAA, CCPA):
- Right to deletion: must be able to remove individual records and retrain
- Data residency: data must remain in specific geographic regions
- Consent tracking: maintain record of what was consented to

## Connections

- [[ML Lifecycle and AI Workflow]] - data engineering is stage 2 of the lifecycle
- [[Dataset Engineering]] - data quality, synthesis, and scaling laws perspective
- [[On-Device Learning and Federated Learning]] - privacy-preserving data strategies
- [[MLOps]] - monitoring data quality in production
- [[Responsible AI]] - fairness and data governance overlap heavily
- [[Distributed Training]] - data pipeline feeds training infrastructure

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 6

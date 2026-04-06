---
title: ML Lifecycle and AI Workflow
tags: [concept, cs, ml-systems]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# ML Lifecycle and AI Workflow

The systematic process of building production ML systems. Unlike traditional software where requirements are known upfront, ML systems evolve through feedback loops between data, models, and real-world behavior.

## How ML Differs from Traditional Software Development

Traditional software: code → deterministic outputs. Bugs produce stack traces.

ML systems: data + code → learned behavior. Failures are silent - accuracy degrades gradually as data distributions shift. A model can fail without any error being raised.

Other unique properties:
- **Experiment-driven**: multiple approaches run in parallel; "best" approach is empirically determined
- **Data-dependent**: behavior changes when training data changes, even without code changes
- **Non-deterministic debugging**: same code + data + hyperparameters may produce different results (random initialization, GPU numerical non-determinism)
- **Compound feedback**: deployed model influences future data (users adapt to recommendations → recommendation distribution shifts)

## The Six Core Lifecycle Stages

### 1. Problem Definition
Translate business/research objective into a measurable ML formulation.
- Define success metrics (accuracy, latency, cost, safety)
- Identify data requirements and collection strategy
- Assess feasibility and determine baseline
- Constraint identification: latency SLA, power budget, regulatory limits

### 2. Data Collection and Preparation
Build the infrastructure to acquire, clean, and version data at scale.
- **Data acquisition**: web scraping, sensors, human annotation, synthetic generation
- **Data validation**: schema checks, distribution monitoring, outlier detection
- **Preprocessing**: normalization, augmentation, feature engineering
- **Versioning**: treat datasets like code (DVC, Delta Lake)
- **Data cascades**: upstream data quality issues amplify downstream (collecting more bad data makes things worse, not better)

### 3. Model Development and Training
Select architectures, train with constrained resources, evaluate.
- Architecture selection: match inductive biases to data structure (CNN for images, Transformer for sequences)
- Training infrastructure: distributed training for large models
- Hyperparameter optimization: grid/random/Bayesian search
- Experiment tracking: log metrics, hyperparameters, artifacts (MLflow, W&B)
- Constraint-driven: develop with deployment target in mind (latency, memory)

### 4. Deployment and Integration
Ship the model to production users.
- **Serving infrastructure**: REST APIs, gRPC, batch pipelines, streaming
- **Deployment paradigm**: choose from [[ML Deployment Spectrum]]
- **Testing**: shadow mode, canary deployment, A/B tests
- **Integration**: preprocessing/postprocessing pipelines must match training

Key failure mode: **training-serving skew** - preprocessing at training time differs from preprocessing at inference time. Results in silent degradation.

### 5. Monitoring and Maintenance
Detect problems before they affect users.
- **Four monitoring dimensions**: (1) infrastructure health, (2) model performance metrics, (3) data quality, (4) business impact
- **Distribution shift detection**: input distribution drift, label drift, concept drift
- **Model refresh triggers**: performance below threshold, data drift detected, new label categories emerge
- **Continuous evaluation**: hold-out sets refreshed periodically with recent data

### 6. Iteration
ML is cyclical. Production data → retraining → deployment. The system must support rapid iteration with stability guarantees.

## Systems Thinking Principles

Decisions cascade through the system: choosing a smaller model to fit edge constraints propagates back to data collection (need cleaner data), training (more careful optimization), and monitoring (tighter drift alerts).

**Five-Pillar Framework** organizing ML systems engineering disciplines:
- **Data Engineering**: quality, scale, governance, pipelines (→ Chapter 6 of source)
- **Training Systems**: distributed computation, optimization, hardware
- **Deployment Infrastructure**: serving, edge deployment, A/B testing
- **Operations and Monitoring**: MLOps, drift detection, incident response
- **Ethics and Governance**: fairness, privacy, safety, accountability

## Case Study: Diabetic Retinopathy Screening

Illustrates how deployment shapes lifecycle decisions:
- **Problem**: classify retinal images as healthy/diseased for rural clinics
- **Data**: must account for different camera hardware in rural clinics vs training hospitals
- **Training**: accuracy constraint paired with latency constraint (offline batch OK, not real-time)
- **Deployment**: may run offline on local hardware, not cloud
- **Monitoring**: population shifts over time (new demographics, camera upgrades)

## Connections

- [[ML Deployment Spectrum]] - deployment choice constrains every other stage
- [[Data Engineering for ML]] - stage 2 in depth
- [[MLOps]] - operationalizing stages 4-6
- [[Distributed Training]] - stage 3 at scale
- [[Dataset Engineering]] - data quality and synthesis
- [[LLM Evaluation]] - model evaluation methodology
- [[AI Application Architecture]] - production system design

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapters 1, 5

---
title: MLOps
tags: [concept, cs, ml-systems, infrastructure]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# MLOps

Machine Learning Operations: the engineering discipline for deploying, monitoring, maintaining, and iterating ML models in production. MLOps addresses the "last mile" problem - historically ~90% of ML models never reached production due to operational challenges.

## Origins

Term coined ~2018 as practitioners at Netflix, Uber, Airbnb hit the same wall: models that worked in Jupyter notebooks failed to survive contact with production systems. Formalized by D. Sculley et al. (Google, 2015) in "Hidden Technical Debt in Machine Learning Systems."

MLOps extends DevOps principles to ML: continuous integration, deployment, monitoring - but ML introduces new dimensions (model behavior, data quality, distribution shift) beyond code and infrastructure.

## The Silent Failure Problem

Traditional software fails loudly (stack traces, error messages). ML systems fail silently: performance degrades gradually as data distributions shift, user behaviors evolve, or model assumptions become outdated. No exception is raised.

MLOps makes silent failures visible through systematic monitoring.

## Core MLOps Capabilities

### 1. Experiment Tracking
Record every training run: hyperparameters, code version, dataset version, metrics, artifacts. Tools: MLflow, Weights & Biases, Comet.

Enables:
- Reproducibility (recreate any past model)
- Debugging (why did this run perform worse?)
- Comparison (which architectural change helped?)

### 2. CI/CD for ML (Continuous Integration / Continuous Delivery)
- **CI**: run automated tests on every code change (data validation, model tests, unit tests for preprocessing)
- **CD**: automate deployment pipeline (train → evaluate → deploy if evaluation passes)
- **CT (Continuous Training)**: trigger retraining automatically on data drift, scheduled intervals, or performance degradation

### 3. Model Registry
Versioned store of trained model artifacts with metadata:
- Version, training date, training data version, evaluation metrics
- Stage transitions: Staging → Production → Archived
- Enables rollback to previous version if new deployment degrades

### 4. Deployment Strategies
- **Blue/green**: two identical production environments; switch traffic instantly
- **Canary**: route small % of traffic to new model; monitor metrics; expand rollout if healthy
- **Shadow mode**: new model receives production traffic but responses are discarded; compare outputs to current model offline
- **A/B testing**: explicitly split traffic to measure business metric difference

### 5. Production Monitoring
Four-dimensional monitoring (unique to ML vs traditional software):

| Dimension | What to Monitor | Example Metrics |
|-----------|----------------|-----------------|
| Infrastructure | Service health | Latency P99, error rate, CPU/GPU utilization |
| Model performance | Prediction quality | Accuracy, calibration, confidence distribution |
| Data quality | Input distribution | Feature drift, missing value rates, schema violations |
| Business impact | Downstream outcomes | CTR, conversion, user satisfaction |

### 6. Distribution Shift Detection
- **Input drift**: distribution of features at serving time differs from training distribution
- **Label drift**: distribution of true labels shifts (seasonal, demographic changes)
- **Concept drift**: relationship between inputs and labels changes (market conditions change, affecting predictions)
- **Detection methods**: statistical tests (KS test, PSI - Population Stability Index), model confidence monitoring, upstream metric alerts

### 7. Model Retraining
Trigger retraining when:
- Performance drops below threshold
- Data drift detected above threshold
- New labeled data available
- Scheduled (weekly/monthly for slowly-drifting systems)

Retraining strategies:
- **Full retraining**: train from scratch on full historical data + new data
- **Fine-tuning**: continue training from current model checkpoint on new data
- **Online learning**: update model incrementally on each new example

## Technical Debt in ML Systems

Sculley et al. identified specific forms of ML technical debt:
- **Entanglement**: changing one feature changes behavior for all features (ML systems can't be cleanly modularized)
- **Undeclared consumers**: model outputs used by downstream systems without explicit contract
- **Data dependency debt**: model behavior depends on unstable upstream data pipelines
- **Feedback loops**: model influences future training data (recommendation → watch behavior → future training data)
- **Configuration debt**: hyperparameters and feature configs scattered and undocumented

## MLOps Maturity Model

**Level 0**: Manual process. Scripts, notebooks, manual deployment. Most organizations.

**Level 1**: ML pipeline automation. Automated training pipeline, automated re-training triggers, feature store.

**Level 2**: CI/CD pipeline automation. Full automation: code change → test → train → evaluate → deploy. A/B testing, monitoring, automatic rollback.

## Roles

- **ML Engineer**: owns training pipeline, model optimization, framework integration
- **ML Platform Engineer**: builds MLOps infrastructure (serving platform, feature store, experiment tracking)
- **Data Engineer**: owns data pipelines feeding models
- **ML Scientist/Researcher**: develops and experiments with models; hands off to ML Engineer for productionization

## Tools Ecosystem

| Category | Tools |
|----------|-------|
| Experiment tracking | MLflow, W&B, Comet, Neptune |
| Orchestration | Airflow, Prefect, Kubeflow Pipelines |
| Feature store | Feast, Tecton, Vertex Feature Store |
| Model registry | MLflow Registry, SageMaker Registry |
| Serving | vLLM, TorchServe, Triton, BentoML |
| Monitoring | Evidently AI, Arize, WhyLabs |

## Connections

- [[ML Lifecycle and AI Workflow]] - MLOps operationalizes stages 4-6
- [[AI Application Architecture]] - production system design and observability
- [[Data Engineering for ML]] - data quality monitoring overlaps with MLOps
- [[Inference Serving Infrastructure]] - serving infrastructure component
- [[LLM Evaluation]] - evaluation methodology for models in production
- [[Distributed Training]] - training infrastructure MLOps must manage

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 13
- [[Source: AI Engineering]] - production ML systems perspective

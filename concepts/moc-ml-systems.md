---
title: "MOC: ML Systems and Infrastructure"
tags: [concept, cs, ml-systems, moc]
created: 2026-04-07
updated: 2026-04-07
sources: 0
---

# MOC: ML Systems and Infrastructure

ML systems is the discipline of turning research into production software - reliably, at scale, without burning the planet or harming users. This MOC covers everything from the ML lifecycle through data pipelines, training infrastructure, deployment, and the operational and ethical concerns that come with running models in the world.

---

## The ML Lifecycle

Every ML project follows roughly the same arc: define the problem, collect data, train, evaluate, deploy, monitor, and repeat. Understanding this cycle is the prerequisite for knowing which part of the system you are actually optimizing. Most failures are not model failures - they are lifecycle failures (wrong problem definition, stale data, no monitoring).

- [[ML Lifecycle and AI Workflow]] - the six stages: problem definition through monitoring, feedback loops

---

## Data Infrastructure

Data quality determines model quality. The infrastructure that collects, transforms, validates, and serves features is often more complex than the training code itself. Feature stores decouple feature computation from model serving and prevent training-serving skew.

- [[Data Engineering for ML]] - ETL pipelines, feature stores, data versioning, quality checks
- [[Stream and Batch Processing]] - MapReduce, Spark, Flink, Kafka, CDC, lambda/kappa architectures (also relevant for serving)

---

## Training Infrastructure

Large-scale training requires coordinating hundreds or thousands of GPUs. Each dimension of parallelism (data, tensor, pipeline, expert) addresses a different bottleneck, and the right combination depends on model size, batch size, and hardware topology. Framework choice shapes what is easy.

- [[Distributed Training]] - 5D parallelism: data, tensor, pipeline, sequence, expert; practical tradeoffs
- [[AI Frameworks]] - PyTorch vs TensorFlow vs JAX: design philosophy, ecosystem, when to use each

---

## Deployment Spectrum

A model can run on a hyperscaler GPU cluster, a single edge device, or anything in between. The constraints - latency, power, cost, connectivity - shift dramatically across this spectrum. TinyML and on-device learning represent the far end: models that fit in kilobytes and adapt without a server.

- [[ML Deployment Spectrum]] - cloud, edge, mobile, TinyML; hardware constraints and tradeoffs at each tier
- [[On-Device Learning and Federated Learning]] - edge adaptation, federated training, privacy-preserving collaboration
- [[Edge Computing and Anycast]] - anycast routing, regional edge presence, global Kubernetes, latency optimization

---

## Operations (MLOps)

Shipping a model once is easy. Keeping it working over time as data drifts, requirements change, and the world moves is the hard part. MLOps is the discipline of continuous training, monitoring, and deployment for ML systems - borrowing from DevOps but adapted for models.

- [[MLOps]] - drift detection, retraining pipelines, model registries, production monitoring
- [[CI/CD and GitOps]] - GitHub Actions, Argo CD, infrastructure as code; CI/CD adapted for ML artifacts
- [[Staging Environments and Deployment Pipelines]] - environment parity, blue-green deploys, feature flags, canary releases

---

## Reliability and Ethics

Production ML systems can fail in ways that are invisible to standard software monitoring: silent distribution shift, adversarial inputs, fairness violations that compound over time. These are not afterthoughts - they need to be designed in.

- [[Robust AI]] - hardware fault tolerance, distribution shift robustness, adversarial robustness
- [[Responsible AI]] - fairness metrics, bias mitigation, explainability, governance frameworks
- [[Sustainable AI]] - environmental cost of training and inference, carbon accounting, green AI practices
- [[ML Security and Adversarial Attacks]] - evasion, poisoning, model extraction attacks and defenses

---

## Hardware Alternatives

Beyond GPUs, the hardware landscape includes ASICs (TPUs, Trainium), FPGAs, and dataflow architectures optimized for specific workloads. As inference volume grows, economics push toward purpose-built silicon.

- [[AI Hardware Acceleration]] - ASICs, FPGAs, TPUs, dataflow architectures; when to leave the GPU
- [[ML Benchmarking]] - MLPerf methodology, standard benchmark suites for training and inference

---

## See Also

- [[moc-llm-stack|MOC: LLM Stack]] - the model side of the stack
- [[moc-gpu-cuda|MOC: GPU and CUDA Programming]] - the hardware layer underneath training and inference

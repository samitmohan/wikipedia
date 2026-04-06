---
title: "Source: FSDL 2022 Lecture 5 - Deployment"
tags: [source, cs, inference, deployment]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# FSDL 2022 Lecture 5: Deployment

**Type**: lecture
**Author**: Josh Tobin
**Date**: 2022
**Link**: https://fullstackdeeplearning.com/course/2022/lecture-5-deployment/

## Summary

This lecture covers the practical path from ML prototype to production deployment. The central framing is a four-stage progression: interactive prototype, model-as-service, scaling, and edge — with the advice to move through them in order and only advance when the current stage becomes a bottleneck.

The lecture's most durable contribution is the model-as-service vs. model-in-service distinction: packaging the model as an independent HTTP microservice (rather than embedding it in the web server) isolates failures, enables hardware-specific optimization, and allows the model to be reused across multiple products. This is described as "the sweet spot for most ML-powered products."

On performance, the lecture challenges the assumption that GPU hosting is always necessary: a Roblox case study scaled BERT to 1 billion daily requests on CPUs using concurrency. The optimization toolkit spans concurrency, distillation, quantization, caching, batching, and a spectrum of serving frameworks from Ray Serve (accessible) to NVIDIA Triton (powerful, complex).

On deployment targets, the lecture advocates starting with serverless (AWS Lambda-style) for the time savings during development and low-traffic phases, then graduating to managed services (SageMaker) or raw Kubernetes as traffic grows. Edge deployment is positioned as a last resort.

## Key Points

- Prototype in one day (Gradio, Streamlit, HuggingFace Playground); ship early feedback loops, not polished code
- Model-as-service is preferred over model-in-service: language isolation, resource isolation, independent scaling, reuse
- Batch prediction: run on schedule, store results in DB; simple and proven at scale, but predictions are stale and impractical for large universes
- REST APIs lack a universal standard; each cloud provider uses different request/response formats
- ONNX provides interoperability across frameworks but has translation bugs and cannot handle feature transformations
- Docker ML wrappers: Cog, BentoML, Truss simplify containerizing models
- GPU not always required for serving: concurrency (multiple model copies on CPU cores) can scale well
- Pre-distilled models (DistilBERT) are more reliable than attempting distillation yourself
- Quantization: PyTorch quantization, HuggingFace Optimum; consider quantization-aware training (QAT) for best results
- Caching with `functools` for repeated identical requests
- Serving frameworks: Ray Serve (accessible), NVIDIA Triton (powerful, complex), TFServing, PyTorch Serve
- Serverless first: auto-scaling, pay-per-compute, zero ops; limitations are package size, cold starts, CPU-only
- SageMaker: easier integration with standard formats, but 50-100% more expensive than raw EC2
- Edge only when: unreliable internet, strict data security requirements, latency options exhausted
- Model rollouts: gradual rollout, instant rollback, traffic splitting for A/B testing

## Connections

- [[AI Application Architecture]] - prototype-first philosophy, model-as-service pattern, batch prediction, serverless guidance
- [[Inference Serving Infrastructure]] - batching, containerization, horizontal scaling, canary deploys
- [[Inference Optimization]] - quantization, distillation, concurrency, caching strategies
- [[Small Language Models]] - distillation and quantization techniques (DistilBERT, MobileNets)
- [[Distributed Training]] - Kubernetes as shared substrate for both training and serving

## Quotes

> "Model as a service is still the sweet spot for most ML-powered products."

> "Just because your model is trained on GPU does not mean you need to host it on one."

> "Start with serverless! It's well worth the time saved."

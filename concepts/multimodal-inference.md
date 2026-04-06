---
title: Multimodal Inference
tags: [concept, cs, inference, multimodal]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Multimodal Inference

Beyond text LLMs, inference engineering applies to a wide range of modalities. Two architectural archetypes cover almost everything:

- **Autoregressive token generation**: LLMs, VLMs, ASR, TTS, embedding models
- **Iterative denoising (diffusion)**: image generation, video generation

Each modality has its own latency metrics and optimization levers.

## Vision Language Models (VLMs)

**Architecture**: standard LLM + vision encoder. Vision encoder is small (e.g., 2B params) vs the LLM (e.g., 673B for Mistral Large 3). Encoder converts images/video frames into image tokens.

**Inference impact**: one high-resolution input image ≈ 1,000 additional input tokens. Many images or video frames multiply this quickly.

**Optimization**:
- Same techniques as LLMs (prefix caching, KV quantization, speculation)
- Vision encoder architectures vary widely - vLLM and SGLang provide the most fragmented-architecture support
- Video inputs need chunking and may benefit from frame subsampling

**Metrics**: same as LLMs (TTFT, TPS), measured after vision encoding completes.

Omni-modal models (any-to-any) extend VLMs to audio and other inputs; vLLM Omni and SGLang both support these via unified engines.

## Embedding Models

**Architecture**: typically encoder-only transformers (old-school BERT family) or bi-encoder setups.

**Inference characteristics**: batch-friendly; requests are independent and short; no autoregressive decode loop. Highly throughput-scalable.

**Use cases**: semantic search, RAG retrieval, similarity scoring. See [[Retrieval-Augmented Generation]].

Primary metric: throughput (embeddings per second), not TTFT.

## Automatic Speech Recognition (ASR)

**Architecture**: encoder-decoder (e.g., Whisper uses an encoder to process audio + decoder to generate text tokens).

**Two latency modes**:
- **Single-chunk**: process a fixed-length audio clip; optimize for batch throughput (single inference call)
- **Long-file**: streaming or chunked processing; split at voice activity detection (VAD) boundaries to avoid cutting mid-word; parallel chunk processing with diarization (speaker separation) as post-processing

**Metric**: not TTFT. Use **time to first word** or **time to first sentence** for streaming; total processing time for batch.

**Optimizations**: same inference engine techniques apply (continuous batching, quantization). Small enough models to run on MIG instances or edge devices for latency-sensitive real-time dictation.

## Text-to-Speech (TTS)

**Architecture**: autoregressive or hybrid; extends LLM token vocabulary to include audio tokens representing waveform chunks.

**Key challenge**: streaming. Users expect audio to start playing almost immediately (< 300ms for natural conversation).

- **Time to first audio chunk** is the critical metric (analogous to TTFT)
- First sentence can be sent to audio playback while the rest is being generated
- **Speech-to-speech models** (voice-in, voice-out) chain ASR + LLM + TTS, compounding latency challenges

Local edge inference is viable for small TTS models; benefits from zero network latency for real-time use cases.

## Image Generation Models

**Architecture**: pipeline of multiple models:
1. **Text encoder**: converts prompt to instructions (old: CLIP; modern: full LLM like Qwen 2.5 VL 7B)
2. **Denoising model** (diffusion transformer): iterative refinement from noise; processes image patches in latent space
3. **VAE**: converts latent space to pixel space

**Inference characteristics**:
- Operates in **latent space** (~1% of pixel count), not pixel space
- 30-50 denoising steps, each requiring **2 forward passes** (conditioned + unconditioned; combined via guidance scale) = up to 100 total forward passes
- Compute-bound throughout (vs memory-bound LLM decode)
- Fixed output resolution/aspect ratio

**Few-step models**: 8 or fewer steps via latent consistency or distillation; 80-90% faster, noticeable quality trade. Used for real-time filters and latency-sensitive applications.

**Trend**: LLM-style autoregressive architecture for image generation (HunyuanImage-3.0). Advantages: variable output size, single forward pass per token, baked-in text understanding. Still early.

**Optimization techniques**:
- **FlashAttention** (especially for compute-bound prefill-like operations)
- **Kernel optimization**: custom CUDA kernels for the denoising loop
- **Quantization**: focus on denoising model weights; KV-equivalent structures are smaller
- **Classifier-free guidance trick**: some steps can share computation between conditioned and unconditioned passes

## Video Generation Models

**Architecture**: architecturally similar to image generation but 3-5x more parameters and 10-100x more latent space (adds temporal dimension T to spatial X/Y).

**Key characteristics**:
- All frames held in latent space simultaneously; every frame attends to every other frame on each denoising step
- ~50 denoising steps (same as image generation)
- So compute-intensive that batch size is typically 1; full 8-GPU node for a single request
- Fixed video length (current limitation: a few seconds); longer sequences require quadratically more compute for attention
- **Strongly compute-bound** at current model sizes

**Optimization techniques**:
- **Context Parallelism**: replicate weights on all 8 GPUs, split attention computation across GPUs via ring attention (not Tensor Parallelism - video models are small enough to replicate weights)
- **SageAttention**: 8-bit attention kernel for video; quantizes by denoising step (keep early steps in FP16) and by layer (keep first/last layers in FP16)
- **Quantization strategy**: focus on attention (dominant compute); use microscaling formats (MXFP8) to preserve outliers; quantize later steps more aggressively (early steps establish composition)

**Trend**: autoregressive components (Self Forcing) to address attention bottleneck while avoiding framewise error accumulation.

Video generation in late 2025 mirrors LLMs in late 2023: slow generation, artifacts (unrealistic physics), maxing out available hardware, short outputs. Rapid improvement expected.

## Connections

- [[Inference Optimization]] - shared techniques (quantization, caching, continuous batching)
- [[Transformer Architecture]] - attention is central to all modalities
- [[Retrieval-Augmented Generation]] - embedding models feed RAG pipelines
- [[Inference Hardware]] - video generation fully saturates 8×B200 nodes
- [[Model Parallelism for Inference]] - Context Parallelism for video generation
- [[vLLM]] - vLLM Omni for multimodal LLMs
- [[SGLang]] - SGLang Diffusion for image/video generation
- [[Source: Inference Engineering]]

## Sources

- [[Source: Inference Engineering]] - Chapter 6

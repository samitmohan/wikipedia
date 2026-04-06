---
title: Multimodal LLMs
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Multimodal LLMs

Language models extended to process (and sometimes generate) data beyond text — primarily images, but also audio, video, and sensor data. A model that handles multiple data types is "multimodal."

## Vision Transformer (ViT)

The foundational building block for adding vision to transformers. Key insight: treat image patches like text tokens.

1. Divide the image into fixed-size patches (e.g., 16×16 pixels per patch — "An Image is Worth 16×16 Words")
2. Linearly project each patch to an embedding vector
3. Add positional embeddings
4. Pass patch embeddings through a standard transformer encoder

From this point, the model processes image patches identically to text tokens. This architectural uniformity makes it easy to combine vision with language in a single model.

Compared to CNNs (previous default for vision): ViT achieves competitive or superior performance on image recognition at scale, with the added benefit of architectural compatibility with language transformers.

## Multimodal Embedding Models (CLIP)

**CLIP (Contrastive Language-Image Pre-training)**: Produces embeddings for both text and images in a shared vector space, enabling cross-modal similarity comparison.

Training procedure:
1. Large dataset of (image, caption) pairs
2. Image encoder (ViT) and text encoder (transformer) produce embeddings independently
3. Contrastive loss: maximize cosine similarity between matched image-caption pairs, minimize for unmatched pairs within the batch (in-batch negatives)
4. After training: `embedding(image of cat) ≈ embedding("a picture of a cat")`

Applications of CLIP embeddings:
- **Zero-shot image classification**: Compare image embedding to class description embeddings; pick highest similarity
- **Image search**: Query by text, retrieve matching images
- **Cross-modal clustering**: Group images and text by shared semantic content
- **Image generation guidance**: Drive diffusion models (Stable Diffusion uses CLIP embeddings to condition generation)

**OpenCLIP**: Open-source reimplementation with multiple training scales and datasets. Drop-in replacement for OpenAI's CLIP.

## Vision-Language Generation Models

Models that accept images as input and generate text — image captioning, visual QA, multimodal chat.

**BLIP-2**: Bridges a frozen image encoder (ViT) and a frozen LLM using a lightweight trainable module called the **Q-Former (Querying Transformer)**. Only the Q-Former is trained; both the vision encoder and LLM remain frozen.

Q-Former architecture:
- Contains a small set of learned query tokens
- Cross-attention between queries and frozen image features extracts relevant visual information
- Output query tokens are passed as a prefix to the frozen LLM
- Decouples vision understanding from language generation

BLIP-2 applications:
- **Image captioning**: Generate text description of an image
- **Visual QA**: Answer questions about image content
- **Multimodal chat**: Conversational interaction conditioned on an image

Other notable vision-language models: LLaVA, Idefics 2.

## Preprocessing for Multimodal Models

**Image preprocessing**: Resize to model's expected input size (e.g., 224×224 for ViT), normalize pixel values.

**Text preprocessing (CLIP)**: Standard tokenization with `<|startoftext|>` and `<|endoftext|>` markers. Note: [CLS] token in CLIP represents image embedding, not used for text as in BERT.

**Output embeddings**: Both image and text embeddings typically 512-dimensional (CLIP ViT-B/32).

## Key Frameworks

- `transformers`: `CLIPModel`, `CLIPTokenizerFast`, `CLIPProcessor`, `BlipForConditionalGeneration`
- `open_clip`: OpenCLIP library

## Related Concepts

- [[Transformer Architecture]] — ViT reuses the encoder architecture with image patches as tokens
- [[Contrastive Learning]] — CLIP is trained with contrastive loss
- [[Text Embeddings and Semantic Search]] — multimodal embeddings extend semantic search to images
- [[LLM Fine-Tuning]] — fine-tuning multimodal models follows same PEFT principles

## Sources

- [[Source: Hands-On Large Language Models]] — chapter 9

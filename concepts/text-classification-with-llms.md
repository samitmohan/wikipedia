---
title: Text Classification with LLMs
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Text Classification with LLMs

Assigning a label (category, sentiment, intent, etc.) to a text input. LLMs approach this problem in multiple ways depending on available data, computational budget, and accuracy requirements.

## Approaches

### Task-Specific Representation Models

Fine-tuned encoder-only models (BERT, RoBERTa, DeBERTa) with a classification head. Best accuracy when sufficient labeled data is available.

Architecture: `[CLS] → pooled representation → linear classification head → softmax`.

The [CLS] token's final-layer embedding aggregates sentence-level information and is fed directly into the classification head.

Model selection: MTEB leaderboard provides classification performance benchmarks. Match domain and language to training data.

### Embedding-Based Classification

1. Embed all documents (frozen encoder, no fine-tuning)
2. Train a lightweight classifier (logistic regression, SVM, MLP) on the embeddings

Trade-off: faster training, no GPU required for classifier training, but slightly lower accuracy than full fine-tuning. Good when you want to reuse embeddings for multiple downstream tasks.

**Supervised**: standard labeled dataset.

**Zero-shot / unsupervised**: use a generative model to assign labels, or cluster embeddings and manually label clusters.

### Generative Models for Classification

Prompt a decoder-only model to output the class label as text:
- T5 (text-to-text): frames all tasks as text generation, including classification
- ChatGPT / GPT-4: prompt with instructions + examples, parse output for label

Advantages: no fine-tuning required, handles novel classes via natural language descriptions, can explain predictions.

Disadvantages: slower (full generation), more expensive via API, output parsing required, less calibrated probabilities.

## Few-Shot Classification: SetFit

**SetFit** achieves competitive few-shot classification with as few as 8 examples per class.

Procedure:
1. Generate contrastive sentence pairs from the few labeled examples (same class = positive pair, different class = negative pair)
2. Fine-tune a sentence-transformer with contrastive loss on these pairs (fast, ~20-30 minutes)
3. Train a simple classification head (logistic regression) on the fine-tuned embeddings

SetFit dramatically outperforms zero-shot prompting and approaches full fine-tuning accuracy with a fraction of the data. Key insight: contrastive fine-tuning on few examples reshapes the embedding space to separate classes without overfitting.

## Fine-Tuning for Classification

See [[LLM Fine-Tuning]] for the full treatment. For classification specifically:

- **Full BERT fine-tuning**: Best when data is sufficient (hundreds to thousands of examples per class)
- **Layer freezing**: Freeze lower transformer layers; only fine-tune top layers and classification head. Reduces overfitting on small datasets, faster training.
- **Continued pretraining (MLM)**: Pre-train on domain text before supervised fine-tuning. Helps with specialized vocabulary.

## Named-Entity Recognition (NER)

Token-level classification: assign a label to each token (PERSON, ORG, LOC, DATE, etc.).

Architecture difference from sentence classification: classification head is applied at every token position, not just [CLS]. Output: sequence of labels aligned with input tokens.

Data format: BIO tagging scheme (B-PERSON = beginning of person entity, I-PERSON = inside, O = outside).

## Evaluation

**Confusion matrix**: rows = true labels, columns = predicted labels. Reveals which classes are confused.

**Precision, Recall, F1**: Standard metrics. Use macro-averaged F1 for class-imbalanced datasets.

**Per-class metrics**: Important for diagnosing model failures on rare classes.

## Related Concepts

- [[Text Embeddings and Semantic Search]] — embeddings used for classification
- [[LLM Fine-Tuning]] — fine-tuning approaches for classification
- [[Contrastive Learning]] — SetFit uses contrastive fine-tuning
- [[Transformer Architecture]] — encoder-only models are the workhorses

## Sources

- [[Source: Hands-On Large Language Models]] — chapters 4, 11

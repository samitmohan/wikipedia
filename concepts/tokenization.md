---
title: Tokenization
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Tokenization

The process of converting raw text into discrete tokens (integer IDs) that a language model can process. The first step in any LLM pipeline. Tokenizer design decisions significantly affect model capabilities across languages, code, and special characters.

## Why Tokenization Exists

Neural networks require fixed-size numerical inputs. Character-level processing is inefficient for long sequences. Tokenization finds a middle ground: a vocabulary of subword units balancing coverage, efficiency, and meaning-preservation.

## Tokenization Granularity

**Word tokens**: One token per word. Fails on rare words, morphological variants, out-of-vocabulary terms.

**Character tokens**: One token per character. Tiny vocabulary, handles any text, but very long sequences.

**Byte tokens**: One token per byte. Language-agnostic. Used in GPT-4. No unknown tokens.

**Subword tokens (dominant)**: Frequent subword units. Rare words decompose into known pieces; common words stay single tokens.

## Subword Algorithms

**BPE (Byte-Pair Encoding)**: Iteratively merge the most frequent adjacent pair. Used by GPT-2, GPT-3, GPT-4, Llama, Mistral, Phi.

**WordPiece**: Like BPE but merges pairs maximizing training corpus likelihood. Used by BERT. Continuation tokens prefixed with `##` (e.g., `playing` → `play`, `##ing`).

**SentencePiece**: Language-agnostic BPE/unigram on raw Unicode. Treats spaces as explicit characters (`▁`). Used by T5, LLaMA.

**Unigram Language Model**: Start with large vocabulary, prune tokens with minimal likelihood impact.

## Tokenizer Properties

**Vocabulary size**: Typically 32K-128K. GPT-4 uses ~100K. Larger vocab → shorter sequences, larger embedding tables.

**Special tokens**:
- `[CLS]`: Sentence-level representation (BERT)
- `[SEP]`: Separator between sentences (BERT)
- `[MASK]`: Masked token for MLM training (BERT)
- `[PAD]`: Padding to equalize sequence lengths
- `<|endoftext|>`: End-of-sequence (GPT-family)
- `<|user|>`, `<|assistant|>`, `<|end|>`: Chat template delimiters (instruction-tuned models)
- `<s>`, `</s>`: Sentence boundaries (LLaMA)

**Capitalization**: Case-sensitive (GPT-2) vs. lowercased (BERT-uncased). Affects downstream cased-text performance.

**Multilingual coverage**: English-centric tokenizers may split non-Latin script into individual bytes, inflating sequence length.

## Tokenization and Model Capabilities

Tokenization shapes what a model finds easy or hard:
- Arithmetic: if `42` tokenizes differently in different contexts, numerical reasoning suffers
- Code: preserving indentation as tokens matters for Python
- Rare names/words: decomposed into multiple pieces, reducing effective context length

## Relationship to Embeddings

After tokenization, each token ID is looked up in an embedding table (shape: `vocab_size × embedding_dim`). This produces initial token embeddings fed into the transformer encoder/decoder.

## Related Concepts

- [[Transformer Architecture]] — tokenization is the input stage
- [[Text Embeddings and Semantic Search]] — token embeddings are the foundation of LLM representations
- [[LLM Fine-Tuning]] — chat templates are tokenization conventions; mismatched templates cause poor SFT

## Sources

- [[Source: Hands-On Large Language Models]] — chapter 2

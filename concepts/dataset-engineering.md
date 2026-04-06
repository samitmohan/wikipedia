---
title: Dataset Engineering
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Dataset Engineering

Dataset engineering is the discipline of curating, generating, annotating, and processing data for training and adapting AI models. In the era of foundation models, data engineering is increasingly data-centric rather than feature-centric: the focus shifts from feature engineering (transforming tabular data) to deduplication, quality filtering, tokenization, synthesis, and annotation of unstructured text.

The central claim from [[Source: AI Engineering]]: with models commoditized, data becomes the primary differentiator. A 1.3B parameter model trained on 7B tokens of high-quality code can outperform much larger models trained on lower-quality data.

## Data Quality

Quality is the most important dimension of training data. Dimensions of quality:

- **Accuracy**: Is the information factually correct?
- **Consistency**: Are claims internally consistent across the dataset?
- **Relevance**: Is the data relevant to the target task/domain?
- **Toxicity**: Does the data contain harmful content? (Needs filtering)
- **Diversity**: Does the data cover the full distribution of the target task?

Quality vs. quantity trade-off: more data is not always better. A small high-quality dataset typically outperforms a large low-quality dataset for the same model size and training compute.

**Common Crawl**: The most widely used pre-training data source. Crawls 2-3 billion web pages/month. Contains significant amounts of spam, misinformation, and toxic content. Most LLMs use filtered subsets (C4, RefinedWeb, etc.). OpenAI used Reddit links with ≥3 upvotes as a quality signal for GPT-2.

## Data Coverage

Coverage determines what the model can do. A model cannot perform tasks not represented in its training data. Key coverage dimensions:

- **Language coverage**: English dominates Common Crawl at ~46%. Russian is second at ~6%. Multilingual models require deliberate oversampling of low-resource languages.
- **Domain coverage**: Medical, legal, financial, code — each requires dedicated data collection.
- **Task coverage**: Instruction-following data must cover the range of task types the model will encounter in production.

## Data Quantity

How much data is needed depends on the adaptation technique:

| Technique | Typical Data Requirement |
|-----------|--------------------------|
| Prompt engineering | 0 (no training data) |
| LoRA/PEFT finetuning | Hundreds to thousands of examples |
| Full finetuning | Tens of thousands to millions of examples |
| Pre-training | Billions to trillions of tokens |

**Scaling laws**: The Chinchilla scaling law argues that compute-optimal training requires roughly 20 tokens per parameter. A 7B model should train on ~140B tokens. Many models train on more data than Chinchilla-optimal because inference cost scales with parameters but not with training tokens (more training tokens = cheaper inference at the same quality).

**Ossification**: Pre-training can "freeze" model weights such that they resist finetuning adaptation. Smaller models are more susceptible. Severe ossification might require training from scratch rather than finetuning.

## Data Acquisition and Annotation

**Web scraping**: The baseline for pre-training data. Requires extensive filtering.

**Proprietary data**: Logs, documents, databases — often the highest-quality signal for domain-specific applications.

**Human annotation**: Expensive but high-quality. Standard for:
- Preference data (RLHF comparisons)
- Instruction-response pairs for SFT
- Evaluation data (ground truth)

**Data flywheels**: Production systems generate data via user interactions. This data, if labeled, feeds back into finetuning — improving the model, attracting more users, generating more data. Data flywheels are a significant moat.

**Annotation guidelines**: Annotator disagreement is a signal of criteria ambiguity. Explicit rubrics with examples reduce variance.

## Data Augmentation and Synthesis

### Traditional Synthesis

- **Rule-based**: Paraphrase, back-translation, synonym substitution, noise injection. Cheap and fast but limited diversity.
- **Simulation**: Generate synthetic scenarios using code or procedural rules. Effective for structured tasks (code, math, formal reasoning).

### AI-Powered Data Synthesis

Use LLMs to generate or transform training data at scale. Methods:

**Instruction data synthesis**: Given a seed set of tasks, use an LLM to generate new (instruction, response) pairs. Key techniques:
- Self-Instruct: generate new instructions from a small seed set using the model itself
- Evol-Instruct: iteratively rewrite simple instructions to make them more complex
- Persona-based synthesis: generate from different simulated user perspectives

**Model distillation**: Use outputs from a larger, more capable "teacher" model to train a smaller "student" model. The student learns to mimic the teacher's distribution. Related concept: knowledge distillation in [[Inference Optimization]] (reducing model size while preserving performance).

**Limitations of AI synthesis**:
- **Superficial imitation**: Models learn surface patterns without deep understanding — can produce confident-sounding but wrong outputs
- **Potential model collapse**: Training on AI-generated data iteratively degrades quality as errors compound across generations
- **Quality control problems**: Generated data requires its own evaluation pipeline; bad generated data can be worse than no data
- **Obscure data lineage**: Hard to audit what's in synthesized datasets

**Data verification**: Generated data must be verified for correctness, especially for tasks with ground truth (math, code). Execute code, check math symbolically, or use a separate verifier model.

## Data Processing

**Inspection**: Before training, examine a random sample. Look for formatting issues, bias patterns, domain mismatch, and quality issues. The data you think you have is often not what you have.

**Deduplication**: Near-duplicate examples waste compute and can cause memorization artifacts. Techniques:
- Exact deduplication: hash-based (MD5, SHA)
- Near-deduplication: MinHash, SimHash, locality-sensitive hashing
- Semantic deduplication: cluster embeddings and remove near-neighbors

**Cleaning and filtering**:
- Remove PII (personal information)
- Filter toxic, harmful, or off-topic content
- Remove low-quality content (boilerplate, machine-generated spam)
- Language identification and filtering

**Formatting**: Consistent format is critical for instruction finetuning. Each model family has a specific chat template (e.g., Llama's `[INST]` format). Mismatched format produces poor results.

## Data-Centric vs. Model-Centric AI

Traditional ML: improve performance by improving the model architecture. Data is fixed.

Data-centric AI (Andrew Ng, Snorkel AI thesis): fix the model, improve the data. Often yields larger gains for the same effort, especially when the model is already capable.

In practice: both matter. But in the foundation model era, model architecture is often not the leverage point — data quality and coverage are.

## Connections

- [[Finetuning]] - dataset engineering is the prerequisite for finetuning; data quality determines finetuning ceiling
- [[LLM Evaluation]] - evaluation data is a special case of dataset engineering
- [[Inference Optimization]] - model distillation produces smaller models from larger ones using synthesized/distilled data
- [[Source: AI Engineering]] - Chapter 8

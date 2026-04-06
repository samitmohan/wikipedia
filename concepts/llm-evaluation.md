---
title: LLM Evaluation
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# LLM Evaluation

Evaluation is the hardest problem in AI engineering. Foundation models are open-ended: there is no single correct answer to "write me a poem" or "summarize this document," which makes ground-truth comparison impossible for most real tasks. This page covers the methodology for evaluating both foundation models themselves and AI applications built on top of them.

## Why Evaluation Is Hard

- **Open-ended outputs**: Unlike classification (spam/not spam), language generation has an unbounded output space. No exhaustive ground truth exists.
- **Expanded capabilities**: The same model may perform very differently on the same task with different prompts. Evaluation must account for the interaction between model and prompt.
- **Lack of standardization**: Public benchmarks have inconsistent methodology. Data contamination (test data appearing in training sets) inflates reported scores.
- **Scale**: Evaluating millions of model outputs manually is infeasible.

## Language Modeling Metrics

These measure how well a model predicts text — useful for comparing models but not directly interpretable as application quality.

**Entropy**: The average information content of a probability distribution. High entropy = high uncertainty.

**Cross-entropy**: Measures how well the model's predicted distribution matches the true distribution. Lower is better. The loss function used during LLM training.

**Perplexity**: `exp(cross-entropy)`. Intuition: "how many equally likely options is the model considering for the next token?" A perplexity of 10 means the model is as confused as if choosing uniformly from 10 options. Lower perplexity = better fit to the evaluation corpus. Useful for comparing models on the same domain; not useful across domains (a coding model will have high perplexity on poetry).

**Bits-per-character (BPC) / bits-per-byte (BPB)**: Cross-entropy normalized per character/byte. Allows comparison across models with different tokenizers.

## Exact Evaluation

For tasks with verifiable answers:

**Functional correctness**: Does the output work? Used for code generation — run the generated code against test cases. Applied to math (does the answer equal the ground truth?) and SQL (does the query return correct results?).

**Exact match**: String equality after normalization. Brittle — "United States" vs. "the US" would fail despite being correct.

**Approximate/fuzzy matching**: Edit distance, token overlap, n-gram matching. Handles surface-form variation.

**Lexical similarity**: BM25, TF-IDF, ROUGE, BLEU. Measure word overlap between generated output and reference. Well-understood but poor at capturing semantic equivalence.

**Embedding-based similarity**: Convert outputs to embeddings and measure cosine similarity. Captures semantic equivalence that lexical methods miss. Requires a good embedding model. Embeddings are also used in [[Retrieval-Augmented Generation]] for retrieval.

## AI as a Judge

Using an LLM to evaluate another LLM's output. Enables scalable evaluation of open-ended tasks.

**Why it works**: LLMs can reason about quality criteria in natural language, making them flexible evaluators. A well-instructed judge can apply nuanced rubrics that would be difficult to encode as code.

**How to use**:
1. Define evaluation criteria in natural language (e.g., "factual consistency", "helpfulness", "conciseness")
2. Specify a scoring system: classification (good/bad), discrete numerical (1-5), or continuous (0-1). Discrete scoring works better than continuous; narrower ranges work better than wider ones.
3. Provide examples of responses at each score level with justifications
4. Set judge temperature to 0 for reproducibility

**Reference-based vs. reference-free**: Reference-based judges compare the output to a gold-standard answer. Reference-free judges evaluate the output directly against criteria.

**Limitations**:
- **Leniency bias**: Models tend to rate outputs higher than humans do
- **Inconsistency**: The same judge prompt can produce different scores for identical inputs
- **Criteria ambiguity**: Vague criteria produce unreliable scores — requires explicit rubrics
- **Self-preference**: Models may prefer outputs that resemble their own style
- **Increased cost**: Each evaluation call costs tokens and latency
- **Position bias**: In comparative evaluation, models may favor whichever response appears first

**Which models can judge**: Larger, more capable models make better judges. As of 2024, GPT-4 and Claude are commonly used as judges.

## Comparative Evaluation

Instead of absolute scores, rank models relative to each other. Users see two model outputs side-by-side and pick the better one.

**Chatbot Arena (LMSYS)**: Crowdsourced head-to-head comparisons. Produces Elo ratings. Considered one of the most reliable public benchmarks because it uses real user queries and real preference judgments.

**Elo rating**: A system for computing relative skill levels. A model's Elo increases when it beats higher-rated opponents. Allows ranking without absolute scores.

**Challenges**:
- Scalability: O(n²) comparisons for n models
- Consistency: pairwise preferences are not always transitive
- Data contamination: public benchmarks leak into training data, inflating scores
- Prompt sensitivity: different prompting techniques can flip which model "wins"

## Evaluation Pipeline Design

From [[Source: AI Engineering]], the recommended process:

1. **Define evaluation criteria**: What makes a good output for this application? Distinguish hard attributes (must-haves: safety, format compliance) from soft attributes (nice-to-haves: tone, creativity). Tie criteria to business metrics.

2. **Create evaluation guidelines**: Written rubrics with examples. "A score of 1 means X. A score of 5 means Y. Here is an example of each." Explicit guidelines improve inter-annotator agreement and AI judge reliability.

3. **Choose evaluation methods**: Combine exact evaluation (where possible), AI-as-a-judge (for open-ended quality), and human evaluation (for calibration and high-stakes decisions). Human eval is expensive — use it to validate AI judge calibration, not for every output.

4. **Annotate evaluation data**: Create or curate a test set representative of real production queries. Watch for data contamination.

5. **Measure evaluation pipeline quality**: Is your eval getting the right signals? Does a higher score actually mean better user outcomes? Run the same pipeline twice — is it reproducible? Check metric correlation.

6. **Iterate**: As your application evolves, your evaluation criteria evolve. Update rubrics and test sets accordingly.

## Public Benchmarks

Useful for model selection but not as a direct proxy for application performance:

- **MMLU**: Broad knowledge across 57 subjects. Widely used but contaminated in many models.
- **HumanEval / MBPP**: Code generation benchmarks using functional correctness.
- **HellaSwag**: Commonsense reasoning via sentence completion.
- **ARC-C**: Grade school science questions; harder version of ARC.
- **IFEval / INFOBench**: Instruction-following benchmarks.
- **CharacterEval**: Evaluates persona consistency.

Public benchmarks are best used to eliminate clearly underperforming models, not to make fine-grained comparisons.

## Connections

- [[Prompt Engineering]] - prompt changes require re-evaluation; prompt engineering improvements are measured against eval datasets
- [[AI Application Architecture]] - evaluation drives monitoring and observability in production
- [[LLM Evaluation]] (this page) is the foundation for [[Finetuning]] workflows — eval determines when finetuning has succeeded
- [[Retrieval-Augmented Generation]] - RAG systems are evaluated on context precision, context recall, faithfulness, and answer relevance
- [[Source: AI Engineering]] - Chapters 3 and 4

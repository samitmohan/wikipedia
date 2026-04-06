---
title: Prompt Engineering
tags: [concept, cs]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Prompt Engineering

The practice of designing inputs to language models to elicit desired outputs without updating model weights. Ranges from basic instruction formatting to multi-step reasoning chains and structured output generation.

## Basic Prompt Structure

A prompt typically contains some combination of:
- **System prompt**: Context and behavioral instructions
- **Persona**: Role the model should adopt
- **Instructions**: What the model should do
- **Context / examples**: Supporting information or few-shot demonstrations
- **Output format**: Structure expected from the model

Primacy effect: information placed early in the prompt has disproportionate influence.

## Instruction-Based Prompting

Direct, explicit instructions. Key: be specific, avoid ambiguity, state format expectations. To reduce hallucination: tell the model to say "I don't know" when uncertain, provide source documents for citation.

## In-Context Learning

Provide examples directly in the prompt; model infers the task pattern.

- **Zero-shot**: Instructions only, no examples
- **One-shot**: One example
- **Few-shot**: Multiple examples (typically 3-8)

Example selection matters: choose representative, diverse examples.

## Chain Prompting

Break complex problems into sequential sub-prompts. Output of one becomes input to the next. Benefits: access to intermediate outputs, easier debugging, each step is simpler.

## Reasoning Techniques

**Chain-of-Thought (CoT)**: Ask the model to "think step by step" before giving the final answer. Forces externalized intermediate reasoning. Significantly improves math, logic, multi-step tasks. Works best with larger models.

**Self-Consistency**: Sample multiple reasoning paths with temperature > 0. Take majority vote over final answers. More robust than single greedy decode.

**Tree-of-Thought (ToT)**: Explore intermediate reasoning steps as a tree. Evaluate partial solutions, prune dead ends, continue promising branches. More compute-intensive but handles complex search problems.

## Output Verification and Constrained Generation

**Constrained sampling (grammar-based)**: Force output to follow a grammar or schema (e.g., valid JSON). Libraries: LMQL, Guidance, Guardrails. Eliminates parsing failures in production.

**Output examples in prompt**: Show the model the desired format directly. Combines with few-shot.

## Agents and Tool Use

**ReAct (Reasoning + Acting)**: Interleave reasoning traces with tool calls. Model thinks, calls a tool, observes result, thinks again. Grounded reasoning against real-world APIs. See [[AI Agents]].

## LangChain Patterns

Chains connect prompts, LLMs, and tools sequentially. Memory patterns:
- **Conversation buffer**: Full history injected into every prompt
- **Windowed buffer**: Last N turns only
- **Conversation summary**: Summarize history to compress context

## Relation to Fine-Tuning

Prompt engineering is the low-cost alternative to fine-tuning. Fine-tuning becomes necessary when: task requires consistent specialized output at scale, model needs domain knowledge, or long prompts are too costly.

## Related Concepts

- [[LLM Fine-Tuning]] — alternative to prompt engineering
- [[Retrieval-Augmented Generation]] — augments prompt with retrieved documents
- [[AI Agents]] — extends prompting into multi-step tool-using systems

## Defensive Prompt Engineering

Security concerns specific to production LLM deployments. See [[AI Application Architecture]] for the system-level response.

**Prompt injection**: Malicious content in user-provided data (documents, webpages) that hijacks the model's instructions. Indirect injection is especially dangerous in agentic systems with internet access.

**Jailbreaking**: User inputs crafted to bypass safety guidelines:
- Direct manual hacking: roleplay scenarios, instruction negation
- Automated attacks: using other models to generate adversarial prompts

**Proprietary prompt exposure**: System prompts can be extracted through adversarial inputs. Don't embed secrets in system prompts.

**Defenses**: Input filtering, output filtering, model-level post-training, system-level sandboxing.

## Sampling and Prompt Sensitivity

Prompt changes can cause large performance swings. From [[Source: AI Engineering]]: Google's Gemini Ultra scored 83.7% on MMLU with 5-shot prompting vs. 90.04% with CoT@32 — same model, different prompting strategy. This means:
- Benchmarks are not comparable unless prompting conditions are identical
- Evaluation datasets must be re-run when prompts change
- Temperature, top-k, top-p settings interact with prompt design

## Sources

- [[Source: Hands-On Large Language Models]] — chapters 6, 7
- [[Source: AI Engineering]] — Chapter 5

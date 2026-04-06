---
title: LangChain
tags: [entity, tool]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# LangChain

An open-source Python/JavaScript framework for building LLM-powered applications. Provides abstractions for composing LLMs with prompts, memory, tools, and chains into complex pipelines.

## Core Concepts

**Chains**: Sequential compositions of LLM calls, prompt templates, and tools. The namesake abstraction. A chain takes an input, passes it through components in order, and returns an output. Chains can be composed: output of one chain feeds into the next.

**Prompt Templates**: Reusable prompt structures with variable slots. Defined once, reused across calls. Prevents copy-paste errors with model-specific templates.

**Memory**: Gives LLMs conversation history:
- `ConversationBufferMemory`: Full history injected into every prompt. Accurate, context-length constrained.
- `ConversationBufferWindowMemory`: Last N turns only. Bounds context growth.
- `ConversationSummaryMemory`: Summarizes history to compress. Loses detail, preserves substance.

**Agents**: LLMs that reason about which tools to call and execute multi-step plans. Powered by ReAct: Reason + Act. The LLM generates a thought, selects a tool, observes the result, and iterates.

**Model I/O**: Abstractions for loading models (local GGUF via llama-cpp-python, OpenAI API, etc.) and post-processing outputs.

## Loading Local Quantized Models

LangChain integrates with `llama-cpp-python` to load GGUF quantized models locally. The model is loaded once and queried via `LlamaCpp` wrapper. Useful for running models without a GPU cluster.

## ReAct in LangChain

```python
# Conceptual pattern
agent = initialize_agent(tools, llm, agent=AgentType.REACT_DOCSTORE)
agent.run("Question requiring tool use")
```

The agent loop: think → select tool → call tool → observe → think again → repeat until answer.

## Usage Pattern

LangChain's LCEL (LangChain Expression Language) uses pipe syntax:
```python
chain = prompt | llm  # compose prompt template with model
chain.invoke({"input_prompt": "..."})
```

## Related Concepts

- [[AI Agents]] — agents are a core LangChain feature
- [[Prompt Engineering]] — chains and templates automate prompt construction
- [[Inference Optimization]] — llama-cpp-python for local quantized model loading
- [[Source: Hands-On Large Language Models]] — chapter 7

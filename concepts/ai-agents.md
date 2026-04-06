---
title: AI Agents
tags: [concept, cs, llm, agents]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# AI Agents

LLM-powered systems that reason about a goal, choose actions, observe results, and iterate until the goal is achieved. The difference between a chatbot (one response) and an agent (a loop).

## Core Insight

An agent is not a different model - it's the same LLM wrapped in a program that lets it take actions and feed results back into itself. The intelligence comes from the model; the agency comes from the loop.

## The ReAct Pattern

ReAct (Reasoning + Acting, Yao et al. 2023): interleave chain-of-thought reasoning with tool actions.

```
Thought: I need to find the current price of AAPL
Action: search_web("AAPL stock price today")
Observation: AAPL is trading at $189.23
Thought: Now I have the price, I can answer the question
Answer: AAPL is currently at $189.23
```

Each iteration: Think → Act → Observe → Update. Repeat until goal met or budget exhausted.

## Tool Use / Function Calling

The LLM outputs structured JSON specifying which tool to call and with what arguments. The harness executes the tool and returns the result as the next message.

**Tool categories for a coding agent** (from Claude Code's design):
1. Read tools (file read, grep, glob, web fetch)
2. Write tools (file edit, create)
3. Execute tools (bash commands)
4. Agent delegation (spawn sub-agents)
5. UI tools (ask user, display)

## Memory Architecture

Agents need multiple memory systems for long-running tasks:

**Working memory**: the current context window (LLM prompt). Finite; must be managed.

**External/long-term memory**: vector database or file storage. Agent retrieves relevant memories at each step. Enables multi-session continuity.

**Episodic memory**: summarized history of past interactions. Older messages are summarized and stored; summaries are injected at context start.

**Memory consolidation**: when context fills up, summarize and compress older messages before they're evicted.

## Planning Approaches

**ReAct (reactive)**: interleave thought+action. Simple, flexible, but may be inefficient (many LLM calls).

**ReWOO (Reasoning Without Observation)**: plan all steps upfront using placeholders, then execute steps in parallel where possible. Much fewer LLM calls (1 planning call vs. 10+ for ReAct on complex tasks).

**Plan-and-Execute**: separate planning phase and execution phase. More structured, better for complex multi-step tasks.

## Multi-Agent Systems

Agents can spawn sub-agents for parallel work:

**Orchestrator-worker pattern**: one coordinator agent breaks work into tasks, dispatches to specialist sub-agents, collects results.

**Handoff pattern**: agent passes context to another agent specialized for the next phase (e.g., research agent → writing agent → review agent).

**Why sub-agents**: each operates in its own context window (no pollution), tasks run in parallel, specialization.

## Tool Safety

**Permission tiers**: read-only (safe, auto-approved), write/execute (require confirmation), destructive (require explicit approval).

**Sandboxing**: run code in isolated environments.

**Clarification before action**: for ambiguous or high-risk operations, ask the user before proceeding.

## Agent Memory: Working vs. Long-Term

```python
# Pseudo-code for memory consolidation
if len(messages) > threshold:
    summary = llm.summarize(messages[:oldest_N])
    memory_store.save(summary)
    messages = messages[oldest_N:]  # evict oldest
    messages.insert(0, retrieved_summary)
```

## Key Challenges

- **Context management**: long tasks overflow context windows; need summarization/compression
- **Error recovery**: when tools fail, agent must diagnose and retry or replan
- **Hallucinated tool calls**: model may invoke tools with wrong arguments
- **Cost**: many LLM calls per task; balancing quality vs. token cost

## Connections

- [[Model Context Protocol]] - standard tool interface for agents
- [[Reasoning Models]] - CoT/ReAct are foundational
- [[Claude Code]] - production coding agent implementation
- [[Retrieval-Augmented Generation]] - retrieval as an agent tool

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapters 10-11

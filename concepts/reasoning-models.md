---
title: Reasoning Models
tags: [concept, cs, llm, rlhf, reasoning]
created: 2026-04-06
updated: 2026-04-06
sources: 2
---

# Reasoning Models

Models trained to produce explicit intermediate reasoning steps before answering. Combines chain-of-thought prompting with reinforcement learning to teach models to think before they speak.

## Chain-of-Thought (CoT)

**Problem**: LLMs compressing multi-step reasoning into a single forward pass often fail - no "scratch paper."

**Solution**: Prompt the model to output intermediate steps before the final answer. Simply adding "Let's think step by step" dramatically improves accuracy on math, logic, and planning tasks.

**Why it works**: Decomposes complex problems into a tree of simpler sub-problems. Each sub-problem is within the model's direct-answer capability. Intermediate results feed forward.

**Variants**:
- **Few-shot CoT**: provide worked examples with reasoning in the prompt (more reliable)
- **Zero-shot CoT**: just append "Let's think step by step" (convenient, surprisingly effective)

**Key caveat**: emergent capability - works well only in 100B+ parameter models. In smaller models, CoT may degrade performance.

**Limitations**: reasoning can be unfaithful (post-hoc rationalization), hallucinated steps compound, prompt-sensitive, higher latency.

## RLHF (Reinforcement Learning from Human Feedback)

Three-stage pipeline to align models with human preferences:

**Stage 1 - SFT**: supervised fine-tuning on demonstration data to create an instruction-following model.

**Stage 2 - Reward Model**: train on human pairwise preferences. Bradley-Terry model:
```
P(y₁ > y₂ | x) = sigmoid(r(x, y₁) - r(x, y₂))
```
Loss: minimize -log(sigmoid(r(preferred) - r(rejected))).

**Stage 3 - PPO**: use RL to optimize the language model against the reward model.
- Policy: the LM itself
- Action: generating next token
- Reward: reward model score for the complete response

**KL penalty** is critical - prevents reward hacking by keeping the fine-tuned model close to the SFT reference:
```
maximize E[R(x, y)] - β · KL(π_θ || π_ref)
```

PPO requires 4 models in memory: policy, reference policy, reward model, critic. This enormous memory footprint motivated GRPO.

## GRPO (Group Relative Policy Optimization)

DeepSeek's memory-efficient alternative to PPO. **Eliminates the critic model** by using a group of sampled responses as the baseline.

**Core idea**: sample G responses for each prompt, score them all, compute relative advantages:
```
A_i = (r_i - mean(r₁,...,r_G)) / std(r₁,...,r_G)
```

Responses better than the group average get positive advantage; worse ones get negative. No critic needed - the group statistics replace it.

**Loss**:
```
L_GRPO = -E[min(ratio_i · A_i, clip(ratio_i, 1-ε, 1+ε) · A_i)] + β · KL(π_θ || π_ref)
```

The reward function can be rule-based (e.g., "is the math answer correct?") - no expensive reward model required.

**Comparison**:
| | PPO | GRPO |
|--|-----|------|
| Models in memory | 4 | 2-3 |
| Baseline | Learned critic | Group mean |
| Variance | Low (critic) | Moderate (group) |
| Complexity | High | Simple |
| Used by | OpenAI (ChatGPT) | DeepSeek (R1, V3) |

## Test-Time Compute

Spending more compute at inference rather than training. A smaller model thinking longer can outperform a larger model answering immediately.

**Best-of-N sampling**: generate N complete responses, score with a verifier, return the best. Embarrassingly parallel, highly effective.

**Beam search over reasoning**: maintain top-K partial solutions, expand using a Process Reward Model (PRM) that scores intermediate states. Prune low-scoring branches at each step.

**Tree of Thought (ToT)**: explore multiple reasoning paths simultaneously, backtrack when paths are unpromising. Each node is a reasoning state; the tree is searched using BFS/DFS/beam search.

**Key insight**: PRMs (process reward models) score reasoning steps, not just final answers. Enables guided search over thought sequences.

## Reasoning-Oriented Models in the Wild

From [[Source: LLM Architecture Gallery]]:
- **DeepSeek R1** (Jan 2025): reasoning-tuned V3 (671B/37B-active MoE, MLA, MIT licensed). Same architecture as V3, different post-training.
- **INTELLECT-3** (106B): large-scale RL post-training of GLM-4.5-Air (106B/12B-active MoE, GQA). Built by Prime Intellect using distributed training. The architecture is unchanged from GLM-4.5-Air; the reasoning capability comes entirely from RL training.
- **Sarvam** (30B and 105B): Indian-language focused; described as "reasoning-oriented." Uses GRPO-style RL training.

The pattern is consistent: reasoning models reuse a base architecture unchanged and apply RL post-training (GRPO or similar) to elicit explicit chain-of-thought.

## Connections

- [[Transformer Architecture]] - base model being trained
- [[DeepSeek Architecture]] - GRPO used for DeepSeek R1 training; V3 architecture is R1's base
- [[AI Agents]] - ReAct loop extends chain-of-thought to action

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 5
- [[Source: LLM Architecture Gallery]] - DeepSeek R1, INTELLECT-3, Sarvam fact sheets

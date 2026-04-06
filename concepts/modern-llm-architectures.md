---
title: Modern LLM Architectures
tags: [concept, cs, llm, transformers, moe, mamba]
created: 2026-04-06
updated: 2026-04-06
sources: 3
---

# Modern LLM Architectures

Survey of the major architectural families in production and research, their design choices, and tradeoffs.

## GPT (Decoder-Only Transformer)

The decoder-only design strips the encoder from the original Transformer, using a single stack with causal masking. Benefits: simpler to scale, same architecture handles understanding and generation, in-context learning emerges naturally from autoregressive formulation.

Evolved: GPT-2 → GPT-3 → GPT-4 (rumored ~1.8T MoE). Each generation primarily a scale increase with minor architectural refinements.

## LLaMA: The Open-Source Blueprint

Meta's LLaMA introduced architectural refinements that became the standard across virtually all open-source LLMs (Mistral, Qwen, Gemma, Yi, DeepSeek):

**RMSNorm**: drops mean-centering from LayerNorm, uses only RMS. ~33% fewer ops, same quality.
```
y = x / sqrt(mean(x²) + ε) * γ
```

**RoPE (Rotary Position Embeddings)**: encodes position by rotating Q/K vectors in 2D subspaces. Position-dependent angle per dimension. Relative positions emerge from dot products - no extra parameters, better length extrapolation than learned absolute PEs.

**SwiGLU**: gated activation replacing GELU in the FFN:
```
FFN(x) = (Swish(x · W_gate) ⊙ (x · W_up)) · W_down
```
Uses 3 weight matrices (vs. 2 for standard FFN); d_ff reduced to 2/3 × 4d to match parameter count.

**GQA (Grouped Query Attention)**: share K and V heads across groups of query heads.
- MHA: 4Q, 4K, 4V → highest quality, most KV cache
- MQA: 4Q, 1K, 1V → fastest inference, some quality loss
- GQA: 4Q, 2K, 2V → best tradeoff (used in LLaMA 2/3)

## Attention Evolution: MHA → GQA → MLA

Three generations of attention design, each targeting the KV cache bottleneck:

**MHA (Multi-Head Attention)**: each head has its own K and V projections. KV cache grows as `2 × n_layers × n_heads × d_head × seq_len`. At 128K context and 32 layers this becomes hundreds of MB per sequence.

**GQA (Grouped Query Attention)**: multiple query heads share one K/V head. Reduces KV cache by `n_query_heads / n_kv_groups`. Llama 3 8B uses 8 KV heads for 32 query heads (4x reduction). Became the 2024 standard for dense models.

**MLA (Multi-Head Latent Attention)**: DeepSeek's breakthrough. Rather than caching K and V tensors, cache a single low-rank latent vector `c_KV` per token. K and V are reconstructed on-the-fly via up-projection matrices. Achieves 50-80x KV cache reduction vs MHA. The tradeoff: extra compute at inference for the up-projection.

```
# MLA cache per token (conceptual)
c_KV = W_down · h          # compress: d_model → d_latent (tiny)
K, V = W_K · c_KV, W_V · c_KV   # reconstruct at attention time
```

MLA was a [[DeepSeek Architecture]] innovation (V2, 2024). By 2025 it had spread to Mistral Large 3 (673B), Kimi K2/K2.5 (1T), Sarvam 105B, Mistral Small 4, GLM-5 - becoming the standard for large MoE models where serving cost is dominated by KV cache size.

**KV cache per token (bf16) across families** (from [[Source: LLM Architecture Gallery]]):
- MHA baseline (OLMo 2 7B): ~512 KiB/token
- GQA typical (Llama 3): ~32-128 KiB/token
- MLA (DeepSeek V3, Kimi K2): ~6 KiB/token
- Mamba-2 / SSM: O(1) fixed state (independent of seq len)

## Mixture of Experts (MoE)

Replaces each dense FFN with N expert sub-networks. A router selects top-K experts per token:

```
output = Σ w_i · Expert_i(h)
```
where weights are softmax-normalized routing probabilities for selected experts.

**Key property**: decouples total parameters (capacity/knowledge) from active parameters (compute per token). Mixtral 8x7B: 46.7B total, ~12.9B active → 70B-class quality at 13B-class speed.

**Load balancing loss** prevents expert collapse:
```
L_balance = α · N · Σᵢ(fᵢ · Pᵢ)
```
where fᵢ = fraction of tokens routed to expert i, Pᵢ = average routing probability.

**MoE memory paradox**: all expert weights must be loaded even though most are inactive per token. Mixtral 8x7B uses 12.9B FLOPs/token but needs 93 GB to store all 46.7B params.

Switch Transformer (Google): top-1 routing, up to 2048 experts. Mixtral: top-2 of 8. DeepSeek-V3: top-8 of 256 + 1 shared expert.

## MoE Design Patterns

Modern MoE models differ not just in expert count but in structural decisions around routing, shared experts, and block composition.

**Dense prefix**: some initial layers are dense (no routing) before MoE layers begin. Provides stable early representations that the routing network can use reliably. Used in DeepSeek V3.

**Shared expert**: one or more experts always receive every token, regardless of routing decisions. DeepSeek V3 uses 1 shared + top-8 routed of 256. The shared expert acts like a residual "always-on" computation for common knowledge; the routed experts specialize. Qwen3 deliberately omits shared experts, using only routed.

**Expert count and active ratio**: a critical design axis.

| Model | Total Params | Active Params | Experts | Active Ratio |
|-------|-------------|---------------|---------|--------------|
| Mixtral 8x7B | 46.7B | ~12.9B | 8 | ~27% |
| DeepSeek V3 | 671B | ~37B | 256 + 1 shared | ~5.5% |
| Qwen3 235B-A22B | 235B | 22B | ~128 | ~9.4% |
| Llama 4 Maverick | 400B | ~17B | - | ~4.3% |
| Kimi K2 | 1T | ~32B | - | ~3.2% |
| Step 3.5 Flash | 196B | - | - | - |

Active ratios across the gallery range from 3.2% to 17.1%. The trend is toward more experts at lower active ratio - maximizing parameter diversity while keeping per-token compute fixed.

**Fewer, larger experts (Llama 4 Maverick)**: rather than many small experts, use fewer larger ones. Reduces routing complexity and expert load-balancing overhead at the cost of less specialization granularity.

**Alternating dense/MoE blocks**: Llama 4 Maverick interleaves full dense transformer blocks with MoE blocks. Dense blocks maintain full-parameter representations at key positions; MoE blocks handle the majority of layers cheaply.

**Multi-Token Prediction (MTP)**: Step 3.5 Flash uses MTP-3, predicting 3 tokens per forward pass. Increases throughput at inference without changing the base architecture. Also used in DeepSeek V3.

**Expert parallelism**: at 100B+ scale, experts are sharded across GPUs. Each GPU holds a subset of experts; the all-to-all routing communication becomes the critical bottleneck. See [[Distributed Training]] and [[Model Parallelism for Inference]].

## Positional Encoding Variants

**RoPE (Rotary Position Embeddings)**: rotate Q/K vectors in 2D pairs by position-dependent angles. Relative positions are captured in the dot product. No extra parameters. Better length extrapolation than learned absolute PEs. Universal standard by 2024.

**YaRN (Yet another RoPE extensioN)**: extends RoPE to context lengths beyond training by applying different scaling factors to different frequency components. Low-frequency dimensions (encoding long-range distance) are scaled more aggressively; high-frequency dimensions (encoding local distance) are scaled less. Allows 4-8x context extension with minimal quality loss. Used to extend Llama 3 from 8K to 128K context.

**NoPE (No Positional Encoding)**: deliberately omit RoPE in some layers. SmolLM3 (3B) applies NoPE every 4th layer; Sarvam 105B also uses NoPE layers. The hypothesis: some layers benefit from being position-agnostic, processing purely content-based representations. Acts as an ablation within the network rather than eliminating position encoding globally.

**Absolute learned PEs**: original GPT-2 design. Adds a learned vector per position to token embeddings. Simple but does not generalize to lengths beyond training.

**Partial RoPE**: MiniMax M2 applies RoPE only to some dimensions, leaving others without positional encoding. A hybrid between RoPE and NoPE.

## Hybrid / Linear Attention Architectures

Beyond full SSM (Mamba), a wave of 2025 models interleave attention layers with efficient alternatives:

**DeltaNet / Gated DeltaNet**: linear attention variant with a delta-rule update. Cheaper than full attention. Qwen3 Next (80B-A3B) uses a 3:1 ratio of Gated DeltaNet layers to full attention layers. Qwen3.5 (397B) extends this recipe.

**Kimi Delta Attention**: Moonshot AI's variant. Kimi Linear (48B-A3B) uses 7 MLA layers + 20 Kimi Delta Attention layers - a 3:1 linear-to-full ratio similar to Qwen3 Next but combining linear attention with MLA rather than GQA.

**Lightning Attention**: Moonshot's linear attention variant for Ling 2.5 (1T). Combined with MLA for the full-attention minority of layers.

The convergent pattern: ~3:1 or 4:1 ratio of efficient layers to full attention layers. Full attention is kept for in-context learning and rare long-range retrieval; linear/SSM layers handle the majority of computation cheaply.

## Normalization Choices

**Pre-norm vs. Post-norm**: almost universal shift to pre-norm (normalize input before attention/FFN). Easier to train at depth. OLMo 2 (7B) is a notable exception using post-norm, combined with QK-Norm.

**RMSNorm**: replaces LayerNorm. Drops mean-centering, uses only root-mean-square normalization. Cheaper to compute, empirically equivalent quality.

**QK-Norm**: normalizes the Q and K vectors before computing attention scores. Prevents attention logit explosion at large scale, which can cause training instability. Adopted widely in 2025 models: Qwen3, Gemma 3/4, OLMo 2/3, MiniMax M2/M2.5, GLM-4.5/4.7. Often paired with post-norm (OLMo 2) or used alongside pre-norm (most others).

## Sliding-Window Attention

Local attention (attending only to a window of recent tokens) alternated with global attention (full context). Benefits: O(n·w) complexity for local layers where w is window size; global layers maintain full context capability.

Common ratios in the gallery:
- 3:1 local:global (Gemma 3/4, some Llama 4 configurations)
- 5:1 local:global (Arcee Trinity, Step 3.5 Flash)

Local layers handle most of the computation cheaply; global layers (placed periodically) enable cross-document reasoning and long-range dependencies.

## Mamba (State Space Models)

**Problem**: transformers scale O(n²) with sequence length for attention computation.

SSMs map input → latent state → output with O(n) complexity:
```
h_k = A_bar · h_{k-1} + B_bar · x_k
y_k = C · h_k
```

**Mamba's key innovation**: selective scan. Makes B, C, and delta input-dependent (computed from the token), allowing the model to selectively filter or preserve information based on content. Linear complexity with content-aware state transitions.

**Mamba vs. Attention**:
| | Transformer | Mamba |
|--|-------------|-------|
| Sequence complexity | O(n²) | O(n) |
| KV cache | O(n) | O(1) fixed state |
| Long-range retrieval | Excellent (direct) | Good (compressed) |
| Inference throughput | Baseline | ~5x faster on long seqs |
| Maturity | Highly mature | Rapidly developing |

**Hybrid (Jamba)**: combines transformer blocks and Mamba blocks. Best of both: long-context efficiency + strong in-context learning.

## Multimodal Architectures

**Vision Transformer (ViT)**: split image into patches (e.g., 16×16 px), linearly project each to a token, process with transformer encoder. CLIP ViT-L/14 produces 256 tokens of dim 1024.

**LLaVA approach** (late fusion):
1. Frozen CLIP ViT encodes image → visual tokens
2. Small MLP projector maps to LLM embedding space
3. Visual tokens prepended to text tokens, fed to LLM

Training: Stage 1 - train projector only (595K pairs, ViT+LLM frozen). Stage 2 - fine-tune LLM + projector (158K instruction data, ViT frozen).

**Cross-attention fusion**: weave visual information into every LLM layer (deeper integration but modifies architecture). BLIP-2 uses Q-Former adapter; Flamingo uses Perceiver resampler.

Video: sample frames, encode each with ViT, temporal pooling/attention to compress.

## Diffusion Transformers (DiT)

Replaces U-Net backbone in diffusion models with a uniform transformer stack. Scales more predictably. Used in DALL-E 3, Stable Diffusion 3, Sora.

**AdaLN conditioning**: timestep t and class/text embeddings compute scale (γ) and shift (β) parameters for layer normalization, allowing the model to modulate behavior at each denoising step.

**Latent diffusion**: run diffusion in compressed VAE latent space (e.g., 64×64×4 instead of 512×512×3 = 48x fewer dimensions).

**Classifier-free guidance (CFG)**:
```
ε_guided = ε_uncond + w · (ε_cond - ε_uncond)
```
w > 1 amplifies conditioning signal. Higher w → higher quality but less diversity.

## Architecture Landscape (2024-2026)

Data from [[Source: LLM Architecture Gallery]] (51 models, GPT-2 to 1T-param systems):

**Decoder types in production**:
- Dense transformer: GQA + RoPE is the 2024-2025 standard (Llama 3/3.2, Mistral Small 3.1, Qwen3, Phi-4, Gemma 3/4)
- Sparse MoE: dominant at 100B+ scale; GQA or MLA attention; typically 3-17% active params
- Hybrid (SSM + Attention): emerging tier - Mamba-2/GQA (Nemotron 3), DeltaNet/Gated Attention (Qwen3 Next, Qwen3.5), linear attention/MLA (Kimi Linear, Ling 2.5)
- Recurrent: xLSTM (7B) - sole example, no self-attention

**KV cache per token (bf16)**: ranges from 6 KiB (MLA/Mamba models) to 512 KiB (MHA, OLMo 2 7B). MLA is 50-80x more cache-efficient than MHA.

**Context growth**: 1,024 tokens (GPT-2, 2019) → 1,000,000 tokens (Llama 4 Maverick, Nemotron 3 Nano, 2025).

**Convergent design choices (2025)**:
- QK-Norm: normalizes Q and K vectors before attention; adopted by Qwen3, Gemma 3/4, OLMo 2/3, GLM, MiniMax for training stability
- Sliding-window + global attention: alternating local (SWA) and full-context layers; used by Gemma 3/4, Llama 4, OLMo 3, GPT-OSS, Arcee Trinity, Step 3.5
- NoPE layers (no positional encoding): some layers in SmolLM3 and Sarvam 105B deliberately omit RoPE

**MLA adoption beyond DeepSeek**: Mistral Large 3 (673B), Kimi K2/K2.5 (1T), Sarvam 105B, Mistral Small 4 (119B), GLM-5 (744B) all adopted MLA - it is becoming the standard for large MoE serving.

**OpenAI's GPT-OSS** (Aug 2025, Apache 2.0): MoE with alternating sliding-window/global GQA. 117B total/5.1B active (120B variant) and 21B total/3.6B active (20B variant).

## Notable Model Snapshots

Quick reference for key architectural choices per model (from [[Source: LLM Architecture Gallery]]):

### Dense Transformers
| Model | Params | Attention | Pos Enc | Norm | Context | Notable |
|-------|--------|-----------|---------|------|---------|---------|
| GPT-2 XL | 1.5B | MHA | Absolute learned | Pre-norm | 1K | Historical baseline |
| Llama 3 | 8B | GQA (8 KV heads) | RoPE | Pre-norm RMSNorm | 8K | Open-source standard |
| Llama 3.2 | 1B | GQA (16 layers) | RoPE | Pre-norm RMSNorm | 128K | Efficient small |
| OLMo 2 | 7B | GQA | RoPE | Post-norm + QK-Norm | 4K | Unusual post-norm |
| Gemma 3 | 27B | GQA + SWA (3:1) | RoPE | Pre-norm RMSNorm | 262K | 262K vocab, heavy local attn |
| Phi-4 | 14B | GQA | RoPE | Pre-norm RMSNorm | 16K | Data-efficient Microsoft model |
| SmolLM3 | 3B | GQA + NoPE every 4th | RoPE + NoPE | Pre-norm RMSNorm | 128K | NoPE ablation experiment |

### Sparse MoE
| Model | Total | Active | Attention | Notable |
|-------|-------|--------|-----------|---------|
| DeepSeek V3 | 671B | ~37B | MLA | Dense prefix, 1 shared + 256 experts, MTP |
| DeepSeek V3.2 | 671B | ~37B | MLA + Sparse Attn | Adds DeepSeek Sparse Attention |
| Qwen3 | 235B | 22B | GQA | No shared expert (vs DeepSeek) |
| Llama 4 Maverick | 400B | ~17B | GQA + SWA | Alternating dense/MoE blocks, 1M context |
| Kimi K2 | 1T | ~32B | MLA | Scales DeepSeek V3 recipe to 1T |
| MiniMax M2 | 230B | - | GQA + partial RoPE | Per-layer QK-Norm |
| Step 3.5 Flash | 196B | - | GQA + SWA | MTP-3 for throughput |

### Hybrid / Linear Attention
| Model | Total | Active | Layers | Ratio |
|-------|-------|--------|--------|-------|
| Qwen3 Next | 80B | 3B | Gated DeltaNet + attention | 3:1 linear:full |
| Kimi Linear | 48B | 3B | Kimi Delta Attention + MLA | 20 delta + 7 MLA |
| Ling 2.5 | 1T | - | Lightning Attention + MLA | - |
| Nemotron 3 Nano | 30B | 3B | Mamba-2 + GQA (MoE) | Interleaved |
| xLSTM | 7B | 7B | mLSTM blocks only | No self-attention |

## Architecture Decision Guide

| Scenario | Choice | Reason |
|----------|--------|--------|
| General chatbot | Dense Transformer | Best quality, mature tooling |
| Maximum quality | Large MoE | Best quality per training FLOP |
| Edge/mobile | Small Dense (1-3B) | MoE memory paradox |
| Long docs (100K+) | Mamba or Hybrid | Linear complexity |
| High-throughput serving | MoE + expert parallelism | More tokens/sec |
| Image understanding | LLaVA multimodal | Proven pattern |
| Image/video generation | DiT | State-of-the-art quality |
| Real-time streaming | Mamba/SSM | O(1) state update |

## Connections

- [[Transformer Architecture]] - foundational GPT architecture
- [[DeepSeek Architecture]] - MoE deep dive; MLA and shared-expert design adopted widely
- [[Distributed Training]] - training these architectures at scale
- [[Inference Optimization]] - serving them efficiently; KV cache size is a key metric
- [[Small Language Models]] - SmolLM3, Phi-4, Nanbeige 4.1, Gemma 3 270M as compact cases
- [[Reasoning Models]] - DeepSeek R1 and INTELLECT-3 in the gallery

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 6
- [[Source: LLM Architecture Gallery]] - 60+ model fact-sheet reference; architecture trends 2019-2026; primary source for model snapshots, MoE patterns, KV cache data
- [[Source: Build a Large Language Model (From Scratch)]] - GPT-2 architecture implementation detail; GQA, RoPE, SwiGLU mechanics

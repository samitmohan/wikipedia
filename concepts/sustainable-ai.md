---
title: Sustainable AI
tags: [concept, cs, ml-systems, sustainability]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Sustainable AI

Engineering discipline that elevates environmental impact to a first-class design constraint alongside performance and cost. AI's energy consumption has reached industrial scale; sustainability is now a hard engineering constraint, not an afterthought.

## The Scale of the Problem

- Training a single state-of-the-art LLM can consume as much electricity as **100 US homes use in a year**
- Carbon footprint equivalent to hundreds of transatlantic flights
- Computational demands are growing faster than Moore's Law improvements in hardware efficiency
- Data center water consumption for cooling: significant and growing (Microsoft disclosed ~700K liters for GPT-3 training)

GPT-3 training: ~314 sextillion FLOPs (3.14 × 10²³) at substantial cost. This number is often cited but the carbon footprint depends heavily on the energy grid mix (coal vs renewable).

## AI Triangle of Impact

Training dominates the upfront cost. Inference dominates total lifecycle cost (if widely deployed).

**Training vs inference energy**:
- A single training run is expensive but happens once (or rarely)
- If the model serves 1M queries/day, total inference energy can exceed training energy within months
- Cost-optimize the full lifecycle, not just training

**Energy breakdown for inference**:
- Compute (GPU/TPU): dominant cost
- Memory (DRAM refresh, HBM): significant for large KV caches
- Networking: inter-datacenter data transfer
- Cooling infrastructure: typically adds 30-60% overhead (PUE - Power Usage Effectiveness)

## Carbon Accounting

**Carbon intensity** of computation = compute energy × grid carbon intensity (kg CO₂/kWh).

Grid carbon intensity varies enormously:
- Coal-heavy grid: ~800g CO₂/kWh
- Norwegian hydropower: ~15g CO₂/kWh
- US average: ~400g CO₂/kWh

Same training run can have 50× different carbon footprint depending on datacenter location and time of day.

**Carbon-aware scheduling**: delay non-urgent training jobs to run during periods of high renewable availability. Google and Microsoft have implemented this.

**Scope definitions** (corporate carbon accounting):
- Scope 1: direct emissions from owned sources
- Scope 2: indirect emissions from purchased electricity
- Scope 3: value chain emissions (hardware manufacturing, employee travel)

## Hardware Lifecycle Assessment

Manufacturing AI hardware is itself energy and resource intensive:
- **Manufacturing phase**: silicon fabrication (TSMC 3nm process) requires high-purity chemicals, ultra-pure water
- **Use phase**: power consumption over hardware lifetime (typically 3-5 years)
- **Disposal phase**: e-waste; hazardous materials (lead, cadmium, rare earth elements)

**Embodied carbon**: carbon emitted to manufacture hardware, before it runs a single training step. For edge devices (billions of TinyML sensors), manufacturing dominates total lifecycle carbon.

## Engineering Solutions

### Algorithmic Efficiency
- Model optimization (pruning, quantization, distillation) reduces compute per inference → direct energy savings. See [[Model Optimization]].
- Architecture efficiency (efficient attention, MoE) reduces training FLOPs
- Data efficiency: training on fewer but higher-quality tokens reduces training cost (Chinchilla insight, see [[Scaling Laws]])

### Infrastructure Optimization
- **PUE (Power Usage Effectiveness)**: ratio of total datacenter power to IT power. PUE 1.0 = perfect; typical datacenter: 1.4-1.6; Google hyperscale: ~1.1.
- **Renewable energy procurement**: Power Purchase Agreements (PPAs) for wind/solar
- **Cooling optimization**: liquid cooling, outside air cooling, immersion cooling
- **Hardware utilization**: higher GPU utilization = better energy per useful computation (idle GPUs still draw power)

### Carbon-Aware Practices
- Run training in datacenters with lower carbon intensity
- Schedule batch jobs during renewable-rich hours
- Co-locate training near renewable energy sources

### Case Study: DeepMind + Google
DeepMind applied RL to optimize datacenter cooling decisions. Reduced cooling energy by ~40% without hardware changes. Demonstrates that ML can optimize its own infrastructure.

## E-Waste

AI hardware obsolescence creates electronic waste:
- GPU generations turn over every 2-3 years (A100 → H100 → B200)
- Billions of IoT/TinyML devices with 2-5 year lifespans
- E-waste contains hazardous materials (mercury, lead) and valuable recoverable materials (gold, copper)

**Disposable electronics trend**: single-use smart sensors (Amazon Dash, tracking tags) create large waste streams.

**Mitigation**: modular hardware design, hardware longevity programs, manufacturer take-back schemes.

## Policy and Regulation

- EU AI Act: transparency requirements, some energy reporting obligations
- US Executive Order on AI: safe/responsible development without specific energy mandates yet
- Emerging: mandatory carbon disclosure for large AI deployments
- Self-regulation: corporate commitments (Google carbon-neutral since 2007, Microsoft carbon negative by 2030)

## Sustainability-Performance Tradeoffs

Responsible practice:
1. Profile actual energy cost before starting large training run
2. Use [[Scaling Laws]] to right-size model/data budget (avoid wasting compute on overtrained models)
3. Reuse pretrained models via fine-tuning rather than training from scratch
4. Report carbon alongside accuracy in publications

## Connections

- [[Scaling Laws]] - compute-optimal training reduces wasted energy
- [[Model Optimization]] - efficiency techniques reduce energy per inference
- [[AI Hardware Acceleration]] - hardware efficiency directly impacts sustainability
- [[Responsible AI]] - sustainability is an ethical obligation, not just cost optimization
- [[ML Deployment Spectrum]] - TinyML has low per-inference cost but manufacturing footprint at scale
- [[Distributed Training]] - large-scale training is the highest-energy activity

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 18

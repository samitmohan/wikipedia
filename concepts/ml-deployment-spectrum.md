---
title: ML Deployment Spectrum
tags: [concept, cs, ml-systems, infrastructure]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# ML Deployment Spectrum

The four paradigms for deploying ML systems, ordered by resource availability and latency requirements. Each paradigm makes fundamentally different engineering tradeoffs.

## The Four Paradigms

| Paradigm | Compute | Memory | Power | Connectivity | Latency |
|----------|---------|--------|-------|-------------|---------|
| Cloud ML | Thousands of GPUs/TPUs | Terabytes | Megawatts | Always-on | 10ms-seconds |
| Edge ML | Custom ASICs, GPUs | Gigabytes | Watts | Intermittent | <10ms |
| Mobile ML | Smartphone SoC (NPU) | 4-12GB RAM | ~3W active | Variable | 1-5ms |
| TinyML | Microcontroller (MCU) | KB-scale RAM | <1mW | Rare/none | <1ms |

## Cloud ML

Maximize computational power and model quality. Suitable when privacy constraints allow sending data to the cloud, latency tolerance is high, and workloads are bursty.

**Infrastructure**: Datacenter-scale GPU/TPU clusters. Training runs coordinating thousands of accelerators. Serving via horizontally scaled inference clusters with load balancers.

**Trade-offs**: High cost, privacy risk (data leaves device), latency from network round-trip, bandwidth-dependent.

**Examples**: GPT-4 inference, Waymo perception models (streamed telemetry), recommendation systems.

## Edge ML

Push inference to the network edge (nearby servers, industrial gateways). Reduces latency and limits data exposure.

**Infrastructure**: Dedicated hardware at or near point of data collection. Retail stores, factory floors, hospital equipment.

**Trade-offs**: Limited compute relative to cloud, higher cost than mobile, but enables real-time industrial use cases.

**Examples**: Smart retail analytics, industrial quality inspection, medical imaging in resource-limited hospitals.

## Mobile ML

On-device inference on smartphones and tablets. Privacy-preserving (data stays on device), offline capable.

**Infrastructure**: Modern SoCs include dedicated NPUs (Neural Processing Units). Apple A-series Neural Engine, Qualcomm Hexagon DSP.

**Constraints**: Battery life (thermal throttling limits sustained inference), 4-12GB RAM, thermal envelope.

**Examples**: Face ID, voice assistants, real-time translation, camera computational photography.

## TinyML

ML on microcontrollers and embedded sensors. The most constrained environment - enables ubiquitous sensing at scale.

**Definition**: Deployment of ML models on microcontrollers and ultra-constrained devices, enabling autonomous decision-making with milliwatt-scale power consumption for applications requiring years of battery life.

**Hardware examples**:
- Arduino Nano 33 BLE Sense: 256KB RAM, 1MB Flash, 0.02-0.04W, ~$35
- ESP32-CAM: 520KB RAM, 4MB Flash, WiFi-capable
- ARM Cortex-M0+: <1µW sleep, 100-300µW/MHz active

**Key capability**: Coin-cell batteries (CR2032, 200-250mAh at 3V) can power TinyML devices for 1-5 years at 10-50µW average consumption.

**Applications**: Predictive maintenance, environmental monitoring, gesture recognition, keyword spotting ("Hey Siri" wake-word detection before waking the main CPU).

**Model requirements**: Must fit in KB-scale RAM. Techniques: extreme quantization (INT8/INT4), structural pruning, specialized TinyML model families (MCUNet, MobileNetV3-tiny).

## Hybrid Architectures

Real-world systems often combine paradigms:
- **Hierarchical**: TinyML sensor → Edge aggregator → Cloud analysis (each layer handles what it can)
- **Opportunistic**: Mobile model runs locally, offloads to cloud when on WiFi and plugged in
- **Progressive enhancement**: Basic inference always on-device, enhanced features when cloud is available

## Deployment Selection Framework

1. **Latency requirement**: <1ms → TinyML/Mobile; 1-10ms → Edge; >10ms → Cloud
2. **Privacy constraint**: User data cannot leave device → Mobile/TinyML
3. **Connectivity**: Unreliable or no internet → Mobile/TinyML
4. **Power budget**: Battery-constrained → Mobile (<3W) or TinyML (<1mW)
5. **Model complexity**: >1B params → Cloud; 1M-1B → Edge/Mobile; <1M → TinyML

## Connections

- [[ML Lifecycle and AI Workflow]] - deployment paradigm shapes the entire lifecycle
- [[Model Optimization]] - compression required to move down the spectrum
- [[AI Hardware Acceleration]] - specialized hardware at each tier
- [[TinyML]] - full treatment of the most constrained tier
- [[On-Device Learning and Federated Learning]] - learning at the edge/mobile tier
- [[Inference Optimization]] - techniques applicable across tiers
- [[Inference Serving Infrastructure]] - cloud serving infrastructure
- [[Small Language Models]] - LLMs adapted for edge/mobile

## Sources

- [[Source: Machine Learning Systems - Principles and Practices of Engineering Artificially Intelligent Systems]] - Chapter 2

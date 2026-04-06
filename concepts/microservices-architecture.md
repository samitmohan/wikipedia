---
title: Microservices Architecture
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Microservices Architecture

Microservices is an architectural pattern that decomposes a large application into a collection of small, independently deployable services, each owning a well-defined business domain.

## Monolith vs. Microservices

### The Monolith
A single deployable unit containing all application code. All teams share the same codebase.

**Advantages** (the right default for early-stage products):
- Simple to develop: one codebase, one deployment, no network overhead between components.
- Fast to iterate: function calls instead of HTTP/gRPC calls.
- Easy to test end-to-end locally.
- Zero service discovery or distributed transaction complexity.

**Disadvantages at scale**:
- **Tight coupling**: a change in one domain can unexpectedly break another. Two teams modifying the same model concurrently will collide.
- **Deployment coupling**: a bug in any feature requires rolling back the entire application.
- **Scaling coupling**: you can't scale the high-traffic storefront independently from the low-traffic admin dashboard - the whole monolith must scale together, wasting resources.
- **Team bottleneck**: developer velocity falls as more engineers work in the same codebase; more coordination overhead, more merge conflicts.

### Microservices
Each service owns its domain, its database, and its deployment pipeline. Teams operate autonomously.

**Advantages**:
- Independent scaling: the storefront can run 50 replicas while the admin runs 3.
- Independent deployments: one team can ship 10 times a day without affecting others.
- Fault isolation: a failure in one service does not cascade to others.
- Technology flexibility: each service can use the language, framework, and database best suited to its needs.

**Disadvantages**:
- Distributed systems complexity: network calls instead of function calls; partial failures, timeouts, retries.
- Service discovery: how does Service A find Service B when B's Pods are moving around?
- Distributed transactions: keeping data consistent across services is a hard problem (no ACID across service boundaries).
- Operational overhead: each service needs its own CI/CD, monitoring, alerting.

## When to Break the Monolith

The right time is when the **pain of the monolith exceeds the pain of distributed systems**. Concrete signals:
- Teams are regularly blocking each other's deployments.
- A bug in a minor feature takes down the entire application.
- You need to scale one part dramatically more than others.

Do not start with microservices. The monolith is the correct default until growth demands otherwise.

## How to Choose Your First Microservice

Three criteria for the first extraction candidate:

1. **Low business criticality**: if this service goes down, the company does not lose money immediately. Extract the public storefront before payments.
2. **Few dependencies**: choose a service with minimal connections to the rest of the monolith - a "loose thread" at the edge of the tangled ball. A read-heavy service that consumes data but does not write back is ideal.
3. **Clear bounded context**: the service's purpose can be described in one sentence. "Display a public, read-only catalog of a seller's products" is a bounded context. "Miscellaneous business logic" is not.

## The Strangler Fig Pattern

Never do a "big bang" rewrite of a monolith - the risk is too high and the timeline too long.

Instead, use the **Strangler Fig** approach (named after the vine that gradually envelops and replaces a host tree):

1. Build the new microservice for a specific piece of functionality.
2. Place a **proxy/router** (e.g., Nginx) in front of the monolith.
3. Initially, the proxy forwards all traffic to the monolith.
4. Configure the proxy to route traffic for the extracted feature to the new service - first for internal users (via a cookie), then 1%, then 10%, then 100%.
5. Once 100% of traffic for that feature goes to the new service, delete the dead code from the monolith.
6. Repeat for the next feature.

The host tree (monolith) shrinks over time as the fig vine (microservices) takes over. At each step, the new service handles real traffic, catching issues before full cutover.

## Inter-Service Communication

Within a monolith, components communicate via function calls (in-process, zero latency). Microservices communicate over a network, introducing new failure modes.

**Synchronous (REST/gRPC)**: Service A calls Service B and waits. Simple to implement. Creates temporal coupling: if B is slow or down, A is affected.

**Asynchronous (Kafka, message queues)**: Service A publishes an event; B consumes it later. Decouples services in time. Better fault tolerance. Harder to reason about eventual consistency.

For cache invalidation and search index updates, asynchronous Kafka-based communication is superior. For real-time user-facing requests (e.g., storefront fetching product data), synchronous calls or a shared read replica are simpler.

## Distributed Transactions

When an order involves both a payment service and an order service, keeping data consistent if one fails is a hard problem. Common patterns:
- **Saga pattern**: a sequence of local transactions, each publishing an event to trigger the next step; compensating transactions handle rollback.
- **Two-phase commit (2PC)**: distributed locking protocol; high latency and availability cost, rarely used in microservices.
- **Eventual consistency + idempotent consumers**: design for at-least-once delivery; each consumer is idempotent (processing the same message twice produces the same result).

## Related Concepts

- [[Load Balancing]] - each service gets its own load balancer layer
- [[Message Queues and Kafka]] - event bus for reliable inter-service communication
- [[Docker and Containers]] - containers make services portable and independently deployable
- [[Kubernetes]] - orchestrates the lifecycle of hundreds of service containers
- [[Staging Environments and Deployment Pipelines]] - each service needs its own CI/CD pipeline
- [[Elasticsearch and Search]] - a canonical example of a specialized microservice extracted from a monolith

## Sources

- [[Source: The Accidental CTO]] - Ch. 8: Dukaan's monolith civil war, criteria for first microservice, Strangler Fig Pattern with Nginx routing

---
title: Docker and Containers
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Docker and Containers

Docker is a platform for packaging applications and their dependencies into standardized, portable units called **containers**. The analogy: Docker is the standardized shipping container for software - it doesn't matter what's inside, it can be moved and run anywhere that has a container crane (Docker runtime).

## The Problems Containers Solve

**"It works on my machine"**: environment drift between developer laptops and servers causes bugs that are invisible in development. Different OS versions, system libraries, Python minor versions - any of these can break code that worked locally.

**Underutilized servers**: running one application per VM means paying for a full OS overhead for each app. Servers sit at 20-30% utilization because you can't safely co-locate apps that might conflict.

## Key Concepts

### Dockerfile (The Blueprint)
A plain text file with step-by-step instructions for building a container image. Version-controlled alongside the application code. Makes the environment definition explicit and reproducible.

```dockerfile
FROM python:3.9-slim
ENV PYTHONUNBUFFERED 1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app.wsgi:application"]
```

### Image (The Flat-Packed Box)
Running `docker build` on a Dockerfile produces an **image**: a read-only, layered, immutable snapshot of the application and its entire environment. Images are pushed to a **container registry** (Docker Hub, Amazon ECR, GitHub Container Registry) and pulled from there to any target environment.

The fundamental shift: **ship images, not code**. The image is the artifact. Developers build and test the image locally; the exact same image runs in staging and production.

### Container (The Running Instance)
`docker run <image>` creates a **container**: a live, isolated process running the image. Multiple containers can be created from the same image. Each container has its own isolated filesystem, network, and process space.

## Containers vs. Virtual Machines

| | Virtual Machine | Container |
|---|---|---|
| Isolation unit | Full hardware emulation | OS-level process isolation |
| What's included | Full guest OS + app | App + dependencies (shared host OS kernel) |
| Size | GBs | MBs |
| Startup time | Minutes | Seconds |
| Density on one host | ~10 VMs | 50-100+ containers |
| Overhead | High (each VM runs its own OS) | Low (shared kernel) |

Containers are like apartments in a building (shared foundation, isolated units). VMs are like separate houses (each with its own foundation).

Higher density means a single server can host many more containerized services than VM-based services. This directly reduces infrastructure costs - Dukaan cut their server fleet by over 60% after containerizing.

## Workflow Changes

Old workflow: developers push code to GitHub; servers pull code and run it in their own environment.

New workflow:
1. Developer writes code + Dockerfile.
2. Developer builds and tests image locally: `docker build . && docker run <image>`.
3. CI pipeline builds the official image, runs tests, pushes to registry.
4. Production pulls the tested image from registry and runs it.

The environment is bundled with the code. Staging and production run the exact same image that the developer tested.

## Limitations: The Orchestration Problem

Docker manages individual containers on a single host. At scale (hundreds of containers across dozens of hosts), new problems emerge:
- Who restarts a crashed container automatically?
- How do containers on different hosts find each other?
- How do you update 100 containers to a new version without downtime?
- If a host fails, how do its containers migrate to healthy hosts?

These problems require a **container orchestrator**. See [[Kubernetes]].

## Related Concepts

- [[Kubernetes]] - orchestrates containers at scale; the natural next step after adopting Docker
- [[Microservices Architecture]] - containers make each microservice independently deployable and portable
- [[Staging Environments and Deployment Pipelines]] - containerization ensures staging/prod environment parity
- [[CI/CD and GitOps]] - CI pipeline builds and pushes the Docker image as the deployment artifact

## Sources

- [[Source: The Accidental CTO]] - Ch. 10: Dukaan's Docker adoption, solving "it works on my machine" and underutilized servers; 60% server fleet reduction after containerization

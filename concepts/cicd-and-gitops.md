---
title: CI/CD and GitOps
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# CI/CD and GitOps

## Continuous Integration (CI)

CI is the practice of automatically building and testing code every time a developer pushes to the shared repository. The goal: keep the main branch always in a deployable state and catch regressions immediately.

**CI pipeline steps** (triggered on Pull Request or merge):
1. Checkout code
2. Install dependencies
3. Run linting (style/static analysis)
4. Run unit and integration tests
5. Build Docker image
6. Push image to container registry (tagged with commit SHA or version)

If any step fails, the pipeline fails and the PR is blocked from merging. The output artifact is a single, tested, immutable Docker image.

Tools: GitHub Actions, GitLab CI, CircleCI, Jenkins.

## Continuous Deployment (CD)

CD automatically delivers the CI artifact (the Docker image) to production after all quality gates pass. The goal: make deployments frequent, small, and low-risk. Small changes are easier to debug than large quarterly releases.

**The traditional CD problem at scale**: with nine global Kubernetes clusters, a deployment requires applying the new image tag to each cluster. Manual `kubectl apply` is slow, error-prone, and not auditable.

## GitOps

GitOps is a CD philosophy where **a Git repository is the single source of truth for the desired state of all infrastructure and deployments**. Changes to production are made by making changes to the Git repo (via a PR), not by running commands against servers.

**Core principle**: pull-based, not push-based. Instead of a CI pipeline pushing changes to the cluster, an agent **inside** the cluster watches the Git repo and pulls changes when it detects a difference.

**Benefits**:
- **Auditability**: every change to production is a Git commit with author, timestamp, and diff. The full history of what ran where is in Git.
- **Safety**: to change production, you open a PR. PRs can require reviews and approvals. No one can make an unreviewed change by running ad-hoc `kubectl` commands.
- **Rollback**: rolling back is reverting a Git commit. Git is the rollback mechanism.
- **Disaster recovery**: if the entire cluster is destroyed, re-deploying is applying the Git repo to a new cluster.

## Argo CD

Argo CD is the leading GitOps operator for Kubernetes. It runs inside each cluster as a controller.

**Setup**:
- Create a **config repo** (separate from application code) containing the Kubernetes YAML manifests for all services, organized by region.
- Install Argo CD in each Kubernetes cluster.
- Configure each Argo CD instance to watch its regional folder in the config repo.

**Deployment workflow with GitOps**:
1. Developer finishes feature; CI runs tests, builds image `dukaan/storefront:v2.3.1`.
2. Final CI step: open a PR to the config repo changing `image: dukaan/storefront:v2.3.0` → `image: dukaan/storefront:v2.3.1` in all nine deployment YAMLs.
3. Senior engineer reviews the PR (reviewing a one-line YAML diff, not running commands).
4. PR is merged.
5. Argo CD agents in all nine clusters detect the config repo has changed.
6. Each agent compares desired state (config repo) vs. actual state (cluster). Detects discrepancy.
7. Argo CD automatically applies the change: rolling update to v2.3.1 in all nine clusters, in parallel.

A deployment that previously took an hour of manual work across nine terminals is now a five-second Git merge.

## Imperative vs. Declarative Operations

**Imperative** (old way): "SSH into server A. Run this docker run command. Now do the same on server B..." Prone to human error, not auditable, not reproducible.

**Declarative** (GitOps way): "The desired state of this system is described in this YAML file. Kubernetes, make it so." The system continuously converges toward the declared state. Human specifies what, not how.

The `kubectl apply -f deployment.yaml` command is declarative: you declare the final state; Kubernetes figures out the steps.

## Multi-Region Deployment

For a global fleet of clusters, GitOps is the only sane approach. The config repo acts as the single pane of glass for the global deployment state:

```
dukaan-infra-configs/
  clusters/
    mumbai/
      storefront-deployment.yaml  # image: dukaan/storefront:v2.3.1
    frankfurt/
      storefront-deployment.yaml  # image: dukaan/storefront:v2.3.1
    ohio/
      storefront-deployment.yaml  # image: dukaan/storefront:v2.3.1
    ...
```

A single merged PR updates all nine simultaneously. Argo CD in each cluster handles the rest.

## Related Concepts

- [[Staging Environments and Deployment Pipelines]] - staging environment is the predecessor to this level of automation
- [[Docker and Containers]] - the Docker image is the artifact that CI/CD delivers
- [[Kubernetes]] - GitOps is the declarative model applied to Kubernetes deployments
- [[Edge Computing and Anycast]] - GitOps is how you manage nine independent global clusters without chaos

## Sources

- [[Source: The Accidental CTO]] - Ch. 16 (Autopilot chapter): GitHub Actions for CI, Argo CD for GitOps CD, config repo pattern, multi-cluster deployment workflow

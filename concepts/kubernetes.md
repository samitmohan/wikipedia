---
title: Kubernetes
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Kubernetes

Kubernetes (K8s) is a container orchestration system. It manages the entire lifecycle of containers across a cluster of servers: scheduling, scaling, self-healing, rolling updates, and service discovery. The analogy: Kubernetes is the conductor for an orchestra of containers - it doesn't play an instrument, but it ensures the whole orchestra plays the correct sheet music, automatically replacing any musician whose instrument breaks.

## Core Components

### Nodes
Physical or virtual servers that form the cluster. Each Node runs the Kubernetes agent (kubelet) and is available to host Pods.

### Pods
The smallest deployable unit in Kubernetes. A Pod wraps one or more containers and provides them with shared network and storage. In practice: one Pod = one container. Pods are ephemeral - they can be created, killed, and replaced; each new Pod gets a new internal IP address.

### Deployments
Declare the **desired state**: "I want 50 replicas of this container image running." Kubernetes's control plane continuously reconciles actual state with desired state. If a Pod crashes, the controller creates a replacement automatically. If a Node fails, its Pods are rescheduled onto healthy Nodes.

Deployments also define update strategy. **Rolling update**: replace Pods one by one (or in batches), waiting for each new Pod to become healthy before proceeding. Zero downtime deployments by default.

### Services
Provide a stable network endpoint (DNS name + IP) for a group of Pods. Pods are mortal and their IPs change; Services are stable. A Service acts as an internal load balancer, distributing requests across all healthy Pods that match its selector. Service types:

- **ClusterIP** (default): internal-only. Only reachable from within the cluster. Used for all service-to-service communication.
- **NodePort**: opens a port on every Node. Primarily for development/debugging; not recommended for production.
- **LoadBalancer**: provisions a cloud load balancer with a public IP. One per service - gets expensive for many services.
- **Ingress**: a single entry point for all external traffic. Routes requests to different internal ClusterIP Services based on URL path or hostname (`/api` -> api-service, `/store/*` -> storefront-service). Cost-effective: one cloud load balancer serves all external-facing services.

## Declarative Configuration (YAML)

Kubernetes is configured declaratively: you describe the desired final state, not the steps to achieve it.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: storefront-deployment
spec:
  replicas: 50
  selector:
    matchLabels:
      app: storefront
  template:
    metadata:
      labels:
        app: storefront
    spec:
      containers:
        - name: storefront-container
          image: dukaan/storefront:v2.1
          ports:
            - containerPort: 8000
```

`kubectl apply -f deployment.yaml` submits the desired state. To deploy a new version, change the `image` field and run the same command. Kubernetes figures out the rolling update automatically.

## Self-Healing

Kubernetes's **reconciliation loop** is its killer feature. The control plane continuously compares:
- **Desired state** (declared in YAML / Deployments): "50 storefront Pods running v2.1"
- **Actual state** (observed in the cluster): "49 storefront Pods running; one crashed"

When they differ, Kubernetes acts to converge actual toward desired - creating, restarting, or rescheduling Pods as needed. Human intervention is not required for routine failures.

## Horizontal Pod Autoscaler (HPA)

HPA automatically adjusts the replica count based on observed metrics (CPU, memory, or custom metrics). When CPU exceeds a threshold, HPA increases the replica count. When traffic drops, it scales back down.

**Limitation**: HPA is reactive. The scaling loop takes 2-5 minutes (metric collection -> decision -> Pod spin-up). A sudden traffic spike (e.g., a viral moment) overwhelms the current Pods before new ones are ready. The solution is to pair HPA with a [[Edge Computing and Anycast|distributed edge network]] that absorbs the initial surge while HPA catches up.

## Managing Multiple Clusters

In a multi-region setup (e.g., nine global clusters), each cluster is independent. Changes must be applied to all clusters. Manual `kubectl apply` across nine clusters is error-prone. This problem is solved by [[CI/CD and GitOps|GitOps with Argo CD]]: a centralized Git repo defines the desired state for all clusters; Argo CD agents in each cluster automatically sync.

## Related Concepts

- [[Docker and Containers]] - Docker is the tool that builds and runs containers; Kubernetes orchestrates them
- [[Microservices Architecture]] - Kubernetes is the production runtime for microservices fleets
- [[Load Balancing]] - Kubernetes Services provide built-in internal load balancing
- [[CI/CD and GitOps]] - Argo CD uses Kubernetes's declarative model for automated deployments
- [[Edge Computing and Anycast]] - independent Kubernetes clusters deployed in nine global regions

## Sources

- [[Source: The Accidental CTO]] - Ch. 13: Kubernetes concepts, YAML configuration, self-healing, service types, Ingress; Ch. 15: global multi-cluster deployment for the Dukaan edge network

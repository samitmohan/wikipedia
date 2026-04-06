---
title: Load Balancing
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Load Balancing

A load balancer is a server or service that distributes incoming traffic across a fleet of application servers. It is the prerequisite for horizontal scaling.

## Vertical vs. Horizontal Scaling

**Vertical scaling (scale up)**: replace the server with a bigger one.
- Simple, no code changes required.
- Exponentially expensive as you go up.
- Hard ceiling: there is no larger server to buy.
- Creates a single point of failure.

**Horizontal scaling (scale out)**: add more identical servers.
- Commodity hardware: incremental, predictable cost.
- Virtually unlimited ceiling: add servers as needed.
- Fault-tolerant: losing one server does not take down the fleet.
- Requires a load balancer to coordinate the fleet.

## Load Balancing Algorithms

**Round Robin**: distribute requests in a circular sequence (A, B, C, A, B, C...). Simple but assumes all requests and servers are equivalent - a slow request to one server does not reduce its share.

**Least Connections**: route each new request to the server with the fewest currently open connections. Naturally accounts for slow requests and uneven workloads. Slightly more overhead for the balancer. Preferred default for production.

**Weighted variants**: servers are assigned weights; useful when servers have different hardware specs.

**IP Hash / Sticky Sessions**: the same client always routes to the same server. Useful for stateful applications but undermines fault tolerance and even distribution.

## Implementation: Nginx as Load Balancer

Nginx can act as both a web server and a load balancer. The `upstream` block defines the server pool; `least_conn` selects the algorithm.

```nginx
upstream app_servers {
    least_conn;
    server 10.132.2.31;
    server 10.132.4.55;
}

server {
    listen 80;
    location / {
        proxy_pass http://app_servers;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Adding a new server requires only a new `server` line and a config reload - no application changes.

## Health Checks

Load balancers run periodic health checks against each upstream server. If a server fails to respond, the balancer removes it from the pool and stops sending traffic there. This makes the system self-healing at the routing layer.

## Limitations

A load-balanced application fleet shifts the bottleneck to the database. All app servers share a single database, so as the fleet grows, the database becomes the next bottleneck. This leads to [[Database Replication]].

The load balancer itself is a single point of failure if not configured redundantly (active-passive pairs or cloud-managed LBs solve this).

## Session Affinity Problem

Horizontal scaling assumes stateless application servers. If session state is stored in server memory, subsequent requests from the same user to different servers will fail. Solutions: externalize session state to Redis, use JWTs, or use sticky sessions (with the fault-tolerance tradeoffs above).

## Related Concepts

- [[Database Replication]] - the next bottleneck after scaling app servers
- [[Kubernetes]] - Kubernetes Services provide built-in load balancing across Pods
- [[Microservices Architecture]] - each service gets its own load balancing layer
- [[Edge Computing and Anycast]] - global load distribution via BGP routing

## Sources

- [[Source: The Accidental CTO]] - Ch. 4: building Dukaan's first load-balanced fleet with Nginx

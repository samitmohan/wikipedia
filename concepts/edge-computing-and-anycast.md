---
title: Edge Computing and Anycast
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Edge Computing and Anycast

## The Latency Physics Problem

Loading a webpage requires a sequence of round trips: DNS lookup, TCP handshake, TLS handshake (2 RTTs), HTTP request. At least 5 round trips before the first byte of HTML arrives.

Data in fiber travels at ~200,000 km/s. Mumbai to Virginia (USA): ~13,000 km one-way, ~26,000 km round trip. Minimum theoretical RTT: 130ms. Five sequential round trips = at least 650ms of latency, before any server processing or file download.

A [[Content Delivery Networks|CDN]] serves static files (images, CSS) from nearby edge locations. But the HTML document - assembled by the application and database - must still travel from the origin server. This is why TTFB (Time to First Byte) is the key metric: it measures the round trip for the HTML page itself, which reveals the physical distance between the user and the server.

## Edge Computing

Edge computing moves the entire computation - application servers AND database - geographically close to users. Instead of one central cluster, you operate many smaller regional clusters:

- Frankfurt for Europe
- Singapore for Southeast Asia
- Ohio for North America
- Mumbai for South Asia
- etc.

A user in Germany hits the Frankfurt cluster. Their request never crosses the Atlantic. Database queries hit a local replica in the same data center - sub-millisecond latency instead of 150+ms.

The distinction from CDN: CDN caches files. Edge computing runs code and data. CDN = deliver masala packets locally. Edge computing = build a full Maggi factory in every city.

## Anycast IP

The routing mechanism that makes transparent global distribution possible.

**Unicast** (normal): one IP address → one physical location.

**Anycast**: the **same IP address is announced from multiple locations simultaneously** via BGP (Border Gateway Protocol). When a user's router resolves the IP, BGP automatically routes the connection to the topologically nearest announcing location.

```
User in Germany requests dukaan.app
  -> DNS resolves to Anycast IP (e.g., 1.2.3.4)
  -> BGP: nearest announcement is Frankfurt
  -> Connection goes to Frankfurt cluster

User in India requests dukaan.app
  -> Same Anycast IP (1.2.3.4)
  -> BGP: nearest announcement is Mumbai
  -> Connection goes to Mumbai cluster
```

One domain, one IP, automatic global routing. Sellers only configure DNS once. Users always hit the nearest cluster.

**Owning your IP space**: if you use a cloud provider's Anycast (e.g., AWS Global Accelerator), you are tied to that provider. Dukaan acquired their own IP address block (BGP ASN + IP prefixes). This means the IP belongs to Dukaan, not AWS. If they migrate a region from AWS to Hetzner, they withdraw the BGP announcement from AWS and start announcing from Hetzner. No DNS changes, no user impact.

## Global Data Synchronization

Regional compute is useless without local data. Each edge location needs a read replica of the database.

Keeping nine regional replicas in sync with one central primary uses [[Message Queues and Kafka|Kafka as a global push bus]]:
- Debezium in Mumbai captures every WAL change from the master DB.
- Kafka publishes the change to a central topic.
- Consumer services in all nine regions subscribe to the topic.
- Each consumer updates its local replica within seconds.

If a region's consumer falls behind (network issue), Kafka's durable log holds the missed messages. On reconnect, the consumer catches up without any data loss.

## Multi-Layer Scalability

A global edge network provides three layers of defense against traffic spikes:

1. **Global distribution**: Anycast spreads traffic across regions proportionally to user geography. 80,000 concurrent users become ~9 regional spikes, each manageable.
2. **Intelligent re-routing**: if one region nears capacity, BGP weights can shift overflow traffic to the next-nearest region (e.g., Ohio overflow to Toronto).
3. **Local HPA autoscaling**: within each region, Kubernetes HPA adds Pods reactively. This is slow (2-5 minutes) but the global distribution buys it time.

## Fault Tolerance

Regional independence means failures are localized:
- Mumbai AWS outage: Mumbai users route to Singapore (slightly higher latency, but no outage).
- DDoS attack from Europe: attack traffic hits Frankfurt; other regions are unaffected.
- Helsinki hardware failure: Hetzner cluster unhealthy; BGP withdraws the announcement; European traffic routes to the next nearest location.

The distributed coastline absorbs tsunamis that would overwhelm a centralized system.

## Performance Results (Dukaan vs. Shopify)

Key metric: **TTFB (Time to First Byte)**. Measures the round trip for the HTML document itself - pure latency, no images or JS.

Shopify (centralized in North America):
- boAt (Indian brand): TTFB 7x higher in India vs. Canada
- Bummer (Indian brand): TTFB 3x higher in India vs. Canada
- Root cause: HTML must travel to North America and back; CDN cannot help

Dukaan (edge in 9 regions):
- TTFB consistently under 50ms globally
- Full page load under 100ms
- Achieved by co-locating application + database replica in each region

## Cloud vs. Bare Metal for Edge

Running nine global Kubernetes clusters on managed cloud (AWS EC2 + EKS + RDS) costs exponentially more than bare metal. Dukaan's cloud bill reached $80,000/month before migrating to Hetzner (bare metal). Post-migration cost: ~$5,000-8,000/month.

**Migration strategy**: Strangler Fig on a global scale. Because Dukaan owned their Anycast IP, they could:
1. Build bare-metal clusters in new data centers.
2. Announce the Anycast IP from both old (AWS) and new (Hetzner) locations simultaneously.
3. Gradually shift BGP weights: 1% → 10% → 50% → 100% to new cluster.
4. Verify health at each step; instant rollback by re-weighting.
5. Terminate AWS resources region by region.

Zero downtime migration of a global production system.

## Related Concepts

- [[Content Delivery Networks]] - CDN predecessor to full edge compute; handles static assets only
- [[Kubernetes]] - independent clusters in each edge region
- [[Database Replication]] - regional read replicas at the edge
- [[Message Queues and Kafka]] - Kafka global sync keeps all regional replicas current
- [[Load Balancing]] - Anycast is global-scale load balancing at the network layer

## Sources

- [[Source: The Accidental CTO]] - Ch. 14-15: Shark Tank effect, latency physics, Anycast IP, nine regional clusters, Kafka global sync, three-layer scalability; Ch. 17: bare-metal migration via Strangler Fig on Anycast

---
title: Content Delivery Networks
tags: [concept, cs, systems, engineering]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Content Delivery Networks

A Content Delivery Network (CDN) is a globally distributed network of servers designed to deliver **static content** (images, CSS, JavaScript, video, fonts) to users from the location nearest to them, rather than from the origin server.

## The Problem CDNs Solve

Data travels at roughly two-thirds the speed of light through fiber optic cables. A user in São Paulo requesting an image from a server in Mumbai makes a ~28,000 km round trip. This adds seconds of latency for large files - not from server processing, but from the unavoidable physics of data traveling through cables.

Two problems arise simultaneously:
1. **Slow global load times**: international users experience poor performance for content hosted in a single region.
2. **Expensive origin egress**: cloud providers charge for "data transfer out" - serving large files (images, videos) from origin servers to a global audience is expensive.

## How CDNs Work

A CDN operates a global network of **edge locations** (Points of Presence, PoPs). When a user requests a file:

1. The request is routed to the nearest edge location (via DNS or Anycast).
2. If the edge has a cached copy (**cache hit**): file is served immediately from local storage.
3. If the edge does not have a cached copy (**cache miss**): the edge fetches the file from the **origin server**, caches it, and serves it to the user. Subsequent requests from the same region are served from cache.

The first user in a region triggers the cache miss (slow). Every subsequent user in that region gets the cached file (fast). Edge TTL (e.g., 24 hours) controls how long files are cached before the edge re-validates with the origin.

## Architecture: S3 + CloudFront

The standard pattern for AWS:

1. **S3 as origin**: store all static assets (product images, uploaded files) in an S3 bucket. This offloads storage and initial file serving from application servers.
2. **CloudFront distribution**: create a CDN distribution pointing to the S3 bucket as its origin. CloudFront propagates the configuration to hundreds of edge locations globally.
3. **Update application**: change image URLs from `https://app.example.com/media/image.jpg` to `https://cdn.example.com/image.jpg`.

Benefits at Dukaan: page load time for Brazilian users dropped from 6+ seconds to under 2 seconds; CDN bandwidth cost was ~70% cheaper than EC2 egress for the same data volume.

## CDN vs. Edge Computing

A CDN caches and delivers static files. It cannot execute application logic or query a database.

**Limitation**: the HTML document itself (the dynamic part of a webpage, assembled by your application and database) must still be fetched from the origin server. For a user in São Paulo, the HTML comes from Mumbai, even if the images come from a nearby CDN edge. This is why TTFB (Time to First Byte) remains high with a CDN alone - it measures the round trip for the HTML, not the images.

**Edge computing** moves compute and data to the edge: application servers and database replicas are deployed in each regional location. This eliminates the origin round trip for dynamic content as well. See [[Edge Computing and Anycast]].

The progression:
1. No CDN: everything served from origin (slow globally).
2. CDN for static assets: images/CSS/JS fast globally; HTML still slow.
3. Edge computing: HTML and data also served locally (fast globally for everything).

## Cache Invalidation at the CDN Layer

CDN cache purging: most CDNs provide APIs to invalidate specific files or patterns at all edge locations on demand. This is necessary when an image is updated (product photo replaced) - you must purge the old cached version. CDN invalidation APIs are fast but have rate limits.

TTL selection: set longer TTLs for rarely-changing assets (fonts, static CSS: 1 year); shorter TTLs for frequently updated assets.

## Related Concepts

- [[Edge Computing and Anycast]] - the next evolution beyond CDN: moving dynamic compute to the edge
- [[Caching Strategies]] - CDN caching is the external counterpart to server-side Redis caching
- [[Load Balancing]] - CDNs act as a global distribution layer before traffic reaches the load balancer

## Sources

- [[Source: The Accidental CTO]] - Ch. 12: Dukaan's CDN adoption; S3 as origin; CloudFront; 70% bandwidth cost reduction; distinction between CDN (static) and edge computing (dynamic)

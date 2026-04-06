---
title: "Source: What Every Programmer Should Know About Memory"
tags: [source, cs, systems, memory, hardware]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# What Every Programmer Should Know About Memory

**Type**: technical paper
**Author**: Ulrich Drepper (Red Hat, Inc.)
**Date**: November 21, 2007
**Link**: https://people.redhat.com/drepper/cpumemory.pdf

## Summary

This is the canonical reference on CPU memory subsystems for working programmers. Drepper argues that memory access - not compute - is the limiting factor for most programs, and systematically builds up the hardware model from first principles so programmers can reason about performance. The paper covers DRAM physics, SDRAM access protocols, DDR variants, CPU cache design (associativity, write policies, multi-processor coherency), virtual memory and TLB mechanics, NUMA, hardware and software prefetching, and a long section of concrete optimization techniques.

The central insight is that the memory hierarchy exists because SRAM (used in caches) is fast but expensive, while DRAM (used in main memory) is cheap but slow due to fundamental capacitor physics. The gap between CPU speed and DRAM latency has widened dramatically over decades, making cache-friendly code the single most impactful optimization most programmers can apply.

Section 6 is the payoff: it translates hardware knowledge into actionable rules - arrange data structures to fit cache lines, prefer sequential access, transpose matrices before multiplying, use `__attribute((aligned(64)))` to avoid straddling cache lines, avoid false sharing in multi-threaded code, and use software prefetch (`__builtin_prefetch`) when hardware prefetching cannot predict access patterns.

The paper is Linux-centric (all OS-specific content is Linux) and written for commodity x86/x86-64 hardware of the 2007 era, but the hardware principles remain accurate for modern systems. Numbers and specific timings are illustrative; exact values vary by processor generation.

## Key Points

- DRAM stores bits as charge in a capacitor (1T1C cell). Reading depletes charge, requiring recharge. Cells must refresh every 64ms. These physics create latency floors that no protocol change can eliminate.
- SDRAM access sequence: RAS (row address strobe) -> tRCD delay -> CAS (column address strobe) -> CL (CAS latency) cycles -> data. Burst mode lets the memory controller fill multiple cache lines in one RAS/CAS sequence.
- DDR doubles bandwidth by transferring on both clock edges; DDR2/3 increase bus frequency without changing cell array frequency by using larger I/O buffers.
- CPU caches use SRAM. L1 is per-core, split into L1i (instruction) and L1d (data). L2 is usually per-core. L3 is shared across cores. Each level is larger and slower.
- Cache lines are the unit of transfer (typically 64 bytes). Accessing one byte brings in 64 bytes. This makes spatial locality free and strided/random access expensive.
- Cache associativity: direct-mapped (one slot per set, fast, prone to conflict misses), fully associative (any line anywhere, impractical at scale), set-associative (N-way: N slots per set, balance of both). L1 typically 8-way; L2 up to 24-way.
- Write policies: write-through (write to cache and memory immediately, simple, slow) vs. write-back (mark dirty, write to memory only on eviction, faster but requires coherency).
- MESI protocol maintains cache coherency across cores: Modified, Exclusive, Shared, Invalid. Write to a Shared line requires a Request For Ownership (RFO) broadcast - expensive across sockets.
- False sharing: two threads writing to different variables that reside in the same cache line causes constant RFO traffic. Fix: pad structures to cache line boundaries.
- TLB (Translation Lookaside Buffer) caches virtual-to-physical address translations. TLB miss requires a page table walk (up to 4 memory accesses on x86-64 with 4-level paging). L1 TLB is typically fully associative with ~64-256 entries.
- TLB is flushed on context switch (unless ASID/PCID tagging is used). Large pages (2MB hugepages) reduce TLB pressure by covering more memory per entry.
- NUMA: integrated memory controllers (AMD Opteron, Intel Nehalem+) give each socket local memory. Accessing remote memory crosses an interconnect (QPI/HyperTransport) with higher latency - the NUMA factor. Linux exposes NUMA topology through libnuma; use `mbind`/`set_mempolicy` to bind allocations to local nodes.
- Hardware prefetcher detects sequential and simple stride patterns and issues prefetches automatically. Pointer-chasing (linked lists) defeats it.
- Software prefetch: `__builtin_prefetch(addr, rw, locality)` on GCC/x86. Must be issued far enough ahead to overlap with computation. Too early = pollutes cache; too late = no benefit.
- Matrix multiplication: naive version does O(N^3) non-sequential accesses. Transposing one matrix makes all accesses sequential - measured 76.6% speedup on Intel Core 2. Sub-matrix tiling adds another 6.1%.
- Cache line alignment: misaligned struct members that straddle two cache lines can cause 300% slowdown (sequential) or 20-30% (random). Use `posix_memalign` or `__attribute((aligned(64)))`.

## Connections

- [[CPU Memory Architecture]] - the primary concept page derived from this source
- [[GPU Memory Hierarchy]] - GPU memory hierarchy has structural parallels (registers, shared memory, L1/L2, global memory) but differs in design goals (throughput vs. latency)
- [[CUDA Programming Model]] - CUDA's shared memory is the GPU analog of programmer-managed L1 cache
- [[NUMA and Distributed Memory]] - NUMA in CPU systems; relates to distributed training memory topology
- [[Inference Hardware]] - H100 HBM bandwidth figures connect to the CPU DRAM bandwidth discussion

## Quotes

> "As CPU cores become both faster and more numerous, the limiting factor for most programs is now, and will be for some time, memory access."

> "We are not talking about a difference of a few measly percent here; we are talking about orders-of-magnitude improvements which are sometimes possible."

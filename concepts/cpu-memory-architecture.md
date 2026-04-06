---
title: CPU Memory Architecture
tags: [concept, cs, systems, memory, hardware]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# CPU Memory Architecture

The CPU memory subsystem is a hierarchy of speed vs. capacity tradeoffs, built to bridge the gap between fast compute and slow DRAM. Understanding it is the foundation of all systems-level performance optimization.

Source: [[Source: What Every Programmer Should Know About Memory]] (Drepper, 2007).

---

## Why the Hierarchy Exists

SRAM (static RAM) is fast: a 6-transistor cell (two cross-coupled inverters) holds state indefinitely, has near-instant read access, and can match CPU speeds. It is also expensive and large.

DRAM (dynamic RAM) is cheap: a 1-transistor + 1-capacitor cell is far smaller. But the capacitor physics impose fundamental delays:
- Reading depletes the capacitor; must recharge after every read.
- Charge leaks even without reading - cells must be refreshed every 64ms or data is lost. During refresh, no access is possible.
- Charging/discharging is not instantaneous (governed by RC time constant). The sense amplifier must wait for a stable signal before the value is usable.

These physics cannot be engineered away. DRAM latency is a physical floor, not an implementation detail. This is why caches exist: SRAM sits close to the CPU and absorbs most accesses before they reach slow DRAM.

---

## DRAM Access Protocol (SDRAM/DDR)

Physical DRAM is organized as a 2D array (rows x columns). To read a location:
1. **RAS** (Row Address Strobe): select row, latch entire row into row buffer. Wait `tRCD` (RAS-to-CAS delay) cycles.
2. **CAS** (Column Address Strobe): select column from row buffer. Wait `CL` (CAS latency) cycles.
3. Data arrives. Controller can issue burst to fill multiple cache lines without a new RAS.
4. **Precharge**: deactivate row, wait `tRP` (row precharge time) before a new row can be selected.

DDR (Double Data Rate) timing notation: `CL-tRCD-tRP-tRAS-T` (e.g., 2-3-2-8-T1).

**DDR variants**: DDR1 transfers on both clock edges (2x bandwidth, same latency). DDR2 doubles bus frequency via a larger I/O buffer. DDR3/4/5 continue this pattern.

The key insight: latency is dominated by the RAS+tRCD+CL sequence. Burst/sequential accesses amortize this cost; random accesses pay full latency every time. The bus utilization for random workloads can drop to ~28% of peak theoretical bandwidth.

---

## CPU Cache Hierarchy

Modern CPUs have 2-3 levels of SRAM cache:

| Level | Scope | Typical Size | Typical Latency |
|---|---|---|---|
| L1d (data) | per core | 32-64 KB | 4-5 cycles |
| L1i (instruction) | per core | 32-64 KB | 4-5 cycles |
| L2 | per core (usually) | 256 KB - 4 MB | ~12 cycles |
| L3 | shared across cores | 8-64 MB | ~30-50 cycles |
| Main memory (DRAM) | system-wide | GBs | ~200-400 cycles |

The cache hierarchy is transparent to software - the hardware manages placement automatically. Programmers cannot directly control which data is in which cache level (unlike GPUs, where shared memory is programmer-managed).

### Cache Lines

The unit of transfer between any two levels is a **cache line** (64 bytes on x86). Loading one byte from memory loads 64 bytes into cache. This makes spatial locality free (adjacent bytes are already cached) and makes random access expensive (each miss brings in 64 bytes but uses only a small fraction).

Cache line size is observable from software. Striding access by 64 bytes hits one cache line per element; striding by 1 byte hits the same line 64 times. The former pattern is the bottleneck; the latter has essentially zero marginal cost per element after the first.

### Cache Associativity

A cache with N sets and W ways per set (N-way set-associative) works as follows:
- **Set selection**: bits from the physical address index into a specific set (like a hash).
- **Tag comparison**: all W entries in the set are compared in parallel against the address tag.
- **Hit**: matching entry found; data returned.
- **Miss**: no match; load from next level, evict least-recently-used entry.

Three designs on the spectrum:
- **Direct-mapped** (1-way): one slot per set. Fast, cheap hardware, but two addresses mapping to the same set always evict each other - "thrashing".
- **Fully associative**: any line can go anywhere. Eliminates thrashing but requires comparing all entries simultaneously - only practical for tiny caches (TLB, small L1).
- **Set-associative** (N-way): N-way compromise. L1 is typically 8-way; L2 up to 24-way. Increasing associativity beyond 8 yields diminishing returns on miss reduction.

A concrete example from Drepper: 4MB/64B cache with 8-way associativity gives 8,192 sets with 13-bit set index, leaving a smaller tag field.

### Write Policies

**Write-through**: every write to cache is immediately propagated to the next level. Simple; wastes bandwidth for frequently-updated data (local loop variables, etc.).

**Write-back**: write sets the "dirty" bit; the modified line is only written back to memory when evicted. More efficient. The dominant policy for L1d and L2 on modern CPUs.

**Write-combining**: for memory-mapped I/O regions (e.g., GPU framebuffer). Accumulates multiple writes to the same cache line and flushes as a unit. Critical for PCIe device writes.

**Uncacheable**: memory-mapped device registers. Reads/writes bypass cache entirely; required for memory-mapped I/O where hardware state changes independently.

---

## Multi-Core Cache Coherency: MESI Protocol

When multiple cores each have private L1/L2 caches, they can hold copies of the same cache line. The MESI protocol keeps them coherent:

| State | Meaning |
|---|---|
| **M** (Modified) | Local copy is dirty; only copy in any cache. Memory is stale. |
| **E** (Exclusive) | Clean copy; only copy in any cache. Can write without broadcast. |
| **S** (Shared) | Clean copy; other caches may also hold it. Write requires broadcast. |
| **I** (Invalid) | Not present / stale; must fetch before use. |

Key operations:
- **Read miss (I -> S or E)**: fetch from memory or from a Modified copy in another cache (which then transitions to S).
- **Write to Shared line (S -> M)**: must send **Request For Ownership (RFO)** to all other caches holding the line, forcing them to Invalidate. Expensive: latency proportional to interconnect round-trip time.
- **Write to Exclusive (E -> M)**: silent local transition, no bus traffic. Hardware tries to keep lines in E state to avoid RFO costs.

**False sharing**: two threads writing to different variables that happen to share a cache line. Triggers constant RFO traffic even though no data is actually shared. Fix: pad struct members to 64-byte alignment using `__attribute((aligned(64)))` or `alignas(64)`.

---

## Virtual Memory and the TLB

Programs use virtual addresses. The MMU translates them to physical addresses via a multi-level page table (4 levels on x86-64, each level consuming 9 bits of the 48-bit virtual address, leaving 12 bits for the page offset with 4KB pages).

A full page table walk requires up to 4 sequential memory accesses, which is untenable for every instruction. The **Translation Lookaside Buffer (TLB)** caches completed virtual-to-physical translations:

- L1 TLB: separate ITLB (instruction) and DTLB (data), typically 64-256 entries, fully associative (small enough), ~1 cycle.
- L2 TLB: unified, larger, set-associative, ~several cycles.
- **TLB miss**: triggers a hardware page table walk (on x86). Can cost 10s of cycles for L1d hits up to 100+ cycles if the page table entries are not cached.

### TLB Coherency Cost

The TLB is flushed on every context switch (when the page table changes). On a system call round-trip: enter kernel (flush some TLB entries) -> do work -> return to user (TLB cold again). Intel PCID / AMD ASID tags extend TLB entries with address-space identifiers, allowing multiple address spaces to coexist in the TLB without full flushes.

### Improving TLB Coverage

- **Huge pages** (2MB on x86-64): each entry covers 512x more address space. Essential for large working sets (databases, JVM heaps). Linux: `hugetlbfs`, transparent huge pages (THP), or `mmap(MAP_HUGETLB)`.
- **Compact address space**: keep frequently-accessed data in as few pages as possible to minimize TLB entry consumption.

---

## NUMA (Non-Uniform Memory Access)

When memory controllers are integrated into CPUs (AMD Opteron, Intel Nehalem+), each socket has local memory attached directly. Accessing memory on a remote socket requires crossing an interconnect (AMD HyperTransport, Intel QPI/UPI):

```
Socket 0          Socket 1
CPU0 -- MC0 -- RAM0    CPU1 -- MC1 -- RAM1
       \___QPI/HT____/
```

**NUMA factor**: the ratio of remote-to-local memory latency. Typically 1.2x-2x for direct socket-to-socket, more for multi-hop NUMA (machines with 4+ sockets).

### Linux NUMA APIs

- `numactl --hardware`: inspect NUMA topology and distance matrix.
- `set_mempolicy()` / `mbind()`: bind allocations to a specific NUMA node.
- `libnuma`: higher-level C API. `numa_alloc_onnode()` allocates on a specific node. `numa_run_on_node()` pins a thread.
- `/sys/devices/system/node/`: topology exposed by kernel.

### Key Rule: First-Touch Policy

Linux default: the physical page is allocated on the NUMA node of the first CPU to write to it ("first-touch" policy). If the main thread initializes all memory before spawning worker threads on other sockets, all memory is local to the initializing socket - causing remote accesses for all workers. Fix: initialize data on the thread/core that will use it.

---

## Prefetching

### Hardware Prefetcher

The CPU's hardware prefetcher monitors access patterns and issues early loads:
- Detects sequential strides reliably.
- Detects simple fixed strides (e.g., every 128 bytes).
- Cannot follow pointer chains (linked lists, trees) - each pointer dereference depends on the previous load.
- Does not issue prefetches across page boundaries (would require TLB speculation, which is unsafe).

### Software Prefetching

For pointer-chasing or irregular patterns, issue explicit prefetches far enough ahead to overlap with computation:

```c
// Prefetch for read, high temporal locality (keep in cache)
__builtin_prefetch(addr, 0, 3);

// Prefetch for write, low temporal locality (stream through)
__builtin_prefetch(addr, 1, 0);
```

Prefetch distance must be tuned: too close = data not ready; too far = data evicted before use. A common pattern: in a loop, prefetch element `i+N` while processing element `i`, where `N` is chosen so that the prefetch latency is hidden.

### Prefetch Helper Threads

For deeply irregular access patterns (random linked-list traversal), a dedicated hyper-thread can act as a prefetch slave: it runs N elements ahead and reads (or prefetches) each node while the main thread does computation. Drepper measured ~25% improvement for large working sets using this technique on an Intel P4 with hyper-threading.

### When Prefetching Hurts

Prefetching data that is already in L1/L2 wastes resources and can pollute the cache, increasing misses for other working data. Profile before adding software prefetches.

---

## Practical Optimization Rules (from Drepper)

### Data Layout
1. Keep hot data together in the same cache line. Use `pahole` to inspect struct layout and identify holes.
2. Place the most-accessed struct member first (critical-word-first principle).
3. Align frequently-allocated objects to 64 bytes: `__attribute((aligned(64)))` or `posix_memalign(ptr, 64, size)`.
4. Separate hot data (frequently written) from cold data (rarely written) to prevent false sharing.

### Access Patterns
5. Sequential > stride > random. Row-major traversal of C arrays is sequential; column-major is strided.
6. Matrix multiply: transpose one matrix before multiplying to convert column-major access to row-major. Drepper measured 4.3x speedup. Add sub-matrix tiling for further gains (5.8x total, plus vectorization for 10.6x).

### Multi-Threading
7. Pad per-thread data to 64 bytes to avoid false sharing. Overhead without padding: 390% (2 threads) to 1,147% (4 threads) in Drepper's benchmark.
8. Use NUMA-aware allocation; initialize data on the core that uses it.
9. Pin threads to cores with `pthread_setaffinity_np` / `sched_setaffinity` to maintain cache warmth across reschedulings.

### TLB
10. Use huge pages for large, long-lived allocations (database buffers, neural network weight tensors).
11. Keep per-thread working sets compact enough that their TLB footprint fits within TLB capacity.

---

## CPU vs. GPU Memory Hierarchy

The CPU and GPU memory hierarchies solve different problems. See [[GPU Memory Hierarchy]] for GPU-specific details.

| Aspect | CPU | GPU |
|---|---|---|
| Cache management | Hardware-managed (transparent) | L1/L2 hardware; shared memory programmer-managed |
| Cache line size | 64 bytes | 128 bytes (L1 sector) |
| L1 size | 32-64 KB per core | 32-256 KB per SM (shared with smem) |
| Cache hierarchy depth | L1 -> L2 -> L3 -> DRAM | Registers -> SMEM -> L1 -> L2 -> HBM |
| DRAM type | DDR4/5 (25-50 GB/s per channel) | HBM2e/3 (~3 TB/s total on H100) |
| Memory bandwidth design goal | Latency for sequential tasks | Throughput for massively parallel workloads |
| Coherency | MESI protocol (hardware) | No cross-SM coherency in L1; L2 is coherent |
| NUMA | Socket-level (multi-socket) | Multi-GPU (NVLink or PCIe between GPUs) |
| Prefetching | Hardware (stride detection) + software | Hardware (limited) + async memcpy / TMA (Hopper) |

The CPU is optimized for latency: the entire memory hierarchy exists to make a single thread's next memory access happen as fast as possible. The GPU is optimized for throughput: it tolerates high latency per access by having thousands of hardware threads ready to execute while others wait.

---

## Connections

- [[GPU Memory Hierarchy]] - GPU analog; compare programmer-managed shared memory to CPU hardware-managed L1
- [[CUDA Programming Model]] - CUDA shared memory is the GPU's explicit cache; same principles of tiling apply
- [[CUDA Kernels for Deep Learning]] - GEMM tiling directly applies CPU cache tiling insight to GPU SMEM
- [[Distributed Training]] - NUMA topology and memory bandwidth are important for multi-node training efficiency
- [[Inference Hardware]] - H100 HBM bandwidth; PCIe vs NVLink host-device transfer
- [[Source: What Every Programmer Should Know About Memory]] - primary source

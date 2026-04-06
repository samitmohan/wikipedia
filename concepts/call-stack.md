---
title: Call Stack
tags: [concept, cs, systems]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Call Stack

The call stack is the region of memory where a program tracks active function calls. Every function invocation claims a contiguous slice of the stack called a **stack frame** (or activation record), which holds that function's local variables, its arguments, and the bookkeeping needed to return control to the caller.

The stack is a LIFO structure that grows toward lower memory addresses on x86. Allocation is just subtraction from the stack pointer.

## Key Registers (x86)

| Register | Name | Role |
|----------|------|------|
| ESP | Stack Pointer | Points to the current top of stack; updated on every push/pop/call/ret |
| EBP | Base/Frame Pointer | Anchored at a fixed point within the current frame; stable reference for locals and args |
| EAX | Accumulator | Holds the return value of a function by calling convention |

EBP is the key to stack frame stability: while ESP fluctuates during a function's execution, EBP stays fixed, so the compiler emits addresses like `[EBP-4]` for locals and `[EBP+8]` for the first argument.

## Stack Frame Layout

A typical x86 frame (low to high address):

```
[local variables]    <- ESP points here after prologue
[saved EBP]          <- EBP points here (links to caller's frame)
[return address]     <- where to resume after ret
[arguments]          <- pushed by the caller before call
```

## Function Prologue and Epilogue

Every function entry executes a **prologue** to establish its frame:

1. `PUSH EBP` - save the caller's base pointer onto the stack
2. `MOV EBP, ESP` - anchor EBP at the current top of stack
3. `SUB ESP, N` - carve out N bytes for local variables

On return, the **epilogue** reverses this:

1. `MOV ESP, EBP` - collapse the local variable space
2. `POP EBP` - restore the caller's base pointer
3. `RET` - pop the return address and jump to it

## Linked List of Frames

Each frame stores the caller's EBP value. This creates an implicit singly-linked list threading all active frames together. Debuggers and exception handlers walk this chain to produce stack traces - follow saved EBP values from the current frame back to `main`.

## Stack Growth and Memory

The stack "grows down": pushing data decrements ESP, not increments it. High-address stack frames belong to callers; the lowest-address frame belongs to the currently executing function.

x86 uses **little-endian** byte ordering: the least significant byte of a multi-byte value occupies the lowest memory address.

## The Bigger Picture

Despite the surface complexity of high-level languages, most program execution reduces to: push arguments, call a function, execute its prologue, do some work (possibly calling further functions), execute the epilogue, return. The heap handles data that must outlive a single call frame; everything else lives and dies on the stack.

This mechanism is architecturally identical in C, JavaScript runtimes, and CLR-based languages like C#. GPU threads (see [[CUDA Programming Model]]) maintain per-thread stacks using the same frame concept.

Buffer overflows exploit the fact that local variables and the saved return address share the same stack frame - overwriting a local array can corrupt the return address. (See [[Source: Journey to the Stack]] Part II for canaries and overflow mitigations.)

## Sources

- [[Source: Journey to the Stack]] - Gustavo Duarte's x86 walkthrough, the primary source for this page

## Related Concepts

- [[CUDA Programming Model]] - GPU kernel execution; each thread has its own stack
- [[Inference Optimization]] - stack depth and call overhead matter in tight inference loops

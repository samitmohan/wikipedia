---
title: "Source: Journey to the Stack"
tags: [source, cs, systems]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Journey to the Stack

**Type**: article
**Author**: Gustavo Duarte
**Date**: March 2014
**Link**: https://manybutfinite.com/post/journey-to-the-stack/

## Summary

This article provides a ground-up explanation of how the call stack works in running programs, using Intel x86 as the reference architecture and C-style function calls as the running example. Duarte traces what happens at the machine level when one function calls another: registers are saved, a new stack frame is built, and a linked chain of frames accumulates as the call depth grows.

The central insight is that most of what a program does is just pushing and popping data on the stack. Despite the complexity of high-level languages, the underlying mechanism is uniform and simple: each function call follows a prologue that saves context and establishes a new frame, and each return follows an epilogue that restores it. This applies equally to C, JavaScript, and C#.

The article is Part I of a series. Part II covers the epilogue, stack canaries, and buffer overflows - the security implications of the same mechanism.

## Key Points

- The stack grows toward lower memory addresses; allocation subtracts from ESP
- ESP (stack pointer) tracks the top of the stack and moves constantly; EBP (base/frame pointer) is fixed within a frame and used for stable variable access
- The function prologue: push current EBP, copy ESP to EBP, then subtract from ESP to allocate local variable space
- Stack frames form a linked list via saved EBP values - this is how debuggers and exception handlers walk the call stack
- EAX holds the return value by convention on x86
- Memory is little-endian: the least significant byte of a multi-byte value sits at the lowest address

## Connections

- [[Call Stack]] - the core mechanism this article explains in full
- [[CUDA Programming Model]] - GPU kernels have their own stack per thread; same frame concept applies

## Quotes

> "The internal operation of programs is normally very simple. It consists mostly of functions pushing data onto and popping data off the stack."

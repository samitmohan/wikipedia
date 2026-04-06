---
title: Turing Machines
tags: [concept, cs, theory]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Turing Machines

A Turing Machine is a mathematical model of computation invented by [[Alan Turing]] in his 1936 paper "On Computable Numbers, with an Application to the Entscheidungsproblem." It is not a physical device but a formal abstraction for precisely defining what "computation" means. The model is remarkably simple - deliberately so. Turing stripped away everything non-essential until only the irreducible operations remained, then showed that this minimal system can perform any computation a human can perform by following a fixed algorithm.

## Formal Definition

A Turing Machine consists of:

- **Tape**: an infinite sequence of cells extending to the right, each containing a symbol from a finite alphabet (at minimum: blank, 0, 1)
- **Head**: positioned over exactly one cell at a time; can read the symbol, write a new symbol or erase it, and move one cell left or right
- **States** (m-configurations): a finite set of internal states; the machine is always in exactly one state
- **Transition table**: maps (current state, scanned symbol) -> (symbol to write, direction to move, next state)

A **configuration** is the pair (current state, scanned symbol) - this fully determines what the machine does next. A **complete configuration** is a snapshot of the entire tape plus the head position and current state.

A machine is **automatic** (a-machine) if each step is fully determined by the configuration. Turing also defined **choice machines** (c-machines) where an external operator can intervene, but his main results concern automatic machines.

## Computing a Number

Turing restricted his computing machines to print binary digits (0 and 1) on alternating squares, using intermediate squares as scratchpad. The output sequence, prefaced with a binary point, is the **number computed by the machine**.

A machine is **circle-free** if it prints infinitely many digits (it never gets stuck). A machine is **circular** if it eventually stops printing. Circle-free machines are the "good" machines - they compute a complete infinite binary expansion.

A sequence is **computable** if a circle-free machine can print it. A number is **computable** if it differs by an integer from a number computed by a circle-free machine.

Key result: computable numbers are **countably infinite** (enumerable), while real numbers are uncountably infinite. Therefore most real numbers are not computable. Pi, e, and sqrt(2) are computable; they have Turing Machines that calculate their digits. But by a cardinality argument, the vast majority of real numbers have no such machine.

## Encoding Machines as Integers (Description Numbers)

Turing showed every machine can be reduced to a **Standard Description (S.D.)**: a string over {A, C, D, L, R, N, ;} where each quintuple (state, symbol, printed symbol, direction, next state) is encoded uniformly. Replacing A→1, C→2, D→3, L→4, R→5, N→6, ;→7 yields an integer called the **Description Number (D.N.)** of the machine.

This encoding is crucial for two results:
1. Computable sequences are enumerable (there are only countably many machines, hence only countably many computable numbers)
2. The Universal Machine can be built (it reads a Description Number from its tape and simulates the encoded machine)

## The Universal Machine

The most consequential construction in Turing's paper: a single machine U that can simulate any other machine M when given M's Standard Description on tape. U reads the S.D., interprets each instruction, and prints the same sequence that M would print.

The Universal Machine is the theoretical basis for the stored-program computer. Where earlier computers were built for specific tasks (like solving differential equations), the Universal Machine shows a single machine, suitably programmed, can carry out any computation. Von Neumann explicitly credited Turing as the origin of this concept when designing the EDVAC in 1945.

The key insight: the "complexity" of a computation is not in the machine hardware but in the tape - i.e., in software. This is why all digital computers are, in a sense, equivalent in what they can compute (differing only in speed and storage).

## The Halting Problem

No Turing Machine can determine, for an arbitrary input machine, whether that machine is circle-free (will print infinitely many digits). This is the **Halting Problem** - named by Martin Davis in 1958, though the concept originates here.

Turing's proof is by contradiction. Assume machine D exists that marks any machine's S.D. with "s" (satisfactory/circle-free) or "u" (unsatisfactory/circular). Then build machine H that:
1. Enumerates all positive integers
2. Uses D to test each as a potential Description Number
3. For each circle-free machine found, uses the Universal Machine to compute one more digit of a diagonal sequence beta-prime

H is itself a Turing Machine with some Description Number K. When H reaches K, it must determine whether H is circle-free - but doing so requires H to simulate itself, leading to an infinite recursion. H cannot consistently return either verdict. Contradiction: D cannot exist.

The diagonal argument also resolves an apparent paradox: if computable sequences are enumerable, why can't you diagonalize them to produce a new computable sequence? Because the diagonal sequence cannot be computed by any finite machine.

## Connection to Godel's Incompleteness Theorems

Godel's 1931 incompleteness theorems showed that any sufficiently expressive formal system is either inconsistent or incomplete - there exist true statements that cannot be proved within the system. Turing's result is analogous but about computation: there exist well-defined mathematical questions (is this machine circle-free?) that no algorithm can answer in general.

Both results use diagonalization. Godel encoded proofs as numbers (Godel numbering); Turing encoded machines as numbers (Description Numbers). Both then constructed self-referential objects that lead to contradiction. The connection is made explicit in Part III of [[Source: The Annotated Turing]].

## Church-Turing Thesis

Independently, Alonzo Church proved the unsolvability of the Entscheidungsproblem via lambda calculus (published slightly earlier in 1936). Church also first used the term "Turing Machine" in his 1937 review of Turing's paper.

The **Church-Turing thesis** (not a theorem - it cannot be formally proved) states that any function computable by an effective procedure can be computed by a Turing Machine. "Effective procedure" is an informal notion; the thesis is the claim that Turing's formal model captures it completely. All known models of computation (lambda calculus, recursive functions, register machines, modern programming languages) are equivalent in power to Turing Machines.

## Significance for Computer Science

- **Theoretical foundation**: defines precisely what "computation" and "algorithm" mean
- **Computability limits**: proves certain problems have no algorithmic solution, independent of hardware or software improvements
- **Universal computation**: the basis for understanding why general-purpose computers are possible
- **Complexity theory**: modern computational complexity (P vs NP, etc.) is built on top of the Turing Machine model
- **Programming languages**: all Turing-complete languages are equivalent in expressive power

## Related Concepts

- [[Computability Theory]] - the broader field, including decidability, reductions, complexity
- [[Alan Turing]] - inventor
- [[Source: The Annotated Turing]] - primary source with full annotation of Turing's original paper

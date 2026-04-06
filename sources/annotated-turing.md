---
title: "Source: The Annotated Turing"
tags: [source, cs, theory, reading]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# The Annotated Turing: A Guided Tour through Alan Turing's Historic Paper on Computability and the Turing Machine

**Type**: book
**Author**: Charles Petzold
**Date**: 2008
**Publisher**: Wiley Publishing
**ISBN**: 978-0-470-22905-7

## Summary

Petzold embeds Turing's complete 1936 paper "On Computable Numbers, with an Application to the Entscheidungsproblem" (and its 1937 correction) inside an annotated commentary that rebuilds all the background knowledge a modern reader needs. The book is structured in four parts: mathematical foundations (number theory from Diophantus through transcendentals), the Turing Machine itself and computable numbers, the Entscheidungsproblem, and a final "and beyond" section on the machine's legacy for computers, mind, and the universe.

Part I establishes why number classification matters - the distinction between rational, irrational, algebraic, and transcendental numbers is the conceptual ground on which Turing's result rests. Real numbers are uncountably infinite; computable numbers are only countably infinite; therefore most real numbers cannot be computed. Part II is the heart of the book: Turing's formal definition of computing machines (tape, head, states, transitions), examples of machines computing specific sequences, the encoding of machines as integers (Description Numbers), and the Universal Machine that can simulate any other machine given its Standard Description on tape.

Part III attacks the Entscheidungsproblem - Hilbert's demand for a general decision procedure for mathematical provability. Turing shows this is equivalent to the problem of determining whether a Turing Machine is circle-free (prints infinitely many digits). By a diagonal argument, no such machine can exist, so the Entscheidungsproblem has no solution. Part IV traces the legacy: the influence on von Neumann and modern stored-program computers, the Church-Turing thesis, questions about mind and consciousness, and Godel's prior incompleteness results as a related limitation on formal systems.

Petzold's annotation is meticulous - he catches and explains every bug in Turing's original paper, introduces modern terminology for Turing's archaic notation, and connects each step to modern programming concepts (states as instructions, the Universal Machine as the stored-program computer, Description Numbers as executable files). The book is both a guide to Turing's paper and a standalone introduction to computability theory.

## Key Points

- **The Turing Machine**: an infinite tape divided into squares, a read/write head, a finite set of states (m-configurations), and a transition table. At each step: read symbol, optionally write/erase, move left or right, switch state.
- **Computable numbers**: those whose binary decimal expansion can be printed by a circle-free (non-halting) Turing Machine. These are countably infinite; real numbers are not - so most reals are non-computable.
- **Description Numbers**: every Turing Machine can be encoded as a finite integer. This makes machines enumerable and enables the Universal Machine construction.
- **Universal Machine**: a single Turing Machine that, given the Standard Description of any other machine M on its tape, simulates M. This is the theoretical basis of the stored-program computer.
- **Halting/circle-free problem**: no Turing Machine can determine, for an arbitrary input machine, whether that machine will ever halt (print infinitely many digits). Proved by a diagonal argument: assuming such a machine D exists leads to a contradiction when D analyzes itself.
- **Entscheidungsproblem**: Turing reduces it to the circle-free problem and proves both have no algorithmic solution.
- **Church-Turing thesis** (implicit in the paper, made explicit later): Turing Machines capture exactly the class of functions a human can compute by following a fixed algorithm. Any effective procedure can be implemented as a Turing Machine.
- **Historical context**: the paper was motivated by Hilbert's 1928 formalization of the decision problem; Godel's 1931 incompleteness theorems had already shown formal arithmetic could not be both consistent and complete; Turing's paper showed no algorithm could even test provability in general.
- **Turing and von Neumann**: Von Neumann was deeply influenced by Turing's paper and acknowledged Turing as the fundamental conception behind the stored-program computer.
- **Lambda calculus equivalence**: Alonzo Church independently arrived at an equivalent result via lambda calculus at roughly the same time; Church coined the term "Turing Machine" in 1937.

## Connections

- [[Turing Machines]] - formal model defined in the paper
- [[Computability Theory]] - broader field the paper founded
- [[Alan Turing]] - author of the original paper
- [[Charles Petzold]] - annotator and guide
- [[Neural Networks]] - McCulloch-Pitts neuron model was inspired by Turing Machine concepts
- [[Reasoning Models]] - Church-Turing thesis frames what "computation" means

## Quotes

> "The Turing Machine is really an attempt to describe in a very mechanistic way what a human being does in carrying out a mathematical algorithm; the Turing Test is a human evaluation of the functioning of a computer."

> "Turing's theorem on the existence of a universal Turing machine [is] one of the intellectual landmarks of the last century." - John P. Burgess

> Von Neumann: "the great positive contribution of Turing ... one, definite mechanism can be 'universal.'"

> "By imagining a computing machine that does almost nothing, Turing was actually conceiving a very versatile 'general purpose' computer."

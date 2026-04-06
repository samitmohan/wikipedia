---
title: Computability Theory
tags: [concept, cs, theory]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Computability Theory

Computability theory (also called recursion theory) is the branch of theoretical computer science that studies which mathematical problems can be solved by algorithms and which cannot. It was founded by [[Alan Turing]]'s 1936 paper and Alonzo Church's contemporaneous work on lambda calculus. The field provides rigorous definitions for "computation" and "algorithm" and identifies the fundamental limits of what any computer - past, present, or future - can do.

## The Core Question

Given a mathematical problem, does there exist a procedure that:
- always terminates (halts in finite steps)
- always produces the correct answer

If such a procedure exists, the problem is **decidable**. If no such procedure exists, it is **undecidable**. Undecidability is not a statement about current technology - it means no algorithm can ever solve the problem, regardless of hardware speed, memory, or cleverness of implementation.

## The Entscheidungsproblem

The driving historical question was **Hilbert's Entscheidungsproblem** (decision problem), posed formally around 1928: is there a general algorithm that, given any statement in first-order logic, determines whether the statement is provable?

Hilbert wanted mathematics to be **complete** (every true statement provable), **consistent** (no contradictions), and **decidable** (a mechanical test for provability). His program was undermined in sequence:
- 1931: Godel's incompleteness theorems destroyed completeness and consistency for sufficiently expressive systems
- 1936: Turing and Church independently proved the Entscheidungsproblem has no solution

Turing's approach was to define computation precisely via [[Turing Machines]] and then show that the Entscheidungsproblem reduces to the Halting Problem - which he proved has no algorithmic solution.

## Hilbert's Four Properties of Formal Systems

Hilbert wanted axiomatic mathematical systems to exhibit:
1. **Independence**: no axiom is derivable from the others (no redundancy)
2. **Consistency**: no contradiction can be derived (if P and not-P are both provable, everything collapses via ex falso quodlibet)
3. **Completeness**: every true statement is provable from the axioms
4. **Decidability**: a general mechanical test exists for provability

Godel destroyed completeness and (via the second incompleteness theorem) showed that consistency cannot be proved from within the system. Turing destroyed decidability.

## Godel's Incompleteness Theorems

Kurt Godel's 1931 results (proved for Peano arithmetic, but extending to any sufficiently expressive system):

**First incompleteness theorem**: Any consistent formal system strong enough to express arithmetic contains true statements that cannot be proved within the system.

**Second incompleteness theorem**: No consistent formal system can prove its own consistency.

The proof technique - **Godel numbering** - encodes every formula and proof as an integer, allowing arithmetic to make statements about its own provability. Godel constructed a sentence G that says "G is not provable." If G is provable, the system is inconsistent. If G is not provable, G is true but unprovable, so the system is incomplete.

This is directly analogous to Turing's diagonal argument for the Halting Problem. Both exploit self-reference; both produce undecidable/unprovable statements by construction.

## Decidable vs. Undecidable Problems

**Decidable** (computable): a Turing Machine exists that always halts and correctly answers yes/no.
- Is N prime?
- Does this context-free grammar generate the empty language?
- Is this propositional formula satisfiable? (NP-complete but decidable)

**Semidecidable** (recognizable but not decidable): a Turing Machine halts and says "yes" if the answer is yes, but may run forever if the answer is no.
- Does this Turing Machine ever print a 0?
- Does this program ever produce output?

**Undecidable**: no Turing Machine can solve it.
- **Halting Problem**: does this Turing Machine halt on this input?
- **Entscheidungsproblem**: is this first-order logic formula provable?
- **Rice's theorem**: any non-trivial semantic property of programs is undecidable
- **Post Correspondence Problem**
- **10th Hilbert Problem**: does this Diophantine equation have integer solutions? (proved undecidable by Matiyasevich in 1970)

Note on the 10th Hilbert Problem: Hilbert included it in his famous 1900 list of 23 open problems. Diophantine equations are polynomial equations with integer coefficients where only integer solutions count. The question of whether a general algorithm exists to determine solvability was open for decades - this is the direct descendant of the Diophantus number theory that opens [[Source: The Annotated Turing]].

## Reductions

A **reduction** from problem A to problem B shows that if you could solve B, you could solve A. Reductions are the primary tool for proving undecidability:

1. Start with a known undecidable problem (typically the Halting Problem)
2. Show it reduces to your target problem
3. Conclude: if your target were decidable, so would be the Halting Problem - contradiction

**Many-one reductions** and **Turing reductions** formalize this. A problem is **Turing-complete** if every computable problem reduces to it (i.e., it is at least as hard as anything computable).

## The Church-Turing Thesis

The **Church-Turing thesis** (not a theorem) is the claim that any function computable by an informal "effective procedure" can be computed by a Turing Machine. Three independently developed formalisms - Turing Machines, Church's lambda calculus, and Godel/Herbrand/Kleene's recursive functions - all turned out to be equivalent in expressive power, which is strong evidence for the thesis.

The thesis cannot be formally proved because "effective procedure" is an informal concept. It is widely accepted as correct. Extensions like hypercomputation or oracle machines allow computing functions beyond Turing Machines, but these require unrealizable physical assumptions.

## Computable Numbers

Turing's paper is specifically about **computable numbers** - real numbers whose decimal (binary) expansion can be produced by a Turing Machine. Key facts:
- Computable numbers are countably infinite (each corresponds to at least one Turing Machine, and machines are enumerable via Description Numbers)
- Real numbers are uncountably infinite (Cantor's diagonal argument)
- Therefore most real numbers are not computable - they cannot be expressed by any algorithm

Examples of computable numbers: all rationals, sqrt(2), pi, e, any algebraic number, any number definable by a convergent series with computable terms.

Examples of non-computable numbers: Chaitin's Omega (the halting probability), the "diagonal" number beta constructed by listing all computable sequences - definable but not computable.

## Number Classification Background

The backdrop for computability theory is classical number classification:
- **Integers**: ..., -2, -1, 0, 1, 2, ...
- **Rationals**: expressible as p/q, equivalently decimal expansions with repeating patterns
- **Irrationals**: non-repeating decimals (sqrt(2), pi, e); include algebraic and transcendental numbers
- **Algebraic numbers**: solutions to polynomial equations with integer coefficients (sqrt(2) is algebraic, solving x^2 - 2 = 0)
- **Transcendental numbers**: not solutions to any such equation (pi proved transcendental by Lindemann 1882; e by Hermite 1873)
- **Real numbers**: the continuum; all of the above excluding imaginary numbers
- **Computable numbers**: Turing's subset of the reals

Transcendental numbers exist because algebraic numbers are countable (each polynomial has finitely many roots, and polynomials with integer coefficients are enumerable), but real numbers are not. Similarly, computable numbers exist as a strict subset of reals.

## Complexity Theory (Beyond Computability)

Computability theory asks what can be computed at all. **Complexity theory** asks what can be computed efficiently. The main classes:
- **P**: decidable in polynomial time
- **NP**: verifiable in polynomial time; whether P = NP is the central open problem in CS
- **PSPACE, EXP**: polynomial/exponential space or time

All of complexity theory is built on top of the Turing Machine model. Turing himself anticipated efficiency concerns, noting that the Universal Machine's practical limitations are "considerations of speed apart."

## Related Concepts

- [[Turing Machines]] - the computational model at the foundation
- [[Alan Turing]] - founder of the field
- [[Source: The Annotated Turing]] - annotated reading of the founding paper

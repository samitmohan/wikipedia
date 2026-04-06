---
title: Data Models and Query Languages
tags: [concept, cs, databases]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Data Models and Query Languages

The choice of data model is one of the most consequential in system design. Each model makes assumptions about the access patterns, relationships, and query needs - and these assumptions determine ease of use, performance, and schema flexibility.

## Relational Model

Edgar Codd's 1970 model: data organized in **relations** (tables), each relation is an unordered collection of tuples (rows). Joins at query time. Dominant for 30+ years.

Strengths: general-purpose, well-understood query optimizer, strong normalization (no data duplication), rich ecosystem, ACID transactions.

Object-relational mismatch: most application code is in OOP; mapping between objects and relational tables requires an ORM layer. Document model can reduce this impedance.

## Document Model (NoSQL)

Documents = self-contained JSON/XML records. One-to-many relationships are modeled by nesting. No joins required for typical access patterns (a user profile with addresses is one document, not 3 joined tables).

**Schema-on-read**: no schema enforcement in the database; structure is implicit in application code. Contrast with schema-on-write (relational - schema enforced on write). Schema-on-read is similar to dynamic typing; useful when items in the collection have different fields or when schema changes are frequent.

**When document model wins**: data has a document-like structure (tree of one-to-many relationships). Application always loads the whole document. Data locality: entire document stored contiguously; single disk seek for all document data.

**When relational wins**: many-to-many relationships (referencing data in other documents requires application-level joins - or multiple queries). Joins in document databases are either done by the application or not at all.

**When to use neither (graph model)**: highly interconnected data where everything relates to everything.

## Graph Model

For highly connected data: social networks, web graphs, road networks, recommendation engines.

### Property Graphs

Vertices (nodes) and edges (relationships), each with arbitrary key-value properties. Each edge has:
- A unique ID
- Tail vertex (where edge starts)
- Head vertex (where edge ends)
- A label (type of relationship)
- Properties

Querying with **Cypher** (Neo4j query language):
```cypher
MATCH (person)-[:BORN_IN]->(city)-[:WITHIN*0..]->(us:Location {name:'United States'})
RETURN person.name
```
Variable-length path traversal (`*0..`) is natural in Cypher; very hard in SQL.

### Triple-Stores / RDF

Data stored as three-part statements: (subject, predicate, object). SPARQL query language. Foundation of the Semantic Web. Less commonly used in practice than property graphs.

### Datalog

Foundation of academic logic programming (Prolog ancestor). Defines rules that can be queried. More powerful than SQL for recursive queries; less commonly used in mainstream products.

## Query Languages

**Declarative**: SQL, Cypher, SPARQL. Specify *what* you want, not *how* to compute it. Database optimizer chooses execution strategy. Enables optimization without changing application code. Safer for parallel execution.

**Imperative**: most programming languages. Specify exact steps. Hard for optimizer to work with.

**MapReduce**: a programming model that is neither fully declarative nor fully imperative. More powerful than SQL for some processing but harder to use. Evolved into higher-level frameworks (Hive, Pig) that compile to MapReduce while exposing declarative interfaces.

**Key insight**: the data model determines which operations are natural. SQL makes joins easy; Cypher makes graph traversal easy; document databases make nested document access easy. Choose the model that matches your access patterns.

## Connections
- [[Storage Engines]] - how the data model is physically stored
- [[Database Transactions]] - ACID semantics apply differently to relational vs document vs graph databases
- [[Stream and Batch Processing]] - batch jobs often read from columnar storage (another data model)
- [[Source: Designing Data-Intensive Applications]] - primary source

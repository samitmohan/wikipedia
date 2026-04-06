---
title: Data Encoding
tags: [concept, cs, databases, serialization]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Data Encoding

How in-memory data structures are translated to bytes for storage or network transmission - and back. This is called encoding (serialization / marshalling) and decoding (deserialization / unmarshalling). The choice of encoding format determines schema evolution capabilities, cross-language compatibility, and performance.

## Language-Specific Formats

Java Serialization, Python's pickle, Ruby Marshal. Tied to one language; poor performance; security risks (arbitrary class instantiation on decode); poor versioning. Avoid for anything that persists or crosses process boundaries.

## JSON, XML, CSV

Ubiquitous, human-readable, language-independent. Problems:
- Ambiguous number encoding (JSON can't distinguish integer from float; no int64 support in JavaScript)
- No binary string support (base64 workaround wastes ~33% space)
- Optional schema validation (XSD for XML, JSON Schema), but not universally used
- Schema evolution is ad-hoc and manual

**Binary JSON variants** (MessagePack, BSON, BJSON): compact binary representation of JSON. Save some space but preserve JSON's type limitations. Not used as widely as purpose-built binary formats.

## Thrift (Meta) and Protocol Buffers (Google)

Both require a schema (IDL file) from which code is generated for encoding/decoding. Binary format - far more compact than JSON.

**Thrift**: two binary encodings - BinaryProtocol and more compact CompactProtocol. Fields identified by **field tags** (integer IDs) in the schema.

**Protocol Buffers (protobuf)**: similar to Thrift CompactProtocol. Each field is a (field_tag, type, value) triple; optional fields simply omitted if not set.

**Schema evolution**: the key advantage. Field tags are the true identity of a field - names can change. Rules:
- **Forward compatibility** (old code reads new data): new fields with new tags are ignored by old code.
- **Backward compatibility** (new code reads old data): new required fields would break old data; all new fields must be optional or have defaults.
- Changing a field's datatype can work if wire types are compatible (e.g., int32 to int64).
- Removing a field: must never reuse that tag number (old data still has it).

## Avro (Apache Hadoop project)

Different design: **no field tags in the encoded data**. The encoding is just values packed back-to-back. The schema is needed to decode.

**Writer's schema** (used when data was written) may differ from **reader's schema** (used when reading). Avro resolves by matching fields by name. Missing fields use defaults; extra fields are ignored.

**Schema evolution**: since schemas are matched by field name (not tag), Avro is more flexible about schema changes than Thrift/protobuf, but field names become load-bearing (renaming is harder).

**Where the writer's schema is stored**:
- Large file with many records: schema in the file header (Avro object container files, e.g., Parquet files)
- Database: schema version ID in each row; schemas stored in a schema registry
- Network: negotiated at connection setup (Avro RPC)

**Dynamically typed schema**: Avro's lack of code generation makes it friendlier to dynamic languages. Also good for auto-generated schemas (e.g., dumping a database table - schema derived from SQL table definition).

## The Merits of Schemas

Compared to "schemaless" JSON:
- More compact (no field names in encoded data for binary formats)
- Schema is documentation that is always up to date (because it must compile)
- Schema database enables backward/forward compatibility checking
- Automatic code generation for statically typed languages

## Modes of Dataflow

### Through Databases
A process writes encoded data; another reads it. The database may contain data from old schema versions (existing records not re-encoded on schema migration). Must handle the case where new code writes, old code reads (forward compat) and vice versa.

**Data outlives code**: schema migrations in large databases are slow. Five-year-old data written in a different schema version is the norm, not the exception.

### Through Services: REST and RPC

**REST**: uses HTTP features (verbs, content types, caching, URLs). Not a protocol; an architectural style. OpenAPI (Swagger) describes REST APIs.

**RPC (Remote Procedure Calls)**: pretends a network call is a local function call. Fundamental problems: network is unreliable (retries lead to duplicate requests if not idempotent), latency is variable and unpredictable, parameters must be serialized (no pass-by-reference), different language types don't map cleanly.

Modern RPC frameworks (gRPC, Thrift, Avro RPC) acknowledge these differences. gRPC uses Protocol Buffers over HTTP/2 and is widely used for microservice communication.

**Evolvability for RPC**: assume server is updated first, clients after. New server must be backward compatible with old clients (can decode old request formats). Old clients must be forward compatible with new server (ignore new response fields).

### Through Message Brokers (Async)

Message queues (RabbitMQ, ActiveMQ) and log-based brokers ([[Kafka]]). Publisher sends to queue/topic; consumer reads asynchronously. Decouples producers from consumers, provides buffering, enables fan-out.

Encoding format in messages matters: must handle forward/backward compatibility as producers and consumers are deployed independently.

## Connections
- [[Stream and Batch Processing]] - Kafka messages and Parquet files both use these encoding concepts
- [[Storage Engines]] - column storage formats (Parquet, ORC) are columnar Avro variants
- [[Distributed Systems Fundamentals]] - schema evolution is a form of protocol versioning
- [[Source: Designing Data-Intensive Applications]] - primary source

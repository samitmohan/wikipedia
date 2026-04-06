---
title: Model Context Protocol (MCP)
tags: [concept, cs, llm, agents, tool-use]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Model Context Protocol (MCP)

An open standard (released by Anthropic, late 2024) that provides a universal interface between AI models and external tools, data sources, and services. Model-agnostic: any AI can be a client, any service can be a server.

## The Problem It Solves

Without a standard, N models × M tools requires N×M custom integrations. Adding one new model means M new integrations; adding one new tool means N. Unsustainable.

MCP reduces this to N+M: each model implements MCP once, each tool implements MCP once. USB for AI integrations.

## Architecture

**Client-Server model**:
- **MCP Client**: the AI model/agent (e.g., Claude, Claude Code)
- **MCP Server**: exposes tools/data/prompts over the protocol
- **Transport**: stdio (local process) or HTTP+SSE (remote)

Communication is JSON-RPC 2.0 over the transport layer.

## Three Core Capabilities

**Tools**: functions the AI can call with arguments and receive results. Examples: run_query(sql), search_web(query), send_email(to, subject, body).

**Resources**: data sources the AI can read. Identified by URIs. Examples: `file:///home/user/doc.txt`, `postgres://db/schema`, `github://repo/issues`. Resources can be static (read once) or dynamic (real-time).

**Prompts**: reusable prompt templates that servers can expose. Users can invoke them directly or the AI can suggest them. Enables standardized workflows across tools.

## Protocol Flow

```
Client                          Server
  |--- initialize (capabilities) -->|
  |<-- initialized (capabilities) --|
  |                                 |
  |--- tools/list ----------------->|
  |<-- [tool definitions] ----------|
  |                                 |
  |--- tools/call (name, args) ---->|
  |<-- tool result -----------------|
```

Capabilities negotiation at startup: client and server exchange what they support (tools, resources, prompts, sampling).

## MCP vs. Raw Function Calling

| | Raw Function Calling | MCP |
|--|---------------------|-----|
| Portability | Model-specific schemas | Universal standard |
| Discovery | Hardcoded | Dynamic (tools/list) |
| Auth | Ad-hoc | Standardized |
| Local/remote | Manual | Both via transports |
| Ecosystem | Isolated | Shared servers |

MCP enables reusing a GitHub MCP server across Claude, GPT, and any other compliant client without changes.

## Sampling

MCP supports an inverse pattern: servers can request completions from the AI client. This enables:
- Servers that use AI to pre-process data before returning it
- Human-in-the-loop flows where server asks the model for guidance
- Recursive agent patterns

## Claude Code and MCP

[[Claude Code]] is an MCP client. Users can connect MCP servers to give Claude Code access to databases, external APIs, documentation systems, etc. The CLAUDE.md can configure which MCP servers are available per project.

## Connections

- [[AI Agents]] - MCP is the tool interface for agents
- [[Claude Code]] - uses MCP as its tool protocol
- [[Retrieval-Augmented Generation]] - RAG can be exposed as an MCP resource

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 8

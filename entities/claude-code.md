---
title: Claude Code
tags: [entity, tool, cs, agents]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Claude Code

Anthropic's agentic coding assistant that runs in the terminal. Reads entire codebases, runs commands, edits files, and reasons about complex software tasks - all driven by Claude.

Unlike inline code assistants (single file), Claude Code has visibility into the entire project and can trace bugs across frontend, API, and database layers.

## Architecture (How It Works)

**Agentic harness**: the same LLM wrapped in a loop that enables tool use and feedback.

### Tool Categories

1. **Read tools**: file read, grep, glob, web fetch - always safe, auto-approved
2. **Write tools**: file edit, create - user approval required
3. **Execute tools**: bash commands - approval required; destructive operations confirmed
4. **Agent tools**: spawn sub-agents (Task tool) with isolated context windows
5. **UI tools**: ask user questions, display output

### Context Management

Context windows are finite. Claude Code manages this through:
- **Compact/summarization**: compress earlier parts of conversation when approaching limits
- **CLAUDE.md**: persistent project instructions loaded at session start
- **Memory files**: `~/.claude/projects/*/memory/` for cross-session knowledge
- **Sub-agents**: delegate work to isolated agents to protect main context

### Safety and Permissions

Three permission tiers:
- **Auto-approved**: read-only operations (safe by default)
- **User confirmation**: writes, executes, network calls
- **Explicit confirmation**: destructive ops (rm -rf, git reset --hard, etc.)

### Hooks System

Shell commands that execute in response to tool events (PreToolUse, PostToolUse, SessionStart). Enables custom automation, validation, and logging.

### Skills System

Reusable prompt templates ("skills") invoked via the Skill tool. Loaded on demand; can encode complex multi-step workflows.

### Sub-Agent Architecture

The Task tool spawns sub-agents with:
- Isolated context windows (no pollution from parent)
- Specific instructions crafted by parent
- Run in background or foreground
- Optional git worktree isolation

## MCP Integration

Claude Code is an [[Model Context Protocol]] client. Users can connect MCP servers to extend its capabilities: databases, external APIs, custom tools.

## Configuration

- **CLAUDE.md**: project-specific instructions, checked into codebase
- **~/.claude/CLAUDE.md**: global user instructions
- **Settings**: permission modes, tool approval preferences
- **Keybindings**: customizable keyboard shortcuts

## Connections

- [[AI Agents]] - Claude Code is an instance of the agentic pattern
- [[Model Context Protocol]] - tool interface
- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 11 details its internals

## Sources

- [[Source: A Complete Visual Guide to Mastering Modern AI & LLMs]] - Chapter 11

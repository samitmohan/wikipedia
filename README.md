# Personal Wiki

A personal knowledge base maintained by Claude Code. Covers LLMs, systems, CS research,
and personal tracking - interlinked markdown, browsable in Obsidian.

Built on the [LLM Wiki](llm-wiki.md) pattern: the LLM writes and maintains all pages,
you source and curate. Knowledge compounds across sessions instead of being re-derived
on every query.

## Demo

<video src="demo.mp4" controls width="100%"></video>

## Structure

```
wiki/
  CLAUDE.md        # schema governing how Claude maintains this wiki
  index.md         # catalog of all pages, updated on every ingest
  log.md           # append-only session log
  overview.md      # human entry point
  concepts/        # topic and concept pages
  entities/        # people, tools, organizations
  sources/         # one summary page per ingested source
  personal/        # goals, journal, self-improvement
  raw/             # source documents (never modified)
```

## Setup

```bash
uv sync

# Build the search index (first time, ~30s)
uv run search.py index
```

### LLM backend

The tools auto-detect which backend to use based on env vars:

| Priority | Backend | Requirement |
|----------|---------|-------------|
| 1 | Claude (`claude-opus-4-6`) | `ANTHROPIC_API_KEY` set |
| 2 | Ollama (`llama3` default) | `ollama serve` running |

```bash
# Claude (primary)
export ANTHROPIC_API_KEY=sk-ant-...

# Ollama (fallback - no API key needed)
ollama serve                       # in a separate terminal
export OLLAMA_MODEL=llama3         # optional, llama3 is default
export OLLAMA_HOST=http://localhost:11434  # optional
```

## Web UI

```bash
uv run app.py
# open http://localhost:8000

uv run app.py --host 0.0.0.0 --port 8080  # custom bind
uv run app.py --reload                      # dev mode
```

**Search mode** - semantic search over all pages. Results link to Obsidian via deep-link.

**Ask mode** - type a question, get a streaming LLM answer with citations and source cards.

Keyboard shortcuts: `Enter` run, `Tab` switch mode, `/` focus input, `Esc` clear.

## CLI

```bash
uv run search.py          # interactive chat
uv run search.py index    # rebuild the index
```

Multi-turn conversation. Type `clear` to reset, `exit` to quit.

## Wiki operations

**Ingest** - drop a file into `raw/` and tell Claude:

```
ingest raw/paper.pdf
```

Claude reads it, writes a summary to `sources/`, updates concept and entity pages,
updates `index.md`, and appends to `log.md`. One source typically touches 5-15 pages.

**Query** - ask a question in a Claude Code session. Claude reads `index.md` to find
relevant pages, synthesizes an answer with citations, and optionally files the answer
as a new page.

**Lint** - `lint the wiki` - finds contradictions, orphan pages, stale claims, missing
cross-references.

## Tests

```bash
uv run --with pytest pytest tests/ -v
```

## Stack

- **Embeddings**: `all-MiniLM-L6-v2` via `sentence-transformers`, stored as `.npz`
- **LLM**: Claude Opus 4.6 (Anthropic API) or Ollama (local)
- **Web**: FastAPI + uvicorn, vanilla JS/CSS, SSE streaming
- **Notes**: Obsidian

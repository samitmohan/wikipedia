# Wiki Semantic Search - Design Spec

**Date**: 2026-04-06
**Status**: Approved

## Problem

Obsidian's built-in search is keyword-only. Queries like "memory efficiency in transformers" miss pages that use different terminology. No CLI access without opening Obsidian.

## Solution

A local semantic search tool that:
- Runs from the terminal
- Uses a local embedding model (no API calls)
- Presents results in an interactive fzf selector
- Opens the selected page directly in Obsidian

## Architecture

Single Python script (`search.py`) with two subcommands: `index` and `search`.

```
wiki/
  search.py           # the tool
  search_index.npz    # generated index (gitignored)
  pyproject.toml      # uv project
```

## Components

### Indexer (`uv run search.py index`)

1. Walk all `**/*.md` files in the wiki, skipping `raw/`
2. For each file: extract title from frontmatter `title:` field (fall back to filename), concatenate with body text
3. Truncate to 512 tokens
4. Batch embed using `sentence-transformers` with `all-MiniLM-L6-v2` (Metal/MPS backend on M4)
5. Save `search_index.npz` with arrays:
   - `embeddings`: float32, shape (N, 384)
   - `paths`: relative paths from wiki root (e.g. `concepts/neural-networks.md`)
   - `titles`: page titles
   - `snippets`: first 150 chars of body text

### Searcher (`uv run search.py` or `uv run search.py search`)

1. Load `search_index.npz`
2. Prompt: `Query: `
3. Embed the query with the same model
4. Compute cosine similarity against all page embeddings
5. Return top 20 results
6. Format each line: `{score:.2f}  {title}  |  {snippet}`
7. Pipe formatted lines to `fzf`
8. On selection, open in Obsidian: `open "obsidian://open?vault=wiki&file={path_without_ext}"`

## Dependencies

```toml
[project]
name = "wiki-search"
requires-python = ">=3.11"
dependencies = [
    "sentence-transformers",
    "numpy",
]
```

`fzf` installed via Homebrew (`brew install fzf`).

## Error Handling

| Situation | Behavior |
|-----------|----------|
| Index missing at search time | Auto-run index build first, then search |
| `fzf` not installed | Print `brew install fzf` and exit |
| Model not cached | Downloads automatically on first `index` run (~80MB) |
| No frontmatter title | Fall back to filename (stripped of `.md`) |

## Configuration

One constant at the top of `search.py`:

```python
VAULT_NAME = "wiki"  # must match Obsidian vault name
```

## Usage

```bash
# First time / after ingesting new sources:
uv run search.py index

# Search:
uv run search.py
# → prompts for query → fzf selector → opens in Obsidian
```

## Out of Scope

- Real-time index updates (rebuild manually after ingest)
- Searching raw PDFs
- Filtering by tag or date
- Web UI

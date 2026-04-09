# Project: LLM Wiki

## Objective
Build a persistent, compounding personal knowledge base maintained by Claude Code at `~/personal/wiki`. The wiki covers personal tracking (goals, health, journal), CS research, and reading notes — all integrated into one interlinked markdown wiki browsable via Obsidian.

## Success Criteria
- [ ] Directory structure created and git-initialized at `~/personal/wiki`
- [ ] CLAUDE.md schema written — governs all future Claude wiki maintenance sessions
- [ ] index.md and log.md bootstrapped and ready
- [ ] Overview page written as the wiki entry point
- [ ] Obsidian vault opens cleanly with the wiki directory
- [ ] First ingest workflow documented end-to-end in CLAUDE.md

## Architecture

### Directory Structure
```
~/personal/wiki/
  CLAUDE.md          # Schema: governs how Claude maintains the wiki
  index.md           # Catalog of all pages with one-line summaries
  log.md             # Append-only chronological log of ingests/queries/lints
  overview.md        # Entry point — what this wiki is, how to navigate it
  raw/               # Raw source files (articles, PDFs, notes) — immutable
  concepts/          # Concept and topic pages (CS, health, psychology, etc.)
  entities/          # People, tools, projects, organizations
  personal/          # Goals, health tracking, journal entries, self-improvement
  sources/           # One summary page per ingested source
```

### Page Format
All wiki pages use YAML frontmatter:
```yaml
---
title: Page Title
tags: [concept, cs, health, personal, entity, source, ...]
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources: N   # number of sources that informed this page
---
```

### Special Files
- **index.md**: One entry per page — `[Title](path)` + one-line summary + tags. Updated on every ingest.
- **log.md**: Append-only. Each entry: `## [YYYY-MM-DD] operation | title`. Machine-parseable with grep.
- **overview.md**: Human-readable entry point. Describes wiki purpose, categories, navigation tips.

### Source Types
- Web articles (markdown via Obsidian Web Clipper)
- PDFs / research papers
- Personal notes (journal, goals, health entries)

## Constraints & Tradeoffs

### Non-negotiable
- Raw sources in `raw/` are immutable — Claude reads but never modifies them
- Claude owns all wiki pages — user reads, Claude writes
- log.md is append-only — never overwrite past entries
- index.md must be updated on every ingest

### Acceptable Tradeoffs
- Flexible/organic structure — no rigid templates enforced
- Directory structure can evolve as the wiki grows
- New categories can be added as needed (no pre-approval required)

### Out of Scope
- Embedding-based RAG or vector search (use index.md for now)
- Marp slide decks (not requested initially)
- qmd search engine (start with index.md, add later)
- Dataview complex queries (frontmatter added but no required query patterns)

## Implementation Strategy

### Ingest Workflow
1. User drops source into `raw/` and says "ingest [filename]"
2. Claude reads the source
3. Claude and user briefly discuss key takeaways (optional)
4. Claude writes a summary page in `sources/`
5. Claude updates/creates relevant concept, entity, or personal pages
6. Claude updates `index.md`
7. Claude appends to `log.md`
8. A single source may touch 5-15 wiki pages

### Query Workflow
1. User asks a question
2. Claude reads index.md to find relevant pages
3. Claude reads relevant pages
4. Claude synthesizes an answer with citations to wiki pages
5. If the answer is valuable, Claude files it as a new page

### Lint Workflow (on demand)
1. Find contradictions between pages
2. Find orphan pages (no inbound links)
3. Find important concepts mentioned but lacking their own page
4. Find stale claims superseded by newer sources
5. Suggest new questions / sources to investigate

### Preferred Patterns
- Wikilinks `[[Page Name]]` for cross-references (Obsidian-compatible)
- One concept per page — small focused pages over large monoliths
- Every claim traceable to a source page
- Personal and research content integrated, not siloed

### Anti-patterns
- Do not write raw source content into wiki pages — summarize and synthesize
- Do not create duplicate pages — update existing ones
- Do not let index.md fall out of date

## Open Questions
- What Obsidian plugins to configure (Dataview, Web Clipper, Marp) — TBD as user installs
- Whether to push the wiki git repo to GitHub — TBD: user decides

## Reference
- Guide: `~/personal/llm-wiki.md`
- Obsidian vault: `~/personal/wiki`
- Raw sources: `~/personal/wiki/raw/`

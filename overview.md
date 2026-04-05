---
title: Overview
tags: [meta]
created: 2026-04-06
updated: 2026-04-06
sources: 0
---

# Wiki

A personal knowledge base maintained by Claude Code. Covers three domains:

- **Personal** - goals, health, psychology, journal entries, self-improvement tracking
- **Research** - CS papers, blogs, technical deep-dives, evolving understanding of topics
- **Reading** - notes from books and articles read over time

## How It Works

Claude writes all pages. I curate sources, ask questions, and direct the analysis.

Raw sources live in `raw/` and are never modified. The wiki is the compiled, cross-referenced, maintained synthesis of everything read and thought about.

## Navigation

- [[index]] - catalog of all pages, searchable by category
- [[log]] - timeline of ingests and queries

## Categories

### Concepts
Topic and idea pages. CS concepts, psychological frameworks, health knowledge, anything worth a dedicated page.

### Entities
People, tools, projects, organizations. References to who and what shows up across sources.

### Personal
Goals, health logs, journal entries, self-improvement notes. Integrated with research — psychology research informs personal practice, etc.

### Sources
One summary page per ingested source. The raw material that informs everything else.

## Workflow

**Adding a source**: Drop it in `raw/` and tell Claude to ingest it.

**Asking a question**: Ask Claude directly. It reads the index, finds relevant pages, synthesizes an answer. Valuable answers get filed as new pages.

**Maintenance**: Periodically ask Claude to lint — find orphans, contradictions, gaps.

## Obsidian Tips

- Graph view shows the shape of the wiki — hubs, orphans, clusters
- Dataview plugin can query the frontmatter tags/dates for dynamic tables
- Obsidian Web Clipper converts web articles to markdown for `raw/`

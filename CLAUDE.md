# Wiki Schema

This file governs how Claude maintains this wiki. Read it at the start of every wiki session.

## What This Wiki Is

A personal knowledge base covering:
- **Personal**: goals, health, psychology, journal entries, self-improvement
- **Research**: CS papers, blogs, articles, technical deep-dives
- **Reading notes**: books, articles read over time

Owner: Samit. Claude writes all wiki pages. Samit reads, curates sources, asks questions.

## Directory Structure

```
wiki/
  CLAUDE.md          # This file - schema and operating instructions
  index.md           # Catalog of all pages (update on every ingest)
  log.md             # Append-only chronological log
  overview.md        # Entry point for human navigation
  raw/               # Raw source files - NEVER modify these
  concepts/          # Concept and topic pages
  entities/          # People, tools, projects, organizations
  personal/          # Goals, health, journal, self-improvement
  sources/           # One summary page per ingested source
```

New directories can be added as the wiki grows. Keep structure organic.

## Page Format

Every wiki page uses this frontmatter:

```yaml
---
title: Page Title
tags: [tag1, tag2]
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources: N
---
```

**Tags to use**: `concept`, `cs`, `health`, `psychology`, `personal`, `entity`, `person`, `tool`, `project`, `source`, `journal`, `goal`, `reading`

**Cross-references**: Use wikilinks `[[Page Name]]` for all internal links. This makes Obsidian graph view work.

**Writing style**: Synthesize and compress. No filler. Every sentence should earn its place.

## Special Files

### index.md
A catalog of every page in the wiki. Format:

```markdown
## Category Name
| Page | Summary | Tags |
|------|---------|------|
| [[Page Name]] | One-line description | tag1, tag2 |
```

**Rules**:
- Update on every ingest (add new pages, update summaries if pages change significantly)
- Read this first when answering queries — use it to find relevant pages before reading them

### log.md
Append-only record of all wiki operations. Format:

```markdown
## [YYYY-MM-DD] operation | title
Brief description of what happened.
Pages created: [[page1]], [[page2]]
Pages updated: [[page3]]
```

Operations: `ingest`, `query`, `lint`, `update`

**Rules**:
- Never modify past entries
- Always append — never overwrite
- One entry per session operation

## Operations

### Ingest
When user says "ingest [source]":

1. Read the source from `raw/` (or content provided inline)
2. Discuss key takeaways briefly with user if they want
3. Write a source summary page in `sources/[slug].md`
4. Update or create relevant concept pages in `concepts/`
5. Update or create relevant entity pages in `entities/`
6. Update personal pages in `personal/` if relevant
7. Update `index.md` with all new/changed pages
8. Append to `log.md`

A single source typically touches 5-15 pages. Don't be conservative - cross-reference aggressively.

**Source summary page format** (`sources/`):
```markdown
---
title: "Source: [Title]"
tags: [source, ...]
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources: 1
---

# [Title]

**Type**: article / paper / note / book
**Author**: ...
**Date**: ...
**Link**: (if available)

## Summary
[2-4 paragraph synthesis]

## Key Points
- ...

## Connections
- [[Concept Page]] - how this source relates
- [[Entity Page]] - relevant people/tools mentioned

## Quotes
> Notable quotes if any
```

### Query
When user asks a question:

1. Read `index.md` to identify relevant pages
2. Read the relevant pages
3. Synthesize an answer with citations: e.g., "According to [[Page Name]]..."
4. If the answer is valuable (new synthesis, connection, analysis), file it as a new page
5. Append to `log.md`

Answers can be:
- Inline markdown response
- Filed as a new page in `concepts/` or wherever appropriate
- A comparison table (file as a page if valuable)

### Lint
When user asks to lint/health-check the wiki:

1. Scan index.md for orphan pages (no inbound wikilinks)
2. Look for contradictions between pages
3. Find concepts mentioned but lacking their own page
4. Find stale claims (older pages not updated after newer sources)
5. Suggest: new questions to investigate, new sources to find
6. Report findings; ask user which to fix
7. Append lint report to `log.md`

### Update
When user provides new information, corrections, or a new perspective:

1. Update relevant pages
2. Note what changed and why in the page (or in a section at the bottom)
3. Update `updated` frontmatter date
4. Append to `log.md`

## Cross-Referencing Rules

- When creating any page, link to existing related pages using `[[Page Name]]`
- When updating a page, check if new pages from this session should be linked
- Entity pages (people, tools) should list all sources that mention them
- Concept pages should list related concepts and the sources that inform them

## Conflict Resolution

If a new source contradicts an existing claim:
- Note the contradiction explicitly on the concept page
- Do not silently overwrite — preserve both claims with attribution
- Example: "[[Source A]] claims X. [[Source B]] contradicts this, arguing Y."

## Session Start Checklist

At the start of each wiki session:
1. Read this CLAUDE.md
2. Read `index.md` to understand current wiki state
3. Check `log.md` tail (last 3-5 entries) for recent context
4. Proceed with user's request

## graphify

This project has a graphify knowledge graph at graphify-out/.

Rules:
- Before answering architecture or codebase questions, read graphify-out/GRAPH_REPORT.md for god nodes and community structure
- If graphify-out/wiki/index.md exists, navigate it instead of reading raw files
- After modifying code files in this session, run `python3 -c "from graphify.watch import _rebuild_code; from pathlib import Path; _rebuild_code(Path('.'))"` to keep the graph current

# Wiki Semantic Search Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local CLI semantic search tool for the wiki that uses sentence-transformers embeddings and fzf for interactive result selection, opening chosen pages in Obsidian.

**Architecture:** Single `search.py` script with two subcommands (`index`, `search`). Pure functions for text extraction and similarity ranking are tested independently. Model and subprocess calls are isolated to top-level functions and mocked in tests.

**Tech Stack:** Python 3.11+, sentence-transformers (`all-MiniLM-L6-v2`), numpy, fzf (system), uv

---

## File Map

| File | Action | Responsibility |
|------|--------|---------------|
| `pyproject.toml` | Create | Project deps and metadata |
| `search.py` | Create | All logic: extract_text, rank_by_similarity, build_index, search, main |
| `tests/test_search.py` | Create | Tests for pure functions and mocked integrations |
| `.gitignore` | Modify | Add `search_index.npz` |

---

### Task 1: Project Setup

**Files:**
- Create: `pyproject.toml`
- Modify: `.gitignore`

- [ ] **Step 1: Create pyproject.toml**

```toml
[project]
name = "wiki-search"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "sentence-transformers",
    "numpy",
]

[project.optional-dependencies]
dev = ["pytest"]
```

- [ ] **Step 2: Add search_index.npz to .gitignore**

Open `.gitignore` (create if it doesn't exist) and add:

```
search_index.npz
```

- [ ] **Step 3: Install dependencies**

```bash
uv sync --extra dev
```

Expected: resolves and installs sentence-transformers, numpy, pytest into `.venv/`

- [ ] **Step 4: Commit**

```bash
git add pyproject.toml .gitignore uv.lock
git commit -m "feat: add wiki-search project setup"
```

---

### Task 2: Text Extraction

**Files:**
- Create: `search.py` (initial skeleton + `extract_text`)
- Create: `tests/test_search.py`

- [ ] **Step 1: Write failing tests for extract_text**

Create `tests/test_search.py`:

```python
from pathlib import Path
import pytest
from search import extract_text


def test_extract_title_from_frontmatter(tmp_path):
    md = tmp_path / "test.md"
    md.write_text(
        "---\ntitle: My Test Page\ntags: [concept]\n---\n\n# Heading\n\nSome body text here."
    )
    title, text, snippet = extract_text(md)
    assert title == "My Test Page"


def test_extract_body_excludes_frontmatter(tmp_path):
    md = tmp_path / "test.md"
    md.write_text(
        "---\ntitle: My Test Page\n---\n\nBody content starts here."
    )
    title, text, snippet = extract_text(md)
    assert "title:" not in text
    assert "Body content starts here" in text


def test_extract_title_fallback_to_filename(tmp_path):
    md = tmp_path / "neural-networks.md"
    md.write_text("No frontmatter here.\n\nJust body.")
    title, text, snippet = extract_text(md)
    assert title == "neural-networks"


def test_snippet_max_150_chars(tmp_path):
    md = tmp_path / "long.md"
    md.write_text("---\ntitle: Long\n---\n\n" + "x" * 300)
    title, text, snippet = extract_text(md)
    assert len(snippet) <= 150


def test_text_includes_title_and_body(tmp_path):
    md = tmp_path / "test.md"
    md.write_text("---\ntitle: Search Test\n---\n\nImportant content.")
    title, text, snippet = extract_text(md)
    assert "Search Test" in text
    assert "Important content" in text
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_search.py -v
```

Expected: `ModuleNotFoundError: No module named 'search'`

- [ ] **Step 3: Create search.py with extract_text**

Create `search.py`:

```python
from pathlib import Path
import subprocess
import sys
import numpy as np

VAULT_NAME = "wiki"
WIKI_ROOT = Path(__file__).parent
INDEX_PATH = WIKI_ROOT / "search_index.npz"
MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K = 20


def extract_text(path: Path) -> tuple[str, str, str]:
    """Parse a markdown file. Returns (title, full_text, snippet)."""
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()

    title = path.stem  # fallback
    body_lines = []
    in_frontmatter = False
    frontmatter_seen = False

    for i, line in enumerate(lines):
        if i == 0 and line.strip() == "---":
            in_frontmatter = True
            frontmatter_seen = True
            continue
        if in_frontmatter and line.strip() == "---":
            in_frontmatter = False
            continue
        if in_frontmatter:
            if line.startswith("title:"):
                title = line.split(":", 1)[1].strip().strip('"').strip("'")
            continue
        body_lines.append(line)

    if not frontmatter_seen:
        body_lines = lines  # no frontmatter, all lines are body

    body = "\n".join(body_lines).strip()
    snippet = body[:150].replace("\n", " ").strip()
    full_text = f"{title}\n\n{body}"[:4000]  # ~1024 tokens max
    return title, full_text, snippet
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_search.py -v
```

Expected: all 5 tests PASS

- [ ] **Step 5: Commit**

```bash
git add search.py tests/test_search.py
git commit -m "feat: add extract_text with frontmatter parsing"
```

---

### Task 3: Similarity Ranking

**Files:**
- Modify: `search.py` (add `rank_by_similarity`)
- Modify: `tests/test_search.py` (add ranking tests)

- [ ] **Step 1: Write failing tests for rank_by_similarity**

Append to `tests/test_search.py`:

```python
import numpy as np
from search import rank_by_similarity


def test_rank_returns_best_match_first():
    embeddings = np.array([
        [1.0, 0.0, 0.0],  # page 0: perfect match
        [0.0, 1.0, 0.0],  # page 1: orthogonal
        [0.9, 0.1, 0.0],  # page 2: close match
    ], dtype=np.float32)
    query = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    indices = rank_by_similarity(embeddings, query, top_k=3)
    assert indices[0] == 0
    assert indices[1] == 2


def test_rank_respects_top_k():
    embeddings = np.random.rand(50, 10).astype(np.float32)
    query = np.random.rand(10).astype(np.float32)
    indices = rank_by_similarity(embeddings, query, top_k=5)
    assert len(indices) == 5


def test_rank_handles_single_page():
    embeddings = np.array([[1.0, 0.0]], dtype=np.float32)
    query = np.array([1.0, 0.0], dtype=np.float32)
    indices = rank_by_similarity(embeddings, query, top_k=20)
    assert len(indices) == 1
    assert indices[0] == 0
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_search.py::test_rank_returns_best_match_first -v
```

Expected: `ImportError: cannot import name 'rank_by_similarity'`

- [ ] **Step 3: Add rank_by_similarity to search.py**

Add after `extract_text`:

```python
def rank_by_similarity(
    embeddings: np.ndarray, query: np.ndarray, top_k: int = TOP_K
) -> np.ndarray:
    """Return indices of top_k pages sorted by cosine similarity to query."""
    norms = np.linalg.norm(embeddings, axis=1) * np.linalg.norm(query)
    scores = (embeddings @ query) / (norms + 1e-8)
    top_k = min(top_k, len(embeddings))
    return np.argsort(scores)[::-1][:top_k]
```

- [ ] **Step 4: Run all tests**

```bash
uv run pytest tests/test_search.py -v
```

Expected: all 8 tests PASS

- [ ] **Step 5: Commit**

```bash
git add search.py tests/test_search.py
git commit -m "feat: add rank_by_similarity"
```

---

### Task 4: Index Builder

**Files:**
- Modify: `search.py` (add `build_index`)
- Modify: `tests/test_search.py` (add index tests)

- [ ] **Step 1: Write failing test for build_index**

Append to `tests/test_search.py`:

```python
from unittest.mock import patch, MagicMock
from search import build_index, INDEX_PATH, WIKI_ROOT


def test_build_index_creates_npz(tmp_path, monkeypatch):
    # Create fake wiki pages
    (tmp_path / "concepts").mkdir()
    (tmp_path / "concepts" / "attention.md").write_text(
        "---\ntitle: Attention\n---\n\nSelf-attention explanation."
    )
    (tmp_path / "concepts" / "moe.md").write_text(
        "---\ntitle: MoE\n---\n\nMixture of experts."
    )

    # Patch WIKI_ROOT and INDEX_PATH to use tmp_path
    monkeypatch.setattr("search.WIKI_ROOT", tmp_path)
    index_path = tmp_path / "search_index.npz"
    monkeypatch.setattr("search.INDEX_PATH", index_path)

    # Mock the model to avoid loading 80MB
    fake_embeddings = np.array([[0.1] * 384, [0.2] * 384], dtype=np.float32)
    mock_model = MagicMock()
    mock_model.encode.return_value = fake_embeddings

    with patch("search.SentenceTransformer", return_value=mock_model):
        build_index()

    assert index_path.exists()
    data = np.load(index_path, allow_pickle=True)
    assert set(data.files) == {"embeddings", "paths", "titles", "snippets"}
    assert data["embeddings"].shape == (2, 384)
    assert "attention.md" in " ".join(data["paths"].tolist())


def test_build_index_skips_raw_directory(tmp_path, monkeypatch):
    (tmp_path / "raw").mkdir()
    (tmp_path / "raw" / "book.md").write_text("---\ntitle: Raw\n---\n\nShould be skipped.")
    (tmp_path / "page.md").write_text("---\ntitle: Page\n---\n\nIncluded.")

    monkeypatch.setattr("search.WIKI_ROOT", tmp_path)
    index_path = tmp_path / "search_index.npz"
    monkeypatch.setattr("search.INDEX_PATH", index_path)

    fake_embeddings = np.array([[0.1] * 384], dtype=np.float32)
    mock_model = MagicMock()
    mock_model.encode.return_value = fake_embeddings

    with patch("search.SentenceTransformer", return_value=mock_model):
        build_index()

    data = np.load(index_path, allow_pickle=True)
    paths = data["paths"].tolist()
    assert not any("raw" in p for p in paths)
    assert any("page.md" in p for p in paths)
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_search.py::test_build_index_creates_npz -v
```

Expected: `ImportError: cannot import name 'build_index'`

- [ ] **Step 3: Add build_index to search.py**

Add after `rank_by_similarity`:

```python
def build_index() -> None:
    """Embed all wiki markdown pages and save to search_index.npz."""
    from sentence_transformers import SentenceTransformer

    md_files = sorted(
        p for p in WIKI_ROOT.rglob("*.md")
        if "raw" not in p.parts and "docs" not in p.parts
    )

    if not md_files:
        print("No markdown files found.")
        return

    paths, titles, snippets, texts = [], [], [], []
    for path in md_files:
        title, text, snippet = extract_text(path)
        paths.append(str(path.relative_to(WIKI_ROOT)))
        titles.append(title)
        snippets.append(snippet)
        texts.append(text)

    print(f"Indexing {len(texts)} pages...")
    model = SentenceTransformer(MODEL_NAME)
    embeddings = model.encode(texts, show_progress_bar=True, device="mps")

    np.savez(
        INDEX_PATH,
        embeddings=embeddings.astype(np.float32),
        paths=np.array(paths),
        titles=np.array(titles),
        snippets=np.array(snippets),
    )
    print(f"Done. {len(texts)} pages indexed to {INDEX_PATH}")
```

- [ ] **Step 4: Run all tests**

```bash
uv run pytest tests/test_search.py -v
```

Expected: all 10 tests PASS

- [ ] **Step 5: Commit**

```bash
git add search.py tests/test_search.py
git commit -m "feat: add build_index"
```

---

### Task 5: Interactive Search + Obsidian Open

**Files:**
- Modify: `search.py` (add `search`)
- Modify: `tests/test_search.py` (add search tests)

- [ ] **Step 1: Write failing tests for search**

Append to `tests/test_search.py`:

```python
from search import build_obsidian_url, format_result_line


def test_build_obsidian_url_strips_extension():
    url = build_obsidian_url("concepts/neural-networks.md")
    assert url == "obsidian://open?vault=wiki&file=concepts/neural-networks"


def test_build_obsidian_url_nested_path():
    url = build_obsidian_url("sources/vizuara-visual-ai-book.md")
    assert url == "obsidian://open?vault=wiki&file=sources/vizuara-visual-ai-book"


def test_format_result_line_structure():
    line = format_result_line(0.87, "Neural Networks", "Neurons, backprop, training", "concepts/nn.md")
    assert "0.87" in line
    assert "Neural Networks" in line
    assert "Neurons" in line
    # path must be tab-separated at end (for fzf --with-nth parsing)
    assert line.endswith("\tconcepts/nn.md")
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_search.py::test_build_obsidian_url_strips_extension -v
```

Expected: `ImportError: cannot import name 'build_obsidian_url'`

- [ ] **Step 3: Add helper functions and search() to search.py**

Add after `build_index`:

```python
def build_obsidian_url(rel_path: str) -> str:
    """Build obsidian:// URL from a relative wiki path."""
    file_arg = rel_path.replace(".md", "")
    return f"obsidian://open?vault={VAULT_NAME}&file={file_arg}"


def format_result_line(score: float, title: str, snippet: str, path: str) -> str:
    """Format one fzf result line. Path is tab-separated at end for parsing."""
    display = f"{score:.2f}  {title}  |  {snippet}"
    return f"{display}\t{path}"


def search() -> None:
    """Interactive semantic search: embed query, rank pages, select with fzf, open in Obsidian."""
    # Check fzf
    if subprocess.run(["which", "fzf"], capture_output=True).returncode != 0:
        print("fzf not found. Install with: brew install fzf")
        sys.exit(1)

    # Auto-build index if missing
    if not INDEX_PATH.exists():
        print("Index not found. Building now...")
        build_index()

    data = np.load(INDEX_PATH, allow_pickle=True)
    embeddings = data["embeddings"]
    paths = data["paths"].tolist()
    titles = data["titles"].tolist()
    snippets = data["snippets"].tolist()

    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(MODEL_NAME)

    query = input("Query: ").strip()
    if not query:
        return

    query_emb = model.encode([query], device="mps")[0]
    top_indices = rank_by_similarity(embeddings, query_emb, top_k=TOP_K)

    lines = [
        format_result_line(
            float((embeddings[i] @ query_emb) / (
                np.linalg.norm(embeddings[i]) * np.linalg.norm(query_emb) + 1e-8
            )),
            titles[i],
            snippets[i],
            paths[i],
        )
        for i in top_indices
    ]

    result = subprocess.run(
        ["fzf", "--with-nth=1", "--delimiter=\t", "--height=50%", "--reverse", "--ansi"],
        input="\n".join(lines).encode(),
        capture_output=True,
    )

    if result.returncode != 0:
        return  # user cancelled (Esc)

    selected = result.stdout.decode().strip()
    rel_path = selected.split("\t")[-1]
    url = build_obsidian_url(rel_path)
    subprocess.run(["open", url])
```

- [ ] **Step 4: Run all tests**

```bash
uv run pytest tests/test_search.py -v
```

Expected: all 13 tests PASS

- [ ] **Step 5: Commit**

```bash
git add search.py tests/test_search.py
git commit -m "feat: add interactive search with fzf and Obsidian open"
```

---

### Task 6: CLI Entry Point + Smoke Test

**Files:**
- Modify: `search.py` (add `main`)

- [ ] **Step 1: Add main() to search.py**

Add at the bottom of `search.py`:

```python
def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Semantic search for the wiki")
    parser.add_argument(
        "command",
        nargs="?",
        default="search",
        choices=["index", "search"],
        help="'index' to build/rebuild the index, 'search' (default) to search",
    )
    args = parser.parse_args()

    if args.command == "index":
        build_index()
    else:
        search()


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Smoke test the index command**

```bash
uv run search.py index
```

Expected output (first run downloads model ~80MB):
```
Indexing N pages...
Batches: 100%|████████| ...
Done. N pages indexed to /Users/samit/personal/wiki/search_index.npz
```

- [ ] **Step 3: Verify index file exists**

```bash
python3 -c "import numpy as np; d = np.load('search_index.npz', allow_pickle=True); print(f'{len(d[\"paths\"])} pages indexed')"
```

Expected: `14 pages indexed` (or however many .md files exist)

- [ ] **Step 4: Run full test suite**

```bash
uv run pytest tests/ -v
```

Expected: all 13 tests PASS

- [ ] **Step 5: Final commit**

```bash
git add search.py
git commit -m "feat: add CLI entry point - wiki semantic search complete"
```

---

## Self-Review

**Spec coverage:**
- [x] Walk `.md` files skipping `raw/` - Task 4
- [x] Extract title from frontmatter, fallback to filename - Task 2
- [x] Truncate text - Task 2 (`[:4000]`)
- [x] Embed with `all-MiniLM-L6-v2`, MPS backend - Task 4
- [x] Save `search_index.npz` with embeddings/paths/titles/snippets - Task 4
- [x] Cosine similarity ranking, top 20 - Task 3
- [x] fzf interactive selector - Task 5
- [x] Open in Obsidian via `obsidian://` URL - Task 5
- [x] Auto-build index if missing - Task 5
- [x] fzf not found error - Task 5
- [x] `index` and `search` subcommands - Task 6

**Placeholder scan:** None found.

**Type consistency:** `extract_text` returns `(str, str, str)` throughout. `rank_by_similarity` takes `np.ndarray` and returns `np.ndarray` throughout. `build_obsidian_url` and `format_result_line` signatures consistent between definition and use.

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

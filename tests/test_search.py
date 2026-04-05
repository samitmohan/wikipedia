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

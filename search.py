from pathlib import Path
import subprocess
import sys
import numpy as np
from sentence_transformers import SentenceTransformer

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


def rank_by_similarity(
    embeddings: np.ndarray, query: np.ndarray, top_k: int = TOP_K
) -> np.ndarray:
    """Return indices of top_k pages sorted by cosine similarity to query."""
    norms = np.linalg.norm(embeddings, axis=1) * np.linalg.norm(query)
    scores = (embeddings @ query) / (norms + 1e-8)
    top_k = min(top_k, len(embeddings))
    return np.argsort(scores)[::-1][:top_k]


def build_index() -> None:
    """Embed all wiki markdown pages and save to search_index.npz."""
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

from pathlib import Path
from urllib.parse import quote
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
    EXCLUDED_DIRS = {"raw", "docs", ".venv", ".git", ".pytest_cache", "node_modules"}
    md_files = sorted(
        p for p in WIKI_ROOT.rglob("*.md")
        if not EXCLUDED_DIRS.intersection(p.parts)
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
    embeddings = model.encode(texts, show_progress_bar=True, device=None)

    np.savez(
        INDEX_PATH,
        embeddings=embeddings.astype(np.float32),
        paths=np.array(paths),
        titles=np.array(titles),
        snippets=np.array(snippets),
    )
    print(f"Done. {len(texts)} pages indexed to {INDEX_PATH}")


def build_obsidian_url(rel_path: str) -> str:
    """Build obsidian:// URL from a relative wiki path."""
    file_arg = quote(str(Path(rel_path).with_suffix("")), safe="/")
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

    model = SentenceTransformer(MODEL_NAME)

    query = input("Query: ").strip()
    if not query:
        return

    query_emb = model.encode([query], device=None)[0]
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

"""
Wiki CLI - semantic search + LLM Q&A over your personal wiki.

Usage:
  uv run search.py          # interactive chat
  uv run search.py index    # rebuild the search index

LLM backend (auto-detected):
  - Claude (claude-opus-4-6)  if ANTHROPIC_API_KEY is set
  - Ollama (llama3 by default) otherwise - requires `ollama serve`

Env vars:
  ANTHROPIC_API_KEY   - Anthropic API key (enables Claude backend)
  OLLAMA_MODEL        - Ollama model name (default: llama3)
  OLLAMA_HOST         - Ollama base URL (default: http://localhost:11434)
"""
from pathlib import Path
from urllib.parse import quote
import os
import numpy as np
from sentence_transformers import SentenceTransformer

# ─── Config ─────────────────────────────────────────────────────────────────

VAULT_NAME = "wiki"
WIKI_ROOT = Path(__file__).parent
INDEX_PATH = WIKI_ROOT / "search_index.npz"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K_RETRIEVE = 20
TOP_K_FOR_LLM = 8
MAX_PAGE_CHARS = 6000
CLAUDE_MODEL = "claude-opus-4-6"

EXCLUDED_DIRS = {
    "raw", "docs", ".venv", ".git", ".pytest_cache", "node_modules", "graphify-out"
}

# LLM backend: Claude if ANTHROPIC_API_KEY is set, otherwise Ollama
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3")
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
BACKEND: str = "claude" if ANTHROPIC_API_KEY else "ollama"

SYSTEM_PROMPT = """You are a personal research assistant for a second-brain wiki.

Answer questions using ONLY the provided wiki pages. Rules:
- Synthesize across pages when the answer spans multiple topics
- Cite pages using [[Page Title]] notation
- If the answer isn't in the provided pages, say "Not in wiki"
- No filler phrases - be direct and information-dense"""


# ─── Core library ────────────────────────────────────────────────────────────

def extract_text(path: Path) -> tuple[str, str, str]:
    """Parse a markdown file. Returns (title, full_text, snippet)."""
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()

    title = path.stem
    body_lines: list[str] = []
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
        body_lines = lines

    body = "\n".join(body_lines).strip()
    snippet = body[:150].replace("\n", " ").strip()
    full_text = f"# {title}\n\n{body}"
    return title, full_text, snippet


def rank_by_similarity(
    embeddings: np.ndarray, query: np.ndarray, top_k: int = TOP_K_RETRIEVE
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
        texts.append(text[:2000])  # embed model caps at ~256 tokens anyway

    print(f"Indexing {len(texts)} pages...")
    model = SentenceTransformer(EMBED_MODEL_NAME)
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
    """Build obsidian:// deep-link from a relative wiki path."""
    file_arg = quote(str(Path(rel_path).with_suffix("")), safe="/")
    return f"obsidian://open?vault={VAULT_NAME}&file={file_arg}"


# ─── LLM streaming (CLI / synchronous) ──────────────────────────────────────

def _stream_claude(system: str, messages: list[dict]) -> str:
    import anthropic
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    full = ""
    with client.messages.stream(
        model=CLAUDE_MODEL,
        max_tokens=2048,
        system=system,
        messages=messages,
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
            full += text
    return full


def _stream_ollama(system: str, messages: list[dict]) -> str:
    import ollama
    client = ollama.Client(host=OLLAMA_HOST)
    ollama_msgs = [{"role": "system", "content": system}] + messages
    full = ""
    for chunk in client.chat(model=OLLAMA_MODEL, messages=ollama_msgs, stream=True):
        text = chunk["message"]["content"]
        print(text, end="", flush=True)
        full += text
    return full


def stream_llm(system: str, messages: list[dict]) -> str:
    """Stream LLM to stdout, return full response. Uses BACKEND constant."""
    if BACKEND == "claude":
        return _stream_claude(system, messages)
    return _stream_ollama(system, messages)


# ─── CLI ─────────────────────────────────────────────────────────────────────

def search() -> None:
    """Interactive chat over your wiki."""
    if not INDEX_PATH.exists():
        print("Index not found - building now...")
        build_index()

    data = np.load(INDEX_PATH, allow_pickle=True)
    embeddings = data["embeddings"]
    paths = data["paths"].tolist()

    embed_model = SentenceTransformer(EMBED_MODEL_NAME)
    conversation: list[dict] = []

    backend_label = f"Claude ({CLAUDE_MODEL})" if BACKEND == "claude" else f"Ollama ({OLLAMA_MODEL})"
    print(f"\nWiki Chat [{backend_label}]")
    print("Commands: 'exit' to quit, 'clear' to reset conversation\n")

    while True:
        try:
            query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not query:
            continue
        if query.lower() in {"exit", "quit"}:
            break
        if query.lower() == "clear":
            conversation.clear()
            print("Conversation cleared.\n")
            continue

        query_emb = embed_model.encode([query], device=None)[0]
        top_indices = rank_by_similarity(embeddings, query_emb, top_k=TOP_K_RETRIEVE)

        context_parts = []
        source_titles = []
        for i in top_indices:
            p = WIKI_ROOT / paths[i]
            if not p.exists():
                continue
            title, full_text, _ = extract_text(p)
            context_parts.append(f"=== [[{title}]] ===\n{full_text[:MAX_PAGE_CHARS]}")
            source_titles.append(title)
            if len(context_parts) >= TOP_K_FOR_LLM:
                break

        context = "\n\n".join(context_parts)
        user_content = f"{query}\n\n<wiki_pages>\n{context}\n</wiki_pages>"
        conversation.append({"role": "user", "content": user_content})

        print()
        try:
            full_response = stream_llm(SYSTEM_PROMPT, conversation)
        except Exception as e:
            print(f"\nLLM error: {e}")
            conversation.pop()
            continue

        print(f"\n\nSources: {', '.join(source_titles[:5])}\n")
        conversation.append({"role": "assistant", "content": full_response})


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Wiki semantic search CLI")
    parser.add_argument(
        "command",
        nargs="?",
        default="search",
        choices=["index", "search"],
        help="'index' to build/rebuild the index, 'search' to chat (default)",
    )
    args = parser.parse_args()

    if args.command == "index":
        build_index()
    else:
        search()


if __name__ == "__main__":
    main()

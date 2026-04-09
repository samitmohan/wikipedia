"""
Wiki web interface - semantic search + LLM Q&A over your personal wiki.

Run:  uv run app.py
      uv run uvicorn app:app --reload  (dev mode)

LLM backend (auto-detected, same logic as search.py):
  - Claude (claude-opus-4-6)  if ANTHROPIC_API_KEY is set
  - Ollama (llama3 by default) otherwise - requires `ollama serve`
"""
from contextlib import asynccontextmanager
import asyncio
import json

import numpy as np
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse

from search import (
    ANTHROPIC_API_KEY, BACKEND, CLAUDE_MODEL,
    EMBED_MODEL_NAME, INDEX_PATH, MAX_PAGE_CHARS, OLLAMA_HOST, OLLAMA_MODEL,
    SYSTEM_PROMPT, TOP_K_FOR_LLM, TOP_K_RETRIEVE, VAULT_NAME, WIKI_ROOT,
    build_index, build_obsidian_url, extract_text, rank_by_similarity,
)

# ─── Globals loaded once at startup ────────────────────────────────────────

_index: dict | None = None
_embed_model = None
_claude_client = None   # set when BACKEND == "claude"
_ollama_client = None   # set when BACKEND == "ollama"


def _load_all() -> None:
    global _index, _embed_model, _claude_client, _ollama_client
    from sentence_transformers import SentenceTransformer

    if not INDEX_PATH.exists():
        print("No index found - building now (this takes ~30s first time)...")
        build_index()

    data = np.load(INDEX_PATH, allow_pickle=True)
    _index = {
        "embeddings": data["embeddings"],
        "paths": data["paths"].tolist(),
        "titles": data["titles"].tolist(),
        "snippets": data["snippets"].tolist(),
    }
    _embed_model = SentenceTransformer(EMBED_MODEL_NAME)

    if BACKEND == "claude":
        import anthropic
        _claude_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        print(f"Loaded {len(_index['paths'])} pages. Backend: Claude ({CLAUDE_MODEL})")
    else:
        import ollama
        _ollama_client = ollama.Client(host=OLLAMA_HOST)
        print(f"Loaded {len(_index['paths'])} pages. Backend: Ollama ({OLLAMA_MODEL})")


@asynccontextmanager
async def lifespan(_: FastAPI):
    _load_all()
    yield


app = FastAPI(lifespan=lifespan)


# ─── Helpers ────────────────────────────────────────────────────────────────

def _retrieve(query: str, n: int) -> list[dict]:
    """Embed query and return top-n pages as dicts."""
    query_emb = _embed_model.encode([query], device=None)[0]
    top_indices = rank_by_similarity(_index["embeddings"], query_emb, top_k=TOP_K_RETRIEVE)
    results = []
    for i in top_indices:
        rel_path = _index["paths"][i]
        p = WIKI_ROOT / rel_path
        if not p.exists():
            continue
        title, _, snippet = extract_text(p)
        results.append({
            "title": title,
            "snippet": snippet,
            "path": rel_path,
            "url": build_obsidian_url(rel_path),
            "dir": rel_path.split("/")[0],
        })
        if len(results) >= n:
            break
    return results


# ─── Routes ─────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
def index_page():
    return HTML


@app.get("/info")
def info():
    backend_label = f"Claude ({CLAUDE_MODEL})" if BACKEND == "claude" else f"Ollama ({OLLAMA_MODEL})"
    return {"pages": len(_index["paths"]), "vault": VAULT_NAME, "backend": backend_label}


@app.post("/search")
async def search(request: Request):
    body = await request.json()
    query = body.get("query", "").strip()
    if not query:
        return []
    return _retrieve(query, n=12)


async def _stream_llm(user_content: str):
    """Async generator yielding text chunks from whichever backend is active."""
    if BACKEND == "claude":
        with _claude_client.messages.stream(
            model=CLAUDE_MODEL,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_content}],
        ) as stream:
            for text in stream.text_stream:
                yield text
    else:
        # Ollama is synchronous; run it in a thread and relay chunks via a queue.
        loop = asyncio.get_running_loop()
        queue: asyncio.Queue[str | None] = asyncio.Queue()

        def _run():
            try:
                msgs = [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_content},
                ]
                for chunk in _ollama_client.chat(
                    model=OLLAMA_MODEL, messages=msgs, stream=True
                ):
                    text = chunk["message"]["content"]
                    if text:
                        loop.call_soon_threadsafe(queue.put_nowait, text)
            finally:
                loop.call_soon_threadsafe(queue.put_nowait, None)

        task = loop.run_in_executor(None, _run)
        while True:
            item = await queue.get()
            if item is None:
                break
            yield item
        await task


@app.post("/ask")
async def ask(request: Request):
    body = await request.json()
    query = body.get("query", "").strip()
    if not query:
        return []

    query_emb = _embed_model.encode([query], device=None)[0]
    top_indices = rank_by_similarity(_index["embeddings"], query_emb, top_k=TOP_K_RETRIEVE)

    context_parts = []
    sources = []
    for i in top_indices:
        rel_path = _index["paths"][i]
        p = WIKI_ROOT / rel_path
        if not p.exists():
            continue
        title, full_text, snippet = extract_text(p)
        context_parts.append(f"=== [[{title}]] ===\n{full_text[:MAX_PAGE_CHARS]}")
        sources.append({
            "title": title,
            "snippet": snippet,
            "path": rel_path,
            "url": build_obsidian_url(rel_path),
            "dir": rel_path.split("/")[0],
        })
        if len(sources) >= TOP_K_FOR_LLM:
            break

    context = "\n\n".join(context_parts)
    user_content = f"{query}\n\n<wiki_pages>\n{context}\n</wiki_pages>"

    async def generate():
        yield f"data: {json.dumps({'type': 'sources', 'sources': sources})}\n\n"
        async for text in _stream_llm(user_content):
            yield f"data: {json.dumps({'type': 'text', 'text': text})}\n\n"
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


# ─── HTML ────────────────────────────────────────────────────────────────────

HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Wiki</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    :root {
      --bg:        #0f0f0f;
      --surface:   #181818;
      --surface2:  #202020;
      --border:    #2c2c2c;
      --text:      #e4e4e4;
      --muted:     #5a5a5a;
      --muted2:    #888;
      --accent:    #6366f1;
      --accent-lo: rgba(99,102,241,.12);
      --link:      #60a5fa;
      --code-bg:   #1a1a30;
    }

    body {
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
      font-size: 15px;
      line-height: 1.6;
      min-height: 100vh;
    }

    /* ── Header ── */
    header {
      position: sticky; top: 0; z-index: 10;
      background: var(--bg);
      border-bottom: 1px solid var(--border);
      padding: 12px 24px;
      display: flex; align-items: center; gap: 14px;
    }
    .logo { font-weight: 700; font-size: 16px; letter-spacing: -.3px; }
    .page-count { color: var(--muted2); font-size: 12px; }
    .backend-label {
      margin-left: auto; color: var(--muted); font-size: 11px;
      font-family: "SF Mono", Menlo, monospace;
    }

    /* ── Main ── */
    main { max-width: 740px; margin: 0 auto; padding: 36px 20px 100px; }

    /* ── Search row ── */
    .search-row { display: flex; gap: 8px; }

    input[type="text"] {
      flex: 1;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      color: var(--text);
      font-size: 15px;
      padding: 11px 16px;
      outline: none;
      transition: border-color .15s, box-shadow .15s;
    }
    input:focus {
      border-color: var(--accent);
      box-shadow: 0 0 0 3px var(--accent-lo);
    }
    input::placeholder { color: var(--muted); }

    .pills {
      display: flex;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      overflow: hidden;
    }
    .pill {
      background: none; border: none;
      color: var(--muted2); cursor: pointer;
      font-size: 13px; font-weight: 500;
      padding: 0 18px;
      transition: all .15s;
    }
    .pill.on { background: var(--accent); color: #fff; }

    /* ── Hint ── */
    .hint {
      color: var(--muted); font-size: 12px;
      text-align: center; margin-top: 10px;
    }
    kbd {
      background: var(--surface2); border: 1px solid var(--border);
      border-radius: 4px; font-size: 11px; padding: 1px 5px;
    }

    /* ── Cards ── */
    #out { margin-top: 24px; }
    .cards { display: flex; flex-direction: column; gap: 10px; }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 18px;
      transition: border-color .1s, background .1s;
    }
    .card:hover { background: var(--surface2); border-color: #383838; }

    .card-head { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; margin-bottom: 5px; }
    .card-title { font-size: 14px; font-weight: 600; }
    .card-title a { color: var(--link); text-decoration: none; }
    .card-title a:hover { text-decoration: underline; }
    .card-dir { color: var(--muted); font-size: 11px; font-family: monospace; }
    .card-snippet { color: var(--muted2); font-size: 13px; line-height: 1.5; }

    /* ── Answer ── */
    .answer-box {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 20px 22px;
      margin-bottom: 20px;
    }
    .section-label {
      color: var(--muted); font-size: 10px; font-weight: 700;
      letter-spacing: .08em; text-transform: uppercase;
      margin-bottom: 12px;
    }
    .answer-body { font-size: 14px; line-height: 1.75; }
    .answer-body p { margin-bottom: 10px; }
    .answer-body p:last-child { margin-bottom: 0; }
    .answer-body strong { font-weight: 600; color: #eee; }
    .answer-body em { font-style: italic; }
    .answer-body code {
      background: var(--code-bg); border-radius: 4px;
      font-family: "SF Mono", Menlo, monospace;
      font-size: 12px; padding: 1px 5px;
    }
    .wikilink {
      color: var(--accent); font-style: normal;
      border-bottom: 1px dashed var(--accent);
      padding-bottom: 1px;
    }

    /* blinking cursor while streaming */
    .streaming::after {
      content: "▋";
      color: var(--accent);
      animation: blink .7s step-end infinite;
    }
    @keyframes blink { 0%,100% { opacity:1; } 50% { opacity:0; } }

    /* ── States ── */
    .empty { color: var(--muted2); font-size: 14px; text-align: center; padding: 48px 0; }
    .thinking { color: var(--muted2); font-size: 13px; }
  </style>
</head>
<body>

<header>
  <span class="logo">Wiki</span>
  <span class="page-count" id="page-count"></span>
  <span class="backend-label" id="backend-label"></span>
</header>

<main>
  <div class="search-row">
    <input type="text" id="q" placeholder="Search your wiki…" autocomplete="off" spellcheck="false">
    <div class="pills">
      <button class="pill on" id="pill-s" onclick="setMode('search')">Search</button>
      <button class="pill"    id="pill-a" onclick="setMode('ask')">Ask</button>
    </div>
  </div>
  <div class="hint">
    <kbd>Enter</kbd> to run &nbsp;·&nbsp;
    <kbd>Tab</kbd> to switch mode &nbsp;·&nbsp;
    <kbd>/</kbd> to focus &nbsp;·&nbsp;
    <kbd>Esc</kbd> to clear
  </div>
  <div id="out"></div>
</main>

<script>
// ── State ──────────────────────────────────────────────────────────────────
let mode = 'search';
const q   = document.getElementById('q');
const out = document.getElementById('out');

// ── Mode ───────────────────────────────────────────────────────────────────
function setMode(m) {
  mode = m;
  document.getElementById('pill-s').classList.toggle('on', m === 'search');
  document.getElementById('pill-a').classList.toggle('on', m === 'ask');
  q.placeholder = m === 'search' ? 'Search your wiki…' : 'Ask a question…';
  q.focus();
}

// ── Keyboard ───────────────────────────────────────────────────────────────
document.addEventListener('keydown', e => {
  if (e.key === '/' && document.activeElement !== q) { e.preventDefault(); q.focus(); }
});
q.addEventListener('keydown', e => {
  if (e.key === 'Enter')  { e.preventDefault(); run(); }
  if (e.key === 'Tab')    { e.preventDefault(); setMode(mode === 'search' ? 'ask' : 'search'); }
  if (e.key === 'Escape') { q.value = ''; out.innerHTML = ''; }
});

// ── Entry ──────────────────────────────────────────────────────────────────
async function run() {
  const query = q.value.trim();
  if (!query) return;
  mode === 'search' ? await doSearch(query) : await doAsk(query);
}

// ── Search ─────────────────────────────────────────────────────────────────
async function doSearch(query) {
  out.innerHTML = '<div class="thinking">Searching…</div>';
  const data = await post('/search', {query});
  if (!data.length) { out.innerHTML = '<div class="empty">No results.</div>'; return; }
  out.innerHTML = `<div class="cards">${data.map(card).join('')}</div>`;
}

// ── Ask ────────────────────────────────────────────────────────────────────
async function doAsk(query) {
  out.innerHTML = `
    <div class="answer-box">
      <div class="section-label">Answer</div>
      <div class="answer-body streaming" id="ans"></div>
    </div>
    <div id="srcs"></div>`;

  const ansEl  = document.getElementById('ans');
  const srcsEl = document.getElementById('srcs');
  let raw = '';

  const resp = await fetch('/ask', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({query}),
  });

  const reader = resp.body.getReader();
  const dec = new TextDecoder();
  let buf = '';

  while (true) {
    const {done, value} = await reader.read();
    if (done) break;
    buf += dec.decode(value, {stream: true});

    const chunks = buf.split('\\n\\n');
    buf = chunks.pop();

    for (const chunk of chunks) {
      if (!chunk.startsWith('data: ')) continue;
      const ev = JSON.parse(chunk.slice(6));
      if (ev.type === 'sources') {
        srcsEl.innerHTML = `<div class="section-label" style="margin-top:8px">Sources</div><div class="cards">${ev.sources.map(card).join('')}</div>`;
      } else if (ev.type === 'text') {
        raw += ev.text;
        ansEl.innerHTML = md(raw);
      } else if (ev.type === 'done') {
        ansEl.classList.remove('streaming');
      }
    }
  }
}

// ── Markdown (minimal) ─────────────────────────────────────────────────────
function md(text) {
  return text
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
    .replace(/\\[\\[([^\\]]+)\\]\\]/g, '<span class="wikilink">$1</span>')
    .replace(/\\*\\*(.+?)\\*\\*/g, '<strong>$1</strong>')
    .replace(/\\*(.+?)\\*/g, '<em>$1</em>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .split(/\\n\\n+/).map(p => `<p>${p.replace(/\\n/g,'<br>')}</p>`).join('');
}

// ── Card ───────────────────────────────────────────────────────────────────
function card(item) {
  return `<div class="card">
    <div class="card-head">
      <div class="card-title"><a href="${item.url}">${item.title}</a></div>
      <div class="card-dir">${item.dir}/</div>
    </div>
    <div class="card-snippet">${item.snippet || ''}</div>
  </div>`;
}

// ── Util ───────────────────────────────────────────────────────────────────
async function post(url, body) {
  const r = await fetch(url, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(body),
  });
  return r.json();
}

// ── Init ───────────────────────────────────────────────────────────────────
fetch('/info').then(r => r.json()).then(d => {
  document.getElementById('page-count').textContent = `${d.pages} pages`;
  document.getElementById('backend-label').textContent = d.backend;
});
</script>
</body>
</html>"""


# ─── Entry point ─────────────────────────────────────────────────────────────

def main():
    import argparse
    import uvicorn
    parser = argparse.ArgumentParser(description="Wiki web server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--reload", action="store_true", help="Auto-reload on code changes")
    args = parser.parse_args()
    uvicorn.run("app:app", host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()

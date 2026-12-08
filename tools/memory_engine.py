"""Shared library for the automated context memory engine.

Schema, project-root resolution, embedding, and query logic used by the
PreCompact (memory_compact.py) and UserPromptSubmit (memory_recall.py) hooks.
Never raises on missing optional dependencies (sqlite-vec, fastembed) -
callers get a `degraded` flag and fall back to FTS5 keyword search instead.
"""

import hashlib
import json
import os
import re
import sqlite3
import struct
import time
from datetime import datetime, timezone
from pathlib import Path

EMBED_DIM = 384
DEFAULT_EMBED_MODEL = "bge-small-en-v1.5"
SCHEMA_VERSION = "1"

ROOT_MARKERS = ("CLAUDE.md", "GEMINI.md", "ARCHITECTURE.md")

# Claude Code hook_event_name values this engine knows how to normalize.
CLAUDE_EVENTS = ("PreCompact", "SessionStart", "UserPromptSubmit")


def get_memory_dir(root: str) -> Path:
    """Resolve the storage directory for context memory database and logs.
    Defaults to unified global user directory ~/.agents/prompt_base_memory/
    {project_name}-{project_hash} to avoid polluting the project repository.
    Falls back to local project-root/.ai-memory if PB_LOCAL_MEMORY env var is set to '1'."""
    if os.environ.get("PB_LOCAL_MEMORY") == "1":
        return Path(root) / ".ai-memory"

    abs_root = str(Path(root).resolve())
    project_hash = hashlib.sha256(abs_root.encode("utf-8")).hexdigest()[:16]
    folder_name = f"{Path(abs_root).name}-{project_hash}"

    base_dir = os.environ.get("PB_GLOBAL_MEMORY_DIR")
    if base_dir:
        return Path(base_dir).resolve() / folder_name

    agents_base = Path("~/.agents/prompt_base_memory").expanduser()
    agents_base.mkdir(parents=True, exist_ok=True)
    return agents_base / folder_name

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{20,}"),                     # OpenAI/Anthropic-style keys
    re.compile(r"AKIA[0-9A-Z]{16}"),                         # AWS access key id
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),               # GitHub tokens
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),       # PEM private keys
    re.compile(r"(?i)\b(api[_-]?key|secret|token|password)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-/+=]{12,}"),
]

_VEC_AVAILABLE = None  # tri-state cache: None untested, True/False result
_EMBED_BACKEND = None  # cached fastembed model, or False if unavailable
_COLD_LOAD_MS = None  # wall-clock ms of the first fastembed import+construct in this process


# ---- secret scrubbing ----

def contains_secret(text: str) -> bool:
    return any(pattern.search(text) for pattern in SECRET_PATTERNS)


# ---- path resolution ----

def resolve_project_root(cwd: str) -> str:
    """PB_MEMORY_ROOT override -> upward walk for .git -> upward walk for a
    root marker file -> logged fallback to cwd."""
    override = os.environ.get("PB_MEMORY_ROOT")
    if override:
        return str(Path(override).resolve())

    current = Path(cwd).resolve()
    candidates = [current, *current.parents]

    for candidate in candidates:
        if (candidate / ".git").exists():
            return str(candidate)

    for candidate in candidates:
        if any((candidate / marker).exists() for marker in ROOT_MARKERS):
            return str(candidate)

    root = str(current)
    _log(root, f"resolve_project_root: no .git or root marker found above {cwd}, falling back to cwd")
    return root


def memory_db_path(root: str) -> str:
    return str(get_memory_dir(root) / "memory.db")


def adr_dir(root: str) -> str:
    return str(Path(root) / "docs" / "ai" / "adr")


def archive_dir(root: str) -> str:
    return str(Path(root) / "docs" / "ai" / "archive")


# ---- host adapter (REQ-009) ----

def _empty_payload():
    return {
        "host": "unknown",
        "event": None,
        "cwd": None,
        "session_id": None,
        "transcript_path": None,
        "prompt": None,
    }


def _extract_last_user_prompt(transcript_path: str) -> str | None:
    try:
        path = Path(transcript_path)
        if not path.is_file():
            return None
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        for line in reversed(lines):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):
                    if obj.get("type") == "USER_INPUT" and obj.get("content"):
                        return str(obj["content"])
                    if obj.get("source") == "USER_EXPLICIT" and obj.get("content"):
                        return str(obj["content"])
            except json.JSONDecodeError:
                continue
    except Exception:
        return None
    return None


def normalize_payload(raw: dict) -> dict:
    """Normalize host-specific hook stdin JSON into the internal payload
    {host, event, cwd, session_id, transcript_path, prompt}. Missing/unknown
    fields become None; never raises. Supports both Claude Code and Gemini/Antigravity."""
    if not isinstance(raw, dict):
        return _empty_payload()

    event = raw.get("hook_event_name")
    if event in CLAUDE_EVENTS:
        host = "claude"
    elif any(k in raw for k in ("workspacePaths", "conversationId", "invocationNum", "executionNum", "toolCall")):
        host = "gemini"
        if "invocationNum" in raw:
            event = "PreInvocation"
        elif "executionNum" in raw or "terminationReason" in raw:
            event = "Stop"
        elif "toolCall" in raw:
            event = "PreToolUse"
        else:
            event = "PostInvocation"
    else:
        host = "unknown"
        event = None

    cwd = None
    if host == "gemini":
        workspaces = raw.get("workspacePaths") or []
        cwd = workspaces[0] if workspaces else raw.get("cwd")
    else:
        cwd = raw.get("cwd")

    session_id = raw.get("session_id") or raw.get("conversationId")
    transcript_path = raw.get("transcript_path") or raw.get("transcriptPath")
    prompt = raw.get("prompt")
    if not prompt and transcript_path and host == "gemini":
        prompt = _extract_last_user_prompt(transcript_path)

    return {
        "host": host,
        "event": event,
        "cwd": cwd,
        "session_id": session_id,
        "transcript_path": transcript_path,
        "prompt": prompt,
    }


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _log(root: str, message: str) -> None:
    try:
        mem_dir = get_memory_dir(root)
        mem_dir.mkdir(parents=True, exist_ok=True)
        with open(mem_dir / "engine.log", "a", encoding="utf-8") as f:
            f.write(f"{_now_iso()} {message}\n")
    except OSError:
        pass  # logging must never raise


# ---- sqlite-vec extension loading ----

def _load_vec_extension(conn: sqlite3.Connection) -> bool:
    global _VEC_AVAILABLE
    if _VEC_AVAILABLE is False:
        return False
    try:
        conn.execute("SELECT vec_version()")
        _VEC_AVAILABLE = True
        return True
    except sqlite3.OperationalError:
        pass
    try:
        import sqlite_vec  # type: ignore

        conn.enable_load_extension(True)
        sqlite_vec.load(conn)
        conn.enable_load_extension(False)
        _VEC_AVAILABLE = True
        return True
    except Exception:
        _VEC_AVAILABLE = False
        return False


def _serialize_vec(vector) -> bytes:
    try:
        import sqlite_vec  # type: ignore

        return sqlite_vec.serialize_float32(vector)
    except Exception:
        return struct.pack(f"{len(vector)}f", *vector)


# ---- schema ----

def connect(root: str) -> sqlite3.Connection:
    mem_dir = get_memory_dir(root)
    mem_dir.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(mem_dir / "memory.db"))
    conn.row_factory = sqlite3.Row
    _load_vec_extension(conn)
    return conn


def init_db(root: str) -> sqlite3.Connection:
    conn = connect(root)
    conn.execute("CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS memory (
            id          INTEGER PRIMARY KEY,
            kind        TEXT NOT NULL,
            title       TEXT,
            body        TEXT NOT NULL,
            source_path TEXT,
            content_sha TEXT NOT NULL UNIQUE,
            created_at  TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE VIRTUAL TABLE IF NOT EXISTS memory_fts USING fts5(
            body, content='memory', content_rowid='id'
        )
        """
    )
    if _load_vec_extension(conn):
        conn.execute(
            f"CREATE VIRTUAL TABLE IF NOT EXISTS memory_vec USING vec0(embedding FLOAT[{EMBED_DIM}])"
        )
    _set_meta_if_absent(conn, "schema", SCHEMA_VERSION)
    conn.commit()
    return conn


# ---- meta table helpers ----

def get_meta(conn: sqlite3.Connection, key: str, default=None):
    row = conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
    return row["value"] if row is not None else default


def set_meta(conn: sqlite3.Connection, key: str, value) -> None:
    conn.execute(
        "INSERT INTO meta (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, str(value)),
    )
    conn.commit()


def _set_meta_if_absent(conn: sqlite3.Connection, key: str, value) -> None:
    if get_meta(conn, key) is None:
        conn.execute("INSERT INTO meta (key, value) VALUES (?, ?)", (key, str(value)))


def get_embed_load_ms(conn: sqlite3.Connection):
    value = get_meta(conn, "embed_load_ms")
    return float(value) if value is not None else None


def set_embed_load_ms(conn: sqlite3.Connection, ms: float) -> None:
    set_meta(conn, "embed_load_ms", ms)


# ---- embedding ----

def _get_fastembed_model():
    """Construct (and cache) the local fastembed backend. Only the first
    call in a process pays the import+model-load cost, which is timed into
    _COLD_LOAD_MS so callers (upsert(), memory_bench.py) can persist it as
    meta.embed_load_ms for the recall latency budget (REQ-008)."""
    global _EMBED_BACKEND, _COLD_LOAD_MS
    if _EMBED_BACKEND is False:
        return None
    if _EMBED_BACKEND is not None:
        return _EMBED_BACKEND
    start = time.monotonic()
    try:
        from fastembed import TextEmbedding  # type: ignore

        _EMBED_BACKEND = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        _COLD_LOAD_MS = (time.monotonic() - start) * 1000
        return _EMBED_BACKEND
    except Exception:
        _EMBED_BACKEND = False
        return None


def _embed_via_api(text: str, api: str, key: str, root: str):
    try:
        import urllib.request

        payload = json.dumps({"input": text}).encode("utf-8")
        req = urllib.request.Request(
            api,
            data=payload,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return [float(v) for v in data["embedding"]]
    except Exception as exc:
        _log(root, f"embed: API embedding failed: {exc}")
        return None


def embed(text: str, root: str = "."):
    """Return (vector, model_name, dim), or (None, None, None) if no
    embedding backend is available. Never raises."""
    api = os.environ.get("PB_EMBED_API")
    key = os.environ.get("PB_EMBED_KEY")
    if api and key:
        vector = _embed_via_api(text, api, key, root)
        if vector is not None:
            return vector, f"api:{api}", len(vector)
        return None, None, None

    model = _get_fastembed_model()
    if model is None:
        return None, None, None
    try:
        vector = [float(v) for v in next(iter(model.embed([text])))]
        return vector, DEFAULT_EMBED_MODEL, len(vector)
    except Exception as exc:
        _log(root, f"embed: fastembed inference failed: {exc}")
        return None, None, None


# ---- content hashing ----

def content_sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---- upsert / drop ----

def upsert(conn: sqlite3.Connection, root: str, kind: str, title, body: str, source_path=None, with_vectors=True):
    """Insert (kind, title, body, source_path), deduped on content_sha.
    Returns the row id, or None if the chunk was skipped (secret match).
    with_vectors=False skips embedding (keyword-only row) for latency-bound callers."""
    if contains_secret(body):
        _log(root, f"upsert: skipped chunk matching secret pattern (kind={kind}, source={source_path})")
        return None

    sha = content_sha(body)
    existing = conn.execute("SELECT id FROM memory WHERE content_sha = ?", (sha,)).fetchone()
    if existing is not None:
        return existing["id"]

    vector, model, dim = embed(body, root=root) if with_vectors else (None, None, None)
    if vector is not None:
        # PreCompact (the only caller of upsert()) is non-blocking and may
        # always pay the cold-load cost - piggyback on that to calibrate
        # this project's recall latency budget (REQ-008), so a project
        # never needs a separate manual `make memory-bench` run before
        # recall's budget check has something real to compare against.
        if _COLD_LOAD_MS is not None and get_embed_load_ms(conn) is None:
            set_embed_load_ms(conn, _COLD_LOAD_MS)

        recorded_model = get_meta(conn, "embed_model")
        recorded_dim = get_meta(conn, "embed_dim")
        if recorded_model is None:
            set_meta(conn, "embed_model", model)
            set_meta(conn, "embed_dim", dim)
        elif recorded_model != model or int(recorded_dim) != dim:
            _log(
                root,
                f"upsert: embedding model drift ({recorded_model}/{recorded_dim} recorded vs "
                f"{model}/{dim} current); skipping vector index for this row, run `make memory-rebuild`",
            )
            vector = None

    cur = conn.execute(
        "INSERT INTO memory (kind, title, body, source_path, content_sha, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (kind, title, body, source_path, sha, _now_iso()),
    )
    row_id = cur.lastrowid
    conn.execute("INSERT INTO memory_fts (rowid, body) VALUES (?, ?)", (row_id, body))
    if vector is not None and _load_vec_extension(conn):
        try:
            conn.execute(
                "INSERT INTO memory_vec (rowid, embedding) VALUES (?, ?)",
                (row_id, _serialize_vec(vector)),
            )
        except Exception as exc:
            _log(root, f"upsert: failed to write vector row {row_id}: {exc}")
    conn.commit()
    return row_id


def title_from_markdown(text: str) -> str:
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("# "):
            return line[2:].strip()
    return "untitled"


def markdown_sources(root: str):
    """(kind, absolute Path) of every git-tracked memory markdown file."""
    for kind, directory in (("adr", adr_dir(root)), ("summary", archive_dir(root))):
        for path in sorted(Path(directory).glob("*.md")):
            yield kind, path


def _indexed_sources(conn: sqlite3.Connection) -> set:
    return {r["source_path"] for r in conn.execute("SELECT source_path FROM memory WHERE source_path IS NOT NULL")}


def _source_path(root: str, path: Path) -> str:
    """Index key for a markdown file: root-relative with forward slashes on every OS."""
    return path.relative_to(root).as_posix()


def markdown_out_of_sync(conn: sqlite3.Connection, root: str) -> bool:
    """True when some docs/ai markdown file has no row in the index yet."""
    indexed = _indexed_sources(conn)
    return any(_source_path(root, path) not in indexed for _, path in markdown_sources(root))


def index_markdown(conn: sqlite3.Connection, root: str, with_vectors: bool = True) -> int:
    """Index docs/ai markdown files that have no row yet (keyed by source_path).

    Keyed by path, not content: ADRs captured by memory_compact/memory_adr are stored
    as title+decision+rationale while the file on disk has headers, so hashing the file
    text would not match the existing row and would insert a duplicate.
    Returns how many files were newly indexed."""
    indexed = _indexed_sources(conn)
    count = 0
    for kind, path in markdown_sources(root):
        source_path = _source_path(root, path)
        if source_path in indexed:
            continue
        text = path.read_text(encoding="utf-8")
        row_id = upsert(conn, root, kind, title_from_markdown(text), text, source_path, with_vectors=with_vectors)
        if row_id is not None:
            count += 1
            indexed.add(source_path)
    return count


def drop_row(conn: sqlite3.Connection, root: str, row_id: int) -> None:
    """Remove a row from memory, memory_vec, and memory_fts atomically."""
    try:
        # memory_fts reads the old text from `memory` to drop its terms: delete the index entry first.
        conn.execute("DELETE FROM memory_fts WHERE rowid = ?", (row_id,))
        conn.execute("DELETE FROM memory WHERE id = ?", (row_id,))
        if _load_vec_extension(conn):
            conn.execute("DELETE FROM memory_vec WHERE rowid = ?", (row_id,))
        conn.commit()
    except Exception as exc:
        conn.rollback()
        _log(root, f"drop_row: failed to remove row {row_id}: {exc}")


# ---- query ----

def _fts_query(conn: sqlite3.Connection, text: str, k: int):
    terms = re.findall(r"[A-Za-z0-9_]+", text)
    if not terms:
        return []
    # Quote every term: bare NOT/AND/OR/NEAR in a user prompt are FTS5 operators and
    # would raise a syntax error (recall then returned nothing).
    match_expr = " OR ".join(f'"{term}"' for term in terms)
    rows = conn.execute(
        """
        SELECT m.id, m.kind, m.title, m.body, m.source_path, bm25(memory_fts) AS score
        FROM memory_fts
        JOIN memory m ON m.id = memory_fts.rowid
        WHERE memory_fts MATCH ?
        ORDER BY score
        LIMIT ?
        """,
        (match_expr, k),
    ).fetchall()
    return [dict(r) for r in rows]


def query(conn: sqlite3.Connection, root: str, text: str, k: int = 5, budget_ms=None):
    """Cosine top-k via sqlite-vec when the embedding backend + index are
    available and match the recorded meta; FTS5 keyword search otherwise.
    Returns {"degraded": bool, "reason": str | None, "hits": [...]}.

    When `budget_ms` is given, the recorded `meta.embed_load_ms` is checked
    FIRST: if it's missing or >= budget_ms, this goes straight to FTS5 and
    never calls embed() - so a caller on a latency budget (recall) never
    pays for a model import/load it isn't allowed to afford. Pass
    budget_ms=None (the default) for unrestricted callers like PreCompact."""
    degraded = True
    reason = None
    hits = []

    within_budget = True
    if budget_ms is not None:
        load_ms = get_embed_load_ms(conn)
        if load_ms is None:
            within_budget = False
            reason = "no embed_load_ms recorded; run `make memory-setup`/`make memory-bench`"
        elif load_ms >= budget_ms:
            within_budget = False
            reason = f"embed_load_ms {load_ms} >= budget {budget_ms}"

    if within_budget and _load_vec_extension(conn):
        recorded_model = get_meta(conn, "embed_model")
        recorded_dim = get_meta(conn, "embed_dim")
        vector, model, dim = embed(text, root=root)
        if vector is None:
            reason = "embedding backend unavailable"
        elif recorded_model and (recorded_model != model or int(recorded_dim) != dim):
            reason = (
                f"embedding model drift ({recorded_model}/{recorded_dim} recorded vs "
                f"{model}/{dim} current); run `make memory-rebuild`"
            )
            _log(root, f"query: refused vector search due to drift: {reason}")
        else:
            rows = conn.execute(
                """
                SELECT m.id, m.kind, m.title, m.body, m.source_path, v.distance
                FROM memory_vec v
                JOIN memory m ON m.id = v.rowid
                WHERE v.embedding MATCH ? AND k = ?
                ORDER BY v.distance
                """,
                (_serialize_vec(vector), k),
            ).fetchall()
            hits = [dict(r) for r in rows]
            degraded = False
    elif within_budget:
        reason = "sqlite-vec unavailable"

    if degraded:
        hits = _fts_query(conn, text, k)

    return {"degraded": degraded, "reason": reason, "hits": hits}

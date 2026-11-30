# Security & Database

Sources: OWASP Cheat Sheets (Password Storage, Input Validation), Bandit / Ruff `S` rules, SQLAlchemy 2.0 docs, Alembic docs.

## 1. Secrets and Randomness

| Need | Use | Never |
|---|---|---|
| Token, reset code, API key | `secrets.token_urlsafe(32)` | `random`, `uuid1`, timestamps |
| Compare secrets / signatures | `secrets.compare_digest(a, b)` / `hmac.compare_digest` | `==` (timing leak) |
| Password storage | Argon2id via `argon2-cffi` (`PasswordHasher`); bcrypt only for legacy | MD5, SHA-*, unsalted hashes |
| Message signing | `hmac.new(key, msg, hashlib.sha256)` | Home-made schemes |
| Config secrets | Environment variables / secret manager via `pydantic-settings`; `SecretStr` fields | Literals in code, committed `.env` |

```python
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()

def verify(stored: str, password: str) -> bool:
    try:
        ok = ph.verify(stored, password)
    except VerifyMismatchError:
        return False
    if ph.check_needs_rehash(stored):
        ...  # store ph.hash(password)
    return ok
```

## 2. Dangerous Sinks (never with outside data)

| Sink | Safe alternative |
|---|---|
| `eval`, `exec`, `compile` | `ast.literal_eval`, explicit parsing, a dispatch dict |
| `pickle`, `shelve`, `marshal`, `joblib.load` on untrusted files | JSON, `msgspec`, Pydantic models |
| `yaml.load` | `yaml.safe_load` |
| `subprocess.run(cmd, shell=True)`, `os.system` | `subprocess.run(["git", "log", ref], check=True)` with a list of args |
| f-string / `+` / `%` SQL | Bound parameters (section 4) |
| `tempfile.mktemp` | `tempfile.NamedTemporaryFile`, `mkstemp`, `TemporaryDirectory` |
| `xml.etree` on untrusted XML | `defusedxml` |
| `requests.get(url, verify=False)` | Keep TLS verification on; add timeouts to every network call |

Enable Ruff `S` (Bandit port) so these are flagged automatically; justify each `# noqa: S...`.

## 3. Input, Files and Web

- Validate every external input with a schema (Pydantic) at the edge: types, lengths, ranges, enums. Reject, do not "clean".
- Path traversal: resolve and check containment before opening user-named files.

```python
def safe_path(base: Path, name: str) -> Path:
    target = (base / name).resolve()
    if not target.is_relative_to(base.resolve()):
        raise PermissionError(name)
    return target
```

- Uploads: limit size, check type by content not extension, store outside the web root with a generated name.
- Auth: check permission on every object access (object-level authorization), not only "is logged in". Deny by default.
- JWT: pin the algorithm list (`algorithms=["RS256"]`), verify `exp`, `aud`, `iss`; short-lived access tokens; never accept `alg: none`.
- CORS: list allowed origins explicitly; never `*` together with credentials.
- Rate-limit login, password reset and other expensive endpoints. Return generic auth errors (do not reveal which part was wrong).
- Dependencies: pin versions, commit the lockfile, run `pip-audit` (or `uv` + an audit tool) in CI.

## 4. SQL and SQLAlchemy 2.0

Always bound parameters:

```python
# raw SQL
await conn.execute(text("SELECT * FROM users WHERE email = :email"), {"email": email})
# ORM, 2.0 style
user = await session.scalar(select(User).where(User.email == email))
```

| Topic | Rule |
|---|---|
| Query API | 2.0 style: `select()`, `session.scalars()` / `session.execute()`; not legacy `session.query()` in new code |
| Models | `DeclarativeBase`, `Mapped[...]`, `mapped_column()` |
| Session scope | One session per request / unit of work, from a factory (`async_sessionmaker`); never a global session |
| Transactions | One use case = one transaction: `async with session.begin(): ...`; the service decides commit, the repository does not |
| N+1 | Load relations explicitly: `selectinload` (collections), `joinedload` (many-to-one); set `lazy="raise"` on relationships in async code so a missed load fails loudly |
| Async specifics | `expire_on_commit=False` on the session factory; no implicit lazy loads after `await` |
| Bulk work | `insert(Model).values([...])`, `session.execute(update(...))`; page large reads with `yield_per` |
| Pool | Set `pool_size`, `max_overflow`, `pool_pre_ping=True`; dispose the engine on shutdown |
| Constraints | Enforce uniqueness and foreign keys in the database, then handle `IntegrityError` |

## 5. Migrations (Alembic)

- Every schema change is a reviewed Alembic revision committed with the code. Never `Base.metadata.create_all()` in production.
- Review autogenerate output by hand: it misses renames, some constraint and type changes, and data migrations.
- Make migrations backward compatible with the running version (expand, deploy, migrate data, contract) for zero-downtime deploys.
- Test `upgrade` and `downgrade` on a copy of real-shaped data in CI.

## 6. Django Notes

Use the ORM or `cursor.execute(sql, params)` with params; avoid `.extra()` and `RawSQL` with formatted strings. Keep `DEBUG = False`, `SECRET_KEY` from the environment, `ALLOWED_HOSTS` set, and run `python manage.py check --deploy` before release. Avoid N+1 with `select_related` / `prefetch_related`.

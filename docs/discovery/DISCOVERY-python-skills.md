# Project Discovery Report — Python Best Practices Skill

> **Mục tiêu**: Đối chiếu các nguồn chuẩn mực về Python với skill hiện tại [skills/python-patterns](../../skills/python-patterns/SKILL.md) để nâng cấp nó lên mức production-ready (cú pháp Python 3.12+), theo đúng khuôn mẫu của [skills/golang-best-practices](../../skills/golang-best-practices/SKILL.md).
>
> **Ngày khảo sát**: 2026-11-30. Các nguồn bên ngoài đã được mở và kiểm chứng trong ngày; mục nào chưa kiểm chứng được ghi rõ.

---

## 1. TL;DR

- **Hiện trạng**: `python-patterns` có SKILL.md 61 dòng + 3 reference ngắn (33–49 dòng), chủ yếu là bảng chọn framework. Thiếu: Step 0 đọc cấu hình dự án, danh sách Footguns, typing hiện đại (vẫn dùng `Optional[User]`), error handling/logging, bảo mật, database, testing chi tiết, `Triggers on` (nên không có trigger test nào), và template `pyproject.toml`.
- **Nguồn**: 2 skill cộng đồng (`gvre/skills`, `ludo-technologies/python-best-practices`) cho *cấu trúc skill* và danh sách rule; tài liệu chính thống (Python docs, typing spec, PyPA, pytest, Ruff/uv, SQLAlchemy, OWASP, Bandit) là *nguồn sự thật* cho nội dung. Khi hai loại mâu thuẫn, theo tài liệu chính thống.
- **Đề xuất**: Giữ tên `python-patterns` (không vỡ tham chiếu), viết lại SKILL.md theo khuôn golang (≤150 dòng), thay 3 reference cũ bằng 5 reference theo chủ đề, thêm `templates/pyproject.toml`, thêm `Triggers on` + trigger test cases.
- **Cảnh báo kỹ thuật**: `ty` (Astral) vẫn ở bản beta 0.0.x (mới nhất tìm thấy: 0.0.88, 10/2026) → **không** đặt làm type checker mặc định dù `gvre/skills` làm vậy.

---

## 2. Nguồn tham khảo

### 2.1. Skill cộng đồng (tham khảo cấu trúc, không phải nguồn sự thật)

| Nguồn | Đã kiểm chứng | Nội dung thực tế |
|---|---|---|
| [`gvre/skills` → `python-developer`](https://github.com/gvre/skills/tree/main/python-developer) (MIT, v1.3.0) | SKILL.md + tên các reference | Tối thiểu Python 3.12, dự án mới mặc định 3.14; Ruff `select = ["E","F","W","I","B","C4","UP"]`, `line-length = 120`; **bắt buộc `src/` layout**; docstring Google; type checker: `ty` cho dự án mới, `mypy` (strict) cho dự án cũ; **`pyproject.toml` của dự án luôn thắng default của skill**. References: `core-language-features`, `python-3.13-features`, `python-3.14-features`, `security-guide` (Pydantic validation, SQL injection, path traversal, Argon2, secrets), `logging-guide` (structlog / python-json-logger, correlation ID, logging trong async), `testing-guide`. Lưu ý: mô tả nhắc `uv` nhưng phần thân không có lệnh `uv` nào. |
| [`ludo-technologies/python-best-practices`](https://github.com/ludo-technologies/python-best-practices) (MIT, ít người dùng) | Trang tổng quan repo (chưa mở từng file rule) | **5 module** (bản trước ghi 4): `coding-standards` (26 rule: Error Handling & Performance `CRITICAL`; Async, Design, Docs, Data Validation `HIGH`; OOP `MEDIUM`), `tooling` (7 rule; chỉ khuyến nghị **mypy**; có `pyscn` cho dead code/clone/complexity), `testing` (12 rule: Mocking `CRITICAL` với `autospec`/`monkeypatch`; AAA; fixtures; parametrize), `web-application` (22 rule: Argon2, `compare_digest`, JWT, SQLAlchemy 2.0, `lazy="raise"`, Alembic), `data-science` (13 rule: vectorization, pandas indexing…). |

### 2.2. Tài liệu chính thống & uy tín (bổ sung — nguồn sự thật)

| Chủ đề | Nguồn | Dùng cho |
|---|---|---|
| Style | [PEP 8](https://peps.python.org/pep-0008/), [PEP 20](https://peps.python.org/pep-0020/), [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html) | Naming, imports, docstring Google, quy tắc "không dùng mutable default", "không bắt `Exception` trần" |
| Typing | [typing.python.org – Best Practices](https://typing.python.org/en/latest/reference/best_practices.html), PEP 604 / 695 / 696 | `X \| None`, `type` alias, generic PEP 695, dùng `object` thay `Any` khi được, nhận tham số kiểu trừu tượng (`Sequence`, `Mapping`) và trả kiểu cụ thể |
| Đóng gói & layout | [PyPA: src vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/), [PyPA: Writing pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) | Lý do chọn `src/`, cấu trúc `[project]`, `requires-python` |
| Toolchain | [uv docs](https://docs.astral.sh/uv/), [Ruff rules](https://docs.astral.sh/ruff/rules/), [Scientific Python Development Guide](https://learn.scientific-python.org/development/) + `sp-repo-review` | Lockfile, `uv run`; bộ rule Ruff; checklist cấu hình `pyproject.toml` kiểm được bằng máy |
| Async | [asyncio – Coroutines and Tasks](https://docs.python.org/3/library/asyncio-task.html) | `TaskGroup` (3.11+), `asyncio.timeout`, `to_thread`; **phải giữ reference tới task tạo bằng `create_task`** (nếu không task có thể bị GC giữa chừng) |
| Testing | [pytest – Good Integration Practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html) | Layout test, `importmode`, cấu hình trong `pyproject.toml` |
| Database | [SQLAlchemy 2.0 – Relationship loading](https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html) | `select()` style, `selectinload`, `lazy="raise"`, session lifecycle |
| Bảo mật | [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [Bandit plugins](https://bandit.readthedocs.io/en/latest/plugins/index.html) (Ruff `S` rules port từ Bandit) | Argon2id; danh sách sink nguy hiểm: `pickle`, `yaml.load`, `eval`/`exec`, `subprocess(shell=True)`, `tempfile.mktemp`, `random` cho token |
| Phiên bản | [PEP 790](https://peps.python.org/pep-0790/), [What's New 3.15](https://docs.python.org/3/whatsnew/3.15.html) | 3.15 phát hành 2026-10-09; 3.10 hết hỗ trợ ~10/2026 (PEP 619) |
| Sách | *Effective Python*, 3rd ed. (Brett Slatkin, 2024) | Idiom, closures, generators, concurrency — tham khảo, không trích dẫn dài |
| Cấu trúc skill | [docs/skills-guide.md](../skills-guide.md), Anthropic Agent Skills best practices | Progressive disclosure: SKILL.md ngắn, chi tiết ở `references/` |

> *The Hitchhiker's Guide to Python* và *Real Python – Best Practices* (bản trước) vẫn là tài liệu tốt cho người học, nhưng phần lớn nội dung trùng với các nguồn chính thống trên; Hitchhiker's Guide phần toolchain đã cũ (`pip`/`virtualenv`/`tox`). Chỉ giữ ý chính: test độc lập, regression test trước khi sửa bug, EAFP, đo trước khi tối ưu.

---

## 3. Đối chiếu với hiện trạng

| Tiêu chí | `gvre` | `ludo` | Chính thống | `python-patterns` hiện tại |
|---|---|---|---|---|
| Python | 3.12+, mới: 3.14 | (không nêu) | 3.13–3.15 bugfix, 3.12 security-only | "2025", typing kiểu cũ |
| Type checker | `ty` (mới), `mypy` (cũ) | `mypy` | (trung lập) | `pyright` |
| Layout | Bắt buộc `src/` | Modular | PyPA: `src/` tránh import nhầm | Flat / layered / feature |
| Đọc config dự án trước | Có ("pyproject wins") | Không | — | **Không** |
| Error handling | Có | `CRITICAL` | Google guide | 3 dòng |
| Logging | Reference riêng | Observability `MEDIUM` | — | **Không** |
| Bảo mật | Reference riêng | `CRITICAL` | OWASP, Bandit | 1 dòng (secrets) |
| DB / N+1 | Qua security guide | `CRITICAL` | SQLAlchemy docs | **Không** |
| Testing | pytest, pytest-asyncio, cov | AAA, autospec, monkeypatch | pytest good practices | 3 dòng |
| Footguns | "Anti-Patterns (Never Do)" | Bad/Good từng rule | Bandit / Ruff `B`, `S` | 4 gạch đầu dòng |

---

## 4. Gap Analysis (đã kiểm chứng trên repo)

| Hạng mục | Hiện trạng | Cần làm |
|---|---|---|
| **Trigger** | `description` chỉ có "Use when…" ([SKILL.md:3](../../skills/python-patterns/SKILL.md)); `scripts/trigger_test.py` bỏ qua skill không có "Triggers on" nên không có test case nào | Thêm `Triggers on python, pyproject, pydantic, fastapi, django, asyncio, sqlalchemy, ruff`. Đã kiểm: hiện **không** trùng keyword skill khác và không prompt nào trong [trigger_cases.json](../../tests/skills/trigger_cases.json) chứa các từ này. Không dùng `pytest` (thuộc vùng testing) và `uv` (quá ngắn, dễ match nhầm). |
| **Step 0 & Footguns** | Không có | Theo khuôn golang: đọc `pyproject.toml`, `.python-version`, `uv.lock`, cấu hình Ruff/type checker, CI trước khi viết; bảng NEVER Do ở đầu file |
| **Typing** | [async-and-types.md](../../skills/python-patterns/references/async-and-types.md) dùng `Optional[User]` | `X \| None`, `type` statement, PEP 695 generics, `Protocol`, `@dataclass(slots=True, frozen=True)`, `Self`, `override`; Pydantic v2 chỉ ở biên I/O |
| **Errors & logging** | 3 dòng cuối [structure-and-quality.md](../../skills/python-patterns/references/structure-and-quality.md) | Exception hierarchy, `raise … from err`, handle-once, `logging.getLogger(__name__)` thay `print`, `logger.exception`, structured logging |
| **Async** | Bảng thư viện | `TaskGroup`, `asyncio.timeout`, `Semaphore`, `to_thread`, giữ reference task, không block event loop |
| **Bảo mật & DB** | Không có | Argon2id, `secrets` / `compare_digest`, bound params, path traversal, sink nguy hiểm (Bandit), SQLAlchemy 2.0 session-per-request, `selectinload`/`lazy="raise"`, Alembic |
| **Testing & tooling** | 4 dòng | AAA, 1 hành vi/test, fixture scope hẹp, `parametrize`, `monkeypatch`, `create_autospec`, `pytest-asyncio` `asyncio_mode = "auto"` hoặc `anyio`; Ruff + type checker + `pytest` trong vòng lặp kiểm tra |
| **Template** | Không có | `templates/pyproject.toml` |
| **Frontmatter** | `allowed-tools` thiếu `Bash` (không chạy được ruff/pytest); `references:` liệt kê 3 file cũ | Thêm `Bash`; cập nhật `references:` |
| **Tài liệu liên quan** | [app-builder FastAPI template](../../skills/app-builder/templates/python-fastapi/TEMPLATE.md) ghi "Python 3.11+" và `pip install …` không pin | Ngoài phạm vi; ghi nhận để sửa riêng (xem §7) |
| **Thư mục rác** | Bản trước ghi "`skills/tech/python-patterns/` rỗng". Thực tế: `skills/tech/` chứa **15 thư mục rỗng** cho mọi tech skill, không được git theo dõi | Không thuộc phạm vi skill Python; dọn riêng nếu muốn (xem §7) |

---

## 5. Python Footguns (bản đề xuất cho SKILL.md)

Chọn theo tiêu chí: lỗi AI agent hay mắc **và** có thể phát hiện khi review diff. Mã rule Ruff đi kèm để kiểm bằng máy khi có thể.

1. **Mutable default argument** `def f(items=[])` → `items: list[T] | None = None` (Ruff `B006`).
2. **Nuốt exception**: `except:` trần, `except Exception: pass`, hoặc re-raise mất nguyên nhân → bắt lỗi cụ thể, `raise DomainError(...) from err` (`E722`, `BLE001`, `B904`, `S110`).
3. **Block event loop** trong `async def`: `requests`, `time.sleep`, driver DB sync, file I/O lớn → thư viện async hoặc `asyncio.to_thread` (`ASYNC` rules).
4. **Task "bắn rồi quên"**: `asyncio.create_task(...)` không giữ reference → dùng `TaskGroup` (`RUF006`).
5. **Sink nguy hiểm**: `eval`/`exec`, `pickle.loads`/`yaml.load` trên dữ liệu ngoài, `subprocess(..., shell=True)`, SQL ghép chuỗi/f-string → `ast.literal_eval`, `yaml.safe_load`, list args, bound params (`S` rules).
6. **Secret yếu**: `random` cho token, so sánh secret bằng `==`, hash mật khẩu bằng MD5/SHA → `secrets`, `secrets.compare_digest`, Argon2id (`S311`, `S324`).
7. **Rò rỉ tài nguyên**: mở file/socket/session/lock không có `with` / `async with` (`SIM115`).
8. **Datetime naive**: `datetime.now()` / `utcnow()` → `datetime.now(UTC)` (`DTZ` rules).
9. **N+1 query ẩn** khi lazy load trong vòng lặp hoặc trong async → `selectinload` / `lazy="raise"`.
10. **Late-binding closure** trong vòng lặp (`lambda: i`) → tham số mặc định hoặc `functools.partial` (`B023`).
11. **`print` thay logging** và log rồi re-raise ở nhiều tầng (log hai lần) → `logging.getLogger(__name__)`, log một lần ở biên (`T201`).
12. **Typing lỗi thời hoặc `Any` tràn lan**: `Optional`/`List`/`Dict` từ `typing`, `Any` ở API công khai → cú pháp mới, `object` hoặc `Protocol` (`UP006`, `UP007`, `ANN401`).

> Bỏ khỏi bản trước: "dùng `list` để kiểm tra membership" và "inheritance sâu" — đúng nhưng là lời khuyên hiệu năng/thiết kế, đã nằm trong reference; "cài package global" — đã có ở rule R2 của repo.

---

## 6. Kiến trúc đích

### 6.1. Ràng buộc quality gate (đã đọc script)

- [scripts/skill_lint.py](../../scripts/skill_lint.py): `description` chứa "Use when" hoặc "Triggers on"; thân SKILL.md **> 300 dòng = lỗi**, > 150 dòng = cảnh báo → mục tiêu ≤ 150.
- [scripts/skill_contract.py](../../scripts/skill_contract.py): mọi đường dẫn trong backtick ngoài code block phải tồn tại trên đĩa; đường dẫn minh họa đặt trong fenced block hoặc `<!-- contract:ignore -->…<!-- /contract:ignore -->`.
- [scripts/trigger_test.py](../../scripts/trigger_test.py): match keyword theo word boundary; báo collision và skill chưa có test case.
- Sau khi sửa: `make registry` (đồng bộ [registry.min.json](../../registry.min.json)), `make verify`, `make install` (đẩy sang `~/.claude`, `~/.gemini`, `~/.codex`).

### 6.2. Cấu trúc file

```
skills/python-patterns/
├── SKILL.md                                  # ≤150 dòng
├── references/
│   ├── style-and-structure.md               # PEP 8/20, naming, imports, src/ vs flat, uv workflow
│   ├── typing-and-architecture.md           # typing 3.12+, dataclass/Protocol, Pydantic v2 ở biên,
│   │                                         # DI, composition; bảng chọn framework + background tasks
│   ├── errors-logging-and-async.md          # exception hierarchy, from err, logging, TaskGroup,
│   │                                         # timeout, Semaphore, to_thread, hiệu năng (đo trước)
│   ├── security-and-database.md             # Argon2id, secrets, sinks, path traversal, SQLAlchemy 2.0,
│   │                                         # session-per-request, N+1, Alembic
│   └── testing-and-tooling.md               # pytest AAA, fixtures, parametrize, mocking đúng biên,
│                                             # async tests; Ruff rule set; type checker
└── templates/
    └── pyproject.toml                        # [project], [dependency-groups], ruff, type checker, pytest
```

Ba file cũ (`frameworks.md`, `async-and-types.md`, `structure-and-quality.md`) được gộp vào file mới rồi xóa; chỉ SKILL.md tham chiếu tới chúng (đã grep), nên xóa không vỡ gì.

### 6.3. Khung SKILL.md

| Mục | Nội dung |
|---|---|
| Frontmatter | `description` có "Use when…" + "Triggers on…"; `allowed-tools` thêm `Bash`; `references:` 5 file mới |
| Step 0 (bắt buộc) | Đọc `requires-python`, lockfile, cấu hình Ruff/type checker, lệnh test/lint trong Makefile/CI; **cấu hình dự án thắng default của skill**; hỏi trước khi thêm dependency |
| NEVER Do | 12 footgun ở §5 |
| Errors | 4–5 quy tắc ngắn |
| Selective Loading | Bảng task → reference |
| Modern Python | Idiom 3.12+; tính năng mới hơn: kiểm tra What's New trước khi dùng |
| Defaults cho dự án mới | `uv`, `src/`, Ruff, type checker (theo quyết định §7), pytest |
| Task Progress | Checklist + vòng lặp `ruff format` → `ruff check` → type checker → `pytest` |

---

## 7. Quyết định cần chốt trước khi thực thi

> **Đã chốt (2026-12-01):** đổi tên thành `python-best-practices`; type checker mặc định pyright; phạm vi gồm security/DB, logging, **data science** (thêm `references/data-science.md`) và template `pyproject.toml`; sửa luôn FastAPI template của `app-builder`; để lại `skills/tech/`. Kế hoạch: [docs/openspecs/python-best-practices-enhance](../openspecs/python-best-practices-enhance/proposal.md).

| # | Câu hỏi | Khuyến nghị | Lý do |
|---|---|---|---|
| 1 | Tên skill: giữ `python-patterns` hay đổi `python-best-practices`? | **Giữ** | `/enhance` yêu cầu tương thích ngược; tên được dùng ở [agents/backend-specialist.md](../../agents/backend-specialist.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), registry và bản cài ở 3 agent. Đổi tên là việc riêng. |
| 2 | Type checker mặc định cho dự án mới | **pyright** (giữ như hiện tại), `mypy --strict` nếu dự án đã dùng; `ty` chỉ khi người dùng chọn | `ty` còn beta 0.0.x; pyright nhanh, ổn định, đang là default của skill |
| 3 | Python mặc định cho dự án mới | `requires-python = ">=3.13"`; idiom trong skill giữ ở mức 3.12+ | 3.12 đã chỉ còn bản vá bảo mật; 3.15 mới ra 10/2026, thư viện chưa theo kịp hết |
| 4 | Data science (pandas/NumPy) | **Ngoài phạm vi** | Đã có `jupyter-notebooks`; tránh phình skill |
| 5 | `src/` layout | Default cho package/dịch vụ mới; script đơn lẻ được phép flat | PyPA trung lập; `gvre` bắt buộc — quá cứng cho script |
| 6 | Việc ngoài phạm vi phát hiện được | Không làm trong task này: dọn `skills/tech/` (15 thư mục rỗng), cập nhật FastAPI template của `app-builder` | R8: giữ thay đổi tối thiểu; báo lại để làm riêng |

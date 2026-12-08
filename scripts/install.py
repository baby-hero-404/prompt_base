#!/usr/bin/env python3
"""Install this repo's rules, skills and agents for one tool, touching only what the repo owns.

  install.py <claude|gemini|codex> [--packs <list|all|none>]
  install.py --check-packs <list|all|none>
  install.py --runtime            copy tools/*.py to ~/.agents/tools without overwriting foreign files

Every path written is recorded in ~/.agents/prompt_base/installed.json alongside the active pack
selection and a hash of every file written. A reinstall removes the recorded files that are still
unmodified (user edits and files added inside a skill folder stay) and writes the current set; omitting
--packs preserves the recorded pack selection so automatic reinstalls (e.g. /create-skill) never
drop selected packs. With no record yet for that tool, legacy migration requires both a legacy
Prompt Base footprint and a complete directory match against a known Prompt Base skill tree.
Standard library only. Exit codes: 0 installed, 1 refused (nothing written), 2 usage error.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import legacy_hooks
import render_rules

ROOT = Path(__file__).resolve().parent.parent
RECORD = ".agents/prompt_base/installed.json"
RULES = {"claude": ".claude/CLAUDE.md", "gemini": ".gemini/GEMINI.md", "codex": ".codex/AGENTS.md"}
AGENTS_DIRS = {"claude": ".claude/agents"}  # only Claude Code reads Markdown subagents
TOOL_HOMES = {"claude": ".claude", "gemini": ".gemini", "codex": ".codex"}

# What the old installer wrote, relative to the home folder. Used only when there is no record.
LEGACY_SKILL_DIRS = {"claude": [".claude/skills"], "gemini": [".gemini/config/skills", ".gemini/skills"],
                     "codex": [".codex/skills"]}
LEGACY_AGENT_DIRS = {"claude": [".claude/agents"], "gemini": [".gemini/agents"], "codex": [".codex/agents"]}
LEGACY_WORKFLOW_DIRS = {"claude": [".claude/global_workflows"],
                        "gemini": [".gemini/config/global_workflows", ".gemini/global_workflows"],
                        "codex": [".codex/global_workflows"]}
LEGACY_FILES = ("ARCHITECTURE.md", "registry.min.json", "hooks.gemini.json", "install.manifest.json",
                "requirements.txt")
# Folder the old blanket copy wrote (in the tool home) -> where those files live in the repo now.
# Never the projects folder itself: in ~/.claude it holds Claude Code transcripts.
LEGACY_TREES = {"evals": "evals", "tests": "tests", "projects/_template": "skills/init-memory/templates"}


class InstallError(Exception):
    """A problem that stops the install with nothing written."""


class PackUsageError(Exception):
    """Invalid --packs value (maps to CLI exit code 2)."""


def skills_dir(tool: str) -> str:
    return render_rules.SKILLS_DIRS[tool].removeprefix("~/")


def available_packs(root: Path) -> list[str]:
    packs_dir = root / "packs"
    if not packs_dir.is_dir():
        return []
    return sorted(
        d.name[len("pack-"):]
        for d in packs_dir.iterdir()
        if d.is_dir() and d.name.startswith("pack-") and (d / "skills").is_dir()
    )


def resolve_packs(packs: list[str] | str | None, root: Path, recorded: list[str]) -> list[str]:
    avail = available_packs(root)
    if packs is None:
        return [p for p in recorded if p in avail]
    if isinstance(packs, str):
        raw = packs.strip()
        if not raw:
            return [p for p in recorded if p in avail]
        items = [s.strip() for s in raw.split(",") if s.strip()]
    else:
        items = [s.strip() for s in packs if s.strip()]

    lowered = [i.lower() for i in items]
    if lowered == ["none"]:
        return []
    if lowered == ["all"]:
        return avail

    unknown = [i for i in items if i not in avail]
    if unknown:
        valid = ", ".join(avail) if avail else "(none)"
        raise PackUsageError(f"unknown pack(s): {', '.join(unknown)} (valid: {valid}, all, none)")
    seen: set[str] = set()
    return [p for p in items if not (p in seen or seen.add(p))]


def shipped(root: Path, tool: str, packs: list[str] | None = None) -> dict[str, Path]:
    """Destination (relative to home) -> source, for core skills, selected pack skills, and agents."""
    out = {f"{skills_dir(tool)}/{d.name}": d for d in sorted((root / "skills").iterdir())
           if d.is_dir() and (d / "SKILL.md").is_file()}
    for pack in packs or []:
        pack_skills = root / "packs" / f"pack-{pack}" / "skills"
        if pack_skills.is_dir():
            for d in sorted(pack_skills.iterdir()):
                if d.is_dir() and (d / "SKILL.md").is_file():
                    out[f"{skills_dir(tool)}/{d.name}"] = d
    if tool in AGENTS_DIRS and (root / "agents").is_dir():
        out |= {f"{AGENTS_DIRS[tool]}/{f.name}": f for f in sorted((root / "agents").glob("*.md"))}
    return out


def is_safe_entry(entry: str, tool: str) -> bool:
    """A recorded path may only be a direct child of the folders this tool installs into."""
    parent, _, name = entry.rpartition("/")
    allowed = {skills_dir(tool), AGENTS_DIRS.get(tool)}
    return parent in allowed and bool(name) and not name.startswith(".") and ".." not in entry


def remove(path: Path) -> bool:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)
    else:
        return False
    return True


def prune_empty(path: Path, stop: Path) -> None:
    """Remove path and its empty parents, up to but not including stop."""
    while path != stop and path.is_dir() and not path.is_symlink() and not any(path.iterdir()):
        path.rmdir()
        path = path.parent


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def blob_id(data: bytes) -> str:
    """The id git gives a file with this content."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


_HISTORY: dict[str, dict[str, set[str]]] = {}


def history_blobs(root: Path) -> dict[str, set[str]]:
    """Path -> ids of every version of that file ever committed to this repo ({} without git).
    Proves a file on disk is an earlier Prompt Base release rather than the user's own.
    Looked up once per run: callers clear _HISTORY when they start."""
    if str(root) in _HISTORY:
        return _HISTORY[str(root)]
    _HISTORY[str(root)] = found = _read_history(root)
    return found


def _read_history(root: Path) -> dict[str, set[str]]:
    try:
        out = subprocess.run(["git", "-C", str(root), "rev-list", "--all", "--objects"],
                             capture_output=True, text=True, timeout=120, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return {}
    found: dict[str, set[str]] = defaultdict(set)
    for line in out.splitlines():
        blob, _, path = line.partition(" ")
        if path:
            found[path].add(blob)
    return dict(found)


def was_released(root: Path, path_suffix: str, data: bytes) -> bool:
    blob = blob_id(data)
    return any(blob in blobs for path, blobs in history_blobs(root).items() if path.endswith(path_suffix))


def tree_manifest(path: Path) -> dict[str, str]:
    """Relative file path -> sha256 for a file (key "") or every file under a folder."""
    if path.is_dir():
        return {f.relative_to(path).as_posix(): sha256_of(f) for f in sorted(path.rglob("*")) if f.is_file()}
    return {"": sha256_of(path)}


def history_versions(root: Path, path_suffix: str):
    """Content of every committed version of files whose path ends with path_suffix."""
    for path, blobs in history_blobs(root).items():
        if path.endswith(path_suffix):
            for blob in sorted(blobs):
                try:
                    yield subprocess.run(["git", "-C", str(root), "cat-file", "blob", blob],
                                         capture_output=True, timeout=60, check=True).stdout
                except (OSError, subprocess.SubprocessError):
                    continue


def known_file_check(root: Path, tool: str, rel: str):
    """For a record without hashes: does a file under entry rel equal what an earlier or the current
    Prompt Base release would have installed? Anything else is the user's."""
    parent, _, name = rel.rpartition("/")
    is_skill = parent == skills_dir(tool)
    target_dir = render_rules.SKILLS_DIRS[tool]

    def versions(relpath: str):
        if is_skill:
            for src in known_skill_sources(root).get(name, []):
                f = src / relpath
                if f.is_file():
                    yield f.read_bytes()
            yield from history_versions(root, f"skills/{name}/{relpath}")
        else:
            for folder in ("agents", "archive/agents"):
                f = root / folder / name
                if f.is_file():
                    yield f.read_bytes()
            yield from history_versions(root, f"agents/{name}")

    def check(relpath: str, data: bytes) -> bool:
        for version in versions(relpath):
            if data == version:
                return True
            if relpath.endswith(".md") or not is_skill:
                try:
                    if data == render_rules.rewrite_paths(version.decode("utf-8"), target_dir).encode("utf-8"):
                        return True
                except UnicodeDecodeError:
                    pass
        return False

    return check


def below_is_clean(base: Path, f: Path) -> bool:
    """True when no component between base (exclusive) and f (inclusive) is a symlink."""
    node = f
    while node != base:
        if node.is_symlink():
            return False
        node = node.parent
    return True


def valid_manifest(manifest) -> bool:
    return isinstance(manifest, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in manifest.items())


def release(path: Path, manifest: dict[str, str] | None, known=None, legacy: bool = False) -> bool:
    """Remove what Prompt Base wrote at path; True when nothing is left there.
    Only files still identical to what was written go; anything the user edited or added stays.
    manifest holds the recorded hashes; for a record without them, known(relpath, bytes) says
    whether a file is a Prompt Base release. Legacy paths (validated by migration) go whole.
    A symlink at a recorded path is never removed."""
    if path.is_symlink():  # a recorded entry that is now a link was replaced by the user
        return remove(path) if legacy else False
    if not (path.is_file() or path.is_dir()):
        return remove(path)
    if manifest is None:
        if known is None:
            return remove(path)
        manifest = {}
        for rel, digest in tree_manifest(path).items():
            f = path / rel if rel else path
            if below_is_clean(path, f) and known(rel, f.read_bytes()):
                manifest[rel] = digest
    if path.is_file():
        if manifest.get("") == sha256_of(path):
            path.unlink()
        return not path.exists()
    for rel, digest in manifest.items():
        f = path / rel
        if below_is_clean(path, f) and f.is_file() and sha256_of(f) == digest:
            f.unlink()
    for d in sorted((d for d in path.rglob("*") if d.is_dir() and not d.is_symlink()),
                    key=lambda d: len(d.parts), reverse=True):
        if not any(d.iterdir()):
            d.rmdir()
    if not any(path.iterdir()):
        path.rmdir()
    return not path.exists()


def names(folder: Path, pattern: str = "*") -> set[str]:
    return {p.stem if p.suffix == ".md" else p.name for p in folder.glob(pattern)} if folder.is_dir() else set()


def known_skill_sources(root: Path) -> dict[str, list[Path]]:
    """Map every shipped, archived, or pack skill name to its known source trees."""
    sources: dict[str, list[Path]] = {}
    roots = [root / "skills", root / "archive/skills"]
    if (root / "packs").is_dir():
        roots.extend(sorted((root / "packs").glob("pack-*/skills")))
    for folder in roots:
        if folder.is_dir():
            for d in sorted(folder.iterdir()):
                if d.is_dir() and (d / "SKILL.md").is_file():
                    sources.setdefault(d.name, []).append(d)
    return sources


def collect_tree(root_dir: Path, ignore_cache: bool = False, archived: bool = False) -> tuple[set[str], dict[str, bytes]] | None:
    """Return the complete tree, or None if any entry cannot be verified safely."""
    if root_dir.is_symlink() or not root_dir.is_dir():
        return None
    dirs: set[str] = set()
    files: dict[str, bytes] = {}
    walk_errors: list[OSError] = []
    for current, subdirs, filenames in os.walk(root_dir, onerror=walk_errors.append):
        cur_path = Path(current)
        if ignore_cache:
            subdirs[:] = [d for d in subdirs if d != "__pycache__"]
            filenames = [f for f in filenames if not f.endswith(".pyc")]
        if archived and cur_path == root_dir:
            subdirs[:] = [d for d in subdirs if d != "evals"]
            filenames = [f for f in filenames if f not in {"trigger_cases.json", ".origin-pack"}]
        for d in subdirs:
            sub = cur_path / d
            if sub.is_symlink():
                return None
            dirs.add(str(sub.relative_to(root_dir)))
        for fn in filenames:
            fp = cur_path / fn
            if fp.is_symlink() or not fp.is_file():
                return None
            try:
                files[str(fp.relative_to(root_dir))] = fp.read_bytes()
            except OSError:
                return None
    return None if walk_errors else (dirs, files)


def tree_matches_known_skill(cand: Path, sources: list[Path], tool: str, root: Path) -> bool:
    """True only when cand has no symlinks and matches a complete known Prompt Base skill tree."""
    cand_tree = collect_tree(cand, ignore_cache=False)
    if cand_tree is None:
        return False
    cand_dirs, cand_files = cand_tree
    target_skills_dir = render_rules.SKILLS_DIRS[tool]
    archive_root = root / "archive" / "skills"

    for src in sources:
        src_tree = collect_tree(src, ignore_cache=True, archived=(src.parent == archive_root))
        if src_tree is None:
            continue
        src_dirs, src_files = src_tree
        if cand_dirs != src_dirs or set(cand_files.keys()) != set(src_files.keys()):
            continue
        matched = True
        for rel, c_bytes in cand_files.items():
            s_bytes = src_files[rel]
            if c_bytes == s_bytes:
                continue
            if rel.endswith(".md"):
                try:
                    rendered = render_rules.rewrite_paths(
                        s_bytes.decode("utf-8"), target_skills_dir
                    ).encode("utf-8")
                    if c_bytes == rendered:
                        continue
                except UnicodeDecodeError:
                    pass
            matched = False
            break
        if matched:
            return True
    return False


def workflow_is_released(workflow: Path, name: str, root: Path) -> bool:
    """True when the file is a workflow Prompt Base shipped (archived copy or any committed version)."""
    if not workflow.is_file():  # a symlink counts through the file it points to
        return False
    if workflow.is_symlink() and not workflow.resolve().is_relative_to(root.resolve()):
        return False
    data = workflow.read_bytes()
    archived = root / "archive/workflows" / f"{name}.md"
    return (archived.is_file() and archived.read_bytes() == data) or was_released(root, f"workflows/{name}.md", data)


def released_workflows(home: Path, tool: str, root: Path) -> tuple[list[Path], list[Path]]:
    """Legacy workflow files named like a Prompt Base skill or workflow, split into
    (content Prompt Base shipped, same name but not provably ours)."""
    candidates = set(known_skill_sources(root)) | names(root / "archive/workflows", "*.md")
    ours: list[Path] = []
    foreign: list[Path] = []
    for d in LEGACY_WORKFLOW_DIRS[tool]:
        for name in sorted(candidates):
            workflow = home / d / f"{name}.md"
            if workflow.exists() or workflow.is_symlink():
                (ours if workflow_is_released(workflow, name, root) else foreign).append(workflow)
    return ours, foreign


HOOK_CONFIGS = {"claude": [".claude/settings.json"], "gemini": [".gemini/config/hooks.json", ".gemini/settings.json"]}
SOURCE_HOOKS = {"claude": "settings.json", "gemini": "hooks.gemini.json"}


def hook_commands(path: Path) -> set[tuple[tuple[str, ...], str]]:
    """(where, command) for every hook handler: where is the event path plus the matcher, which is
    how the hook installers decide that two commands belong to the same list."""
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return set()
    found: set[tuple[tuple[str, ...], str]] = set()

    def walk(node, where: tuple[str, ...]) -> None:
        if isinstance(node, dict):
            if isinstance(node.get("command"), str):
                found.add((where, node["command"]))
            for key, value in node.items():
                if key != "command":
                    walk(value, where + (str(key),))
        elif isinstance(node, list):
            for item in node:
                if isinstance(item, dict) and isinstance(item.get("hooks"), list):
                    walk(item["hooks"], where + (str(item.get("matcher", "")),))  # a matcher group
                else:
                    walk(item, where)

    walk(data, ())
    return found


def tools_link_in_use(home: Path, tool: str, root: Path) -> bool:
    """True when a hook that Prompt Base will not migrate still runs through ~/.<tool>/tools.
    A legacy command is migrated only when its ~/.agents twin sits in the same event and matcher
    and the hook installer will visit that list (it ships hooks for that event and matcher)."""
    tool_home = TOOL_HOMES[tool]
    markers = (f"{home / tool_home}/tools", f"~/{tool_home}/tools", f"$HOME/{tool_home}/tools")
    configured: set[tuple[tuple[str, ...], str]] = set()
    for rel in HOOK_CONFIGS.get(tool, []):
        configured |= hook_commands(home / rel)
    shipped_hooks = hook_commands(root / SOURCE_HOOKS[tool]) if tool in SOURCE_HOOKS else set()
    visited = {where for where, _ in shipped_hooks}  # the hook installers only prune the lists they add to
    migrated = configured | shipped_hooks
    for where, command in configured:
        if any(m in command for m in markers) and not (
                where in visited and (where, legacy_hooks.agents_twin(command)) in migrated):
            return True
    return False


def has_legacy_footprint(home: Path, tool: str, root: Path) -> bool:
    """Positive home-level evidence of an earlier Prompt Base installation for tool."""
    rules_path = home / RULES[tool]
    if rules_path.is_file() and not rules_path.is_symlink():
        text = rules_path.read_text(errors="ignore")
        if any(text.lstrip().startswith(t) for t in render_rules.LEGACY_TITLES) or render_rules.START in text:
            return True

    tool_home = home / TOOL_HOMES[tool]
    tools_link = tool_home / "tools"
    if tools_link.is_symlink() and os.readlink(tools_link).rstrip("/") == str(home / ".agents/tools"):
        return True
    if any((tool_home / f).exists() for f in LEGACY_FILES):
        return True
    codex_settings = tool_home / "settings.json"
    if tool == "codex" and codex_settings.is_file() and (root / "settings.json").is_file() \
            and codex_settings.read_bytes() == (root / "settings.json").read_bytes():
        return True
    for installed, _ in LEGACY_TREES.items():
        if (tool_home / installed).exists():
            return True

    agent_names = names(root / "agents", "*.md") | names(root / "archive/agents", "*.md")
    if any((tool_home / d.removeprefix(f"{TOOL_HOMES[tool]}/") / f"{n}.md").exists()
           for d in LEGACY_AGENT_DIRS[tool] for n in agent_names):
        return True

    return bool(released_workflows(home, tool, root)[0])


def legacy_migration_paths(home: Path, tool: str, root: Path) -> tuple[list[Path], set[str]]:
    """Return legacy paths to remove and same-name skills to report as preserved."""
    if not has_legacy_footprint(home, tool, root):
        return [], set()

    sources = known_skill_sources(root)
    agent_names = names(root / "agents", "*.md") | names(root / "archive/agents", "*.md")

    paths: list[Path] = []
    skipped: set[str] = set()
    real_home = home.resolve()
    for d in LEGACY_SKILL_DIRS[tool]:
        folder = home / d
        if not folder.is_dir():
            continue
        # A shared or user-managed skills folder does not establish legacy ownership.
        folder_is_linked = folder.resolve() != real_home / d
        for name, src_list in sorted(sources.items()):
            cand = folder / name
            if not cand.is_symlink() and not cand.exists():
                continue
            if not folder_is_linked and tree_matches_known_skill(cand, src_list, tool, root):
                paths.append(cand)
            else:
                skipped.add(str(cand.relative_to(home)))

    paths += [home / d / f"{n}.md" for d in LEGACY_AGENT_DIRS[tool] for n in sorted(agent_names)]
    released, foreign = released_workflows(home, tool, root)
    paths += released
    skipped |= {str(f.relative_to(home)) for f in foreign}  # same name, not provably ours: left alone
    tool_home = home / TOOL_HOMES[tool]
    commands = tool_home / "commands"
    if tool == "claude" and commands.is_dir():
        shipped_targets = {str(w) for w in released}  # an alias of the user's own workflow is theirs too
        paths += [c for c in sorted(commands.iterdir()) if c.is_symlink() and os.readlink(c) in shipped_targets]
    tools_link = tool_home / "tools"
    if tools_link.is_symlink() and os.readlink(tools_link).rstrip("/") == str(home / ".agents/tools") \
            and not tools_link_in_use(home, tool, root):
        paths.append(tools_link)
    paths += [tool_home / f for f in LEGACY_FILES]
    codex_settings = tool_home / "settings.json"  # Claude hook settings the blanket copy left in ~/.codex
    if tool == "codex" and codex_settings.is_file() and (root / "settings.json").is_file() \
            and codex_settings.read_bytes() == (root / "settings.json").read_bytes():
        paths.append(codex_settings)
    for installed, source in LEGACY_TREES.items():
        src_root = root / source
        if src_root.is_dir():
            paths += [tool_home / installed / f.relative_to(src_root) for f in sorted(src_root.rglob("*"))
                      if f.is_file() and "__pycache__" not in f.parts]
    for evals in sorted((root / "archive/skills").glob("*/evals")):  # evals that moved with an archived skill
        paths += [tool_home / "evals/golden" / evals.parent.name / f.relative_to(evals)
                  for f in sorted(evals.rglob("*")) if f.is_file()]
    return paths, skipped


def prune_legacy(home: Path, tool: str, removed: list[Path]) -> None:
    tool_home = home / TOOL_HOMES[tool]
    for path in sorted({p.parent for p in removed}, key=lambda p: len(p.parts), reverse=True):
        if path.is_relative_to(tool_home):  # never prune the projects folder itself (Claude transcripts)
            stop = tool_home / "projects" if path.is_relative_to(tool_home / "projects") else tool_home
            prune_empty(path, stop)
    for d in LEGACY_SKILL_DIRS[tool] + LEGACY_AGENT_DIRS[tool] + LEGACY_WORKFLOW_DIRS[tool]:
        if d not in (skills_dir(tool), AGENTS_DIRS.get(tool)):
            prune_empty(home / d, home / d.split("/")[0])


def load_record(home: Path) -> dict:
    path = home / RECORD
    if not path.exists():
        return {"version": 1, "packs": [], "tools": {}}
    try:
        record = json.loads(path.read_text())
        if not isinstance(record.get("tools"), dict):
            raise ValueError("no 'tools' object")
        if "packs" in record and not isinstance(record["packs"], list):
            raise ValueError("invalid 'packs' field")
    except (ValueError, AttributeError) as err:
        raise InstallError(f"{path} is not a valid install record ({err}); fix or delete it") from err
    return record


def save_record(home: Path, record: dict) -> None:
    path = home / RECORD
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)


def copy(src: Path, dest: Path, tool: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        files = sorted(dest.rglob("*.md"))
    else:
        shutil.copy2(src, dest)
        files = [dest]
    for f in files:
        f.write_text(render_rules.rewrite_paths(f.read_text(), render_rules.SKILLS_DIRS[tool]))


def discard(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path, ignore_errors=True)
    elif path.exists() or path.is_symlink():
        path.unlink()


def staged_copy(src: Path, dest: Path, tool: str) -> tuple[Path, Path]:
    """Complete copy of src in a private folder next to dest, so dest never holds a half-written tree.
    Returns (stage folder to delete afterwards, the copy inside it)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    holder = Path(tempfile.mkdtemp(prefix=f".{dest.name}.", suffix=".pb-stage", dir=dest.parent))
    try:
        copy(src, holder / dest.name, tool)
    except Exception as err:
        discard(holder)
        raise InstallError(f"could not copy {src} for {dest} ({err}); nothing was changed") from err
    return holder, holder / dest.name


def plan_merge(stage: Path, planned: dict[str, str], dest: Path, rel: str) -> tuple[dict[str, str], list[str]]:
    """Which staged files can be added to dest. A file that already exists is never taken over, even
    when identical: only files written here are owned. Returns (files to add, entries left alone)."""
    add: dict[str, str] = {}
    left: list[str] = []
    for name, digest in planned.items():
        target = dest / name
        blocked = not below_is_clean(dest, target) or any(
            q.exists() and not q.is_dir() for q in target.parents if q != dest and dest in q.parents)
        if blocked or (target.exists() and not (target.is_file() and sha256_of(target) == digest)):
            left.append(f"{rel}/{name}")  # a symlink, file or edit of the user's stands in the way
        elif not target.exists():
            add[name] = digest
    return add, left


def commit_merge(stage: Path, dest: Path, add: dict[str, str]) -> None:
    for name in add:
        target = dest / name
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            os.replace(stage / name, target)
        except OSError as err:
            raise InstallError(f"could not write {target} ({err})") from err


def install(tool: str, home: Path, root: Path = ROOT, packs: list[str] | str | None = None) -> dict:
    """Install for one tool. Raises InstallError, PackUsageError, or RenderError before writing anything."""
    _HISTORY.clear()
    record = load_record(home)
    active_packs = resolve_packs(packs, root, record.get("packs", []))
    first_run = tool not in record["tools"]
    if first_run:
        owned, skipped = legacy_migration_paths(home, tool, root)
    else:
        owned = [home / e for e in record["tools"][tool] if isinstance(e, str) and is_safe_entry(e, tool)]
        skipped = set()

    personal_path = home / ".agents/personal.md"
    personal = personal_path.read_text() if personal_path.is_file() else ""
    body = render_rules.render((root / "AGENTS.md").read_text(), tool, personal)
    rules = render_rules.write_block(home / RULES[tool], body)  # refuses broken markers before writing

    files = record.get("files")
    record["files"] = files = files if isinstance(files, dict) else {}
    manifests = files.get(tool) if isinstance(files.get(tool), dict) else {}

    shipping = shipped(root, tool, active_packs)
    real_home = home.resolve()

    def escapes_home(rel: str) -> bool:  # a symlinked parent that leads out of the home folder
        return not (home / rel).parent.resolve().is_relative_to(real_home)

    stages: dict[str, tuple[Path, Path, dict[str, str]]] = {}
    try:
        # 1. Build every replacement first: a failure here changes nothing that is installed.
        for rel, src in shipping.items():
            if escapes_home(rel):
                skipped.add(rel)
                continue
            holder, stage = staged_copy(src, home / rel, tool)
            stages[rel] = (holder, stage, tree_manifest(stage))

        # 2. Remove what we wrote before and the user has not touched.
        removed, kept = [], set()
        for path in owned:
            rel = str(path.relative_to(home))
            if not first_run and escapes_home(rel):
                skipped.add(rel)
                continue
            manifest = manifests.get(rel)
            if not valid_manifest(manifest):  # absent (older record) or damaged: verify by content
                manifest = None
            known = None if first_run or manifest is not None else known_file_check(root, tool, rel)
            if release(path, manifest, known, legacy=first_run):
                removed.append(path)
            elif path.exists() or path.is_symlink():
                kept.add(rel)  # still holds files the user edited or added
        if first_run:
            prune_legacy(home, tool, removed)

        written: list[str] = [rel for rel in sorted(kept) if rel in stages]  # still ours: they keep our merged files
        record["tools"][tool] = written
        files[tool] = manifests = {rel: {} for rel in written}
        record["packs"] = active_packs
        save_record(home, record)  # an interrupted install now resumes as a reinstall, not as foreign files

        # 3. Record what is about to be published, then publish: after a crash the record can only
        #    claim files that are missing or identical, never miss files that were written.
        for rel, (holder, stage, planned) in stages.items():
            dest = home / rel
            if not (dest.exists() or dest.is_symlink()):
                manifests[rel] = planned
                written.append(rel)
                save_record(home, record)
                try:
                    os.replace(stage, dest)
                except OSError as err:
                    raise InstallError(f"could not write {dest} ({err})") from err
            elif rel in kept and stage.is_dir() and dest.is_dir() and not dest.is_symlink():
                add, left = plan_merge(stage, planned, dest, rel)
                skipped.update(left)
                manifests[rel] = add
                save_record(home, record)
                commit_merge(stage, dest, add)
            else:
                skipped.add(rel)
                if rel in written:  # a kept entry that can no longer be merged is the user's now
                    written.remove(rel)
                    manifests.pop(rel, None)
                    save_record(home, record)
    finally:
        for holder, _, _ in stages.values():
            discard(holder)
    dropped = sorted(str(p.relative_to(home)) for p in removed) if not first_run else []
    return {"rules": rules, "written": written, "skipped": sorted(skipped), "removed": len(removed),
            "dropped": [d for d in dropped if d not in written], "first_run": first_run,
            "packs": active_packs}


IMPORT_RE = re.compile(r"^\s*(?:import|from)\s+([A-Za-z_]\w*)", re.MULTILINE)


def install_runtime(home: Path, root: Path = ROOT) -> dict:
    """Copy tools/*.py to ~/.agents/tools. A file already there is replaced only when it is one
    Prompt Base wrote (hash on record) or an earlier release of the same tool; any other file
    with that name is kept and reported. A tool that imports a kept tool stays as it is too,
    because the shipped version may rely on what the older module lacks."""
    _HISTORY.clear()
    record = load_record(home)
    recorded = record.setdefault("runtime", {})
    target = home / ".agents/tools"
    target.mkdir(parents=True, exist_ok=True)
    sources = {src.name: src for src in sorted((root / "tools").glob("*.py"))}
    todo: dict[str, str] = {}  # name -> sha256 of the shipped file, for files that must be written
    kept: list[str] = []
    for name, src in sources.items():
        dest = target / name
        digest = hashlib.sha256(src.read_bytes()).hexdigest()
        if dest.exists() and os.path.samefile(src, dest):
            continue
        if dest.is_symlink() and not dest.exists():
            kept.append(name)
            continue
        if dest.exists():
            current = dest.read_bytes()
            current_digest = hashlib.sha256(current).hexdigest()
            if current_digest == digest:
                recorded[name] = digest
                continue
            ours = recorded.get(name) == current_digest or was_released(root, f"tools/{name}", current)
            if dest.is_symlink() or not ours:
                kept.append(name)
                continue
        todo[name] = digest

    imports = {name: {m + ".py" for m in IMPORT_RE.findall(src.read_text(encoding="utf-8"))} & set(sources)
               for name, src in sources.items()}
    changed = True
    while changed:  # dependents of anything kept are kept, transitively
        changed = False
        for name in list(todo):
            if imports[name] & set(kept):
                kept.append(name)
                del todo[name]
                changed = True

    written: list[str] = []
    for name, digest in todo.items():
        dest = target / name
        holder = Path(tempfile.mkdtemp(prefix=f".{name}.", suffix=".pb-stage", dir=target))
        try:
            shutil.copy2(sources[name], holder / name)
            os.replace(holder / name, dest)
        finally:
            discard(holder)
        recorded[name] = digest
        written.append(name)
    save_record(home, record)
    return {"written": written, "kept": sorted(set(kept))}


def parse_cli_args(args: list[str]) -> tuple[str, str | None] | None:
    if not args or args[0] not in RULES:
        return None
    tool = args[0]
    packs_raw: str | None = None
    i = 1
    while i < len(args):
        if args[i] == "--packs":
            if i + 1 >= len(args):
                return None
            packs_raw = args[i + 1]
            i += 2
        elif args[i].startswith("--packs="):
            packs_raw = args[i].split("=", 1)[1]
            i += 1
        else:
            return None
    return tool, packs_raw


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) == 2 and args[0] == "--check-packs":
        try:
            resolve_packs(args[1], ROOT, [])
        except PackUsageError as err:
            print(f"usage error: {err}", file=sys.stderr)
            return 2
        return 0

    if args == ["--runtime"]:
        try:
            result = install_runtime(Path.home(), ROOT)
        except InstallError as err:
            print(f"refused: {err}", file=sys.stderr)
            return 1
        print(f"shared runtime: {len(result['written'])} file(s) updated in ~/.agents/tools")
        for name in result["kept"]:
            print(f"shared runtime: kept ~/.agents/tools/{name}: it was not written by Prompt Base or you changed it; "
                  "move it aside to receive the shipped version", file=sys.stderr)
        return 0

    parsed = parse_cli_args(args)
    if parsed is None:
        print(f"usage: install.py <{'|'.join(RULES)}> [--packs <list|all|none>] | --runtime", file=sys.stderr)
        return 2
    tool, packs_raw = parsed
    home = Path.home()
    try:
        result = install(tool, home, ROOT, packs=packs_raw)
    except PackUsageError as err:
        print(f"usage error: {err}", file=sys.stderr)
        return 2
    except (InstallError, render_rules.RenderError) as err:
        print(f"refused: {err}", file=sys.stderr)
        return 1
    print(f"{tool}: rules {result['rules']} ({home / RULES[tool]})")
    pack_note = f" (packs: {', '.join(result['packs'])})" if result["packs"] else ""
    print(f"{tool}: installed {len(result['written'])} skills/agents into ~/{skills_dir(tool)}"
          + (f" and ~/{AGENTS_DIRS[tool]}" if tool in AGENTS_DIRS else "") + pack_note)
    if result["first_run"] and result["removed"]:
        print(f"{tool}: removed {result['removed']} paths left by the previous installer")
    for rel in result["dropped"]:
        print(f"{tool}: removed {rel} (no longer in this repo)")
    for rel in result["skipped"]:
        print(f"{tool}: skipped ~/{rel}: it exists and was not installed by Prompt Base", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

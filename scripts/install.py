#!/usr/bin/env python3
"""Install this repo's rules, skills and agents for one tool, touching only what the repo owns.

  install.py <claude|gemini|codex> [--packs <list|all|none>]
  install.py --check-packs <list|all|none>

Every path written is recorded in ~/.agents/prompt_base/installed.json alongside the active pack
selection. A reinstall removes the tool's recorded paths and writes the current set; omitting
--packs preserves the recorded pack selection so automatic reinstalls (e.g. /create-skill) never
drop selected packs. With no record yet for that tool, legacy migration requires both a legacy
Prompt Base footprint and a complete directory match against a known Prompt Base skill tree.
Standard library only. Exit codes: 0 installed, 1 refused (nothing written), 2 usage error.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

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

    workflow_names = set(known_skill_sources(root)) | names(root / "archive/workflows", "*.md")
    if any((home / d / f"{n}.md").exists() for d in LEGACY_WORKFLOW_DIRS[tool] for n in workflow_names):
        return True
    return False


def legacy_migration_paths(home: Path, tool: str, root: Path) -> tuple[list[Path], set[str]]:
    """Return legacy paths to remove and same-name skills to report as preserved."""
    if not has_legacy_footprint(home, tool, root):
        return [], set()

    sources = known_skill_sources(root)
    agent_names = names(root / "agents", "*.md") | names(root / "archive/agents", "*.md")
    workflow_names = set(sources) | names(root / "archive/workflows", "*.md")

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
    paths += [home / d / f"{n}.md" for d in LEGACY_WORKFLOW_DIRS[tool] for n in sorted(workflow_names)]
    tool_home = home / TOOL_HOMES[tool]
    commands = tool_home / "commands"
    if tool == "claude" and commands.is_dir():
        workflows = str(tool_home / "global_workflows") + os.sep
        paths += [c for c in sorted(commands.iterdir()) if c.is_symlink() and os.readlink(c).startswith(workflows)]
    tools_link = tool_home / "tools"
    if tools_link.is_symlink() and os.readlink(tools_link).rstrip("/") == str(home / ".agents/tools"):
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


def install(tool: str, home: Path, root: Path = ROOT, packs: list[str] | str | None = None) -> dict:
    """Install for one tool. Raises InstallError, PackUsageError, or RenderError before writing anything."""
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

    removed = [p for p in owned if remove(p)]
    if first_run:
        prune_legacy(home, tool, removed)

    written = []
    for rel, src in shipped(root, tool, active_packs).items():
        dest = home / rel
        if dest.exists() or dest.is_symlink():
            skipped.add(rel)
            continue
        copy(src, dest, tool)
        written.append(rel)
    record["packs"] = active_packs
    record["tools"][tool] = written
    save_record(home, record)
    dropped = sorted(str(p.relative_to(home)) for p in removed) if not first_run else []
    return {"rules": rules, "written": written, "skipped": sorted(skipped), "removed": len(removed),
            "dropped": [d for d in dropped if d not in written], "first_run": first_run,
            "packs": active_packs}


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

    parsed = parse_cli_args(args)
    if parsed is None:
        print(f"usage: install.py <{'|'.join(RULES)}> [--packs <list|all|none>]", file=sys.stderr)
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

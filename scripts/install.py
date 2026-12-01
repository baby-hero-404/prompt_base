#!/usr/bin/env python3
"""Install this repo's rules, skills and agents for one tool, touching only what the repo owns.

  install.py <claude|gemini|codex>

Every path written is recorded in ~/.agents/prompt_base/installed.json. A reinstall removes the
recorded paths and writes the current set, so a skill dropped from the repo disappears and the
user's own skills, agents and rules stay. With no record yet (first run after the old installer,
which wiped whole folders and copied the repo into each tool home), owned means: names this repo
ships or has archived, our workflow files and their command links, and the exact files the old
blanket copy wrote. A destination that exists but is not owned is skipped, never overwritten.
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


def skills_dir(tool: str) -> str:
    return render_rules.SKILLS_DIRS[tool].removeprefix("~/")


def shipped(root: Path, tool: str) -> dict[str, Path]:
    """Destination (relative to home) -> source, for every skill and agent this repo ships."""
    out = {f"{skills_dir(tool)}/{d.name}": d for d in sorted((root / "skills").iterdir())
           if (d / "SKILL.md").is_file()}
    if tool in AGENTS_DIRS:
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


def legacy_owned(home: Path, tool: str, root: Path) -> list[Path]:
    """Paths the old installer wrote for this tool."""
    skill_names = names(root / "skills") | names(root / "archive/skills")
    agent_names = names(root / "agents", "*.md") | names(root / "archive/agents", "*.md")
    workflow_names = skill_names | names(root / "archive/workflows", "*.md")
    paths = [home / d / n for d in LEGACY_SKILL_DIRS[tool] for n in sorted(skill_names)]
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
        paths += [tool_home / installed / f.relative_to(root / source) for f in sorted((root / source).rglob("*"))
                  if f.is_file() and "__pycache__" not in f.parts]
    for evals in sorted((root / "archive/skills").glob("*/evals")):  # evals that moved with an archived skill
        paths += [tool_home / "evals/golden" / evals.parent.name / f.relative_to(evals)
                  for f in sorted(evals.rglob("*")) if f.is_file()]
    return paths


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
        return {"version": 1, "tools": {}}
    try:
        record = json.loads(path.read_text())
        if not isinstance(record.get("tools"), dict):
            raise ValueError("no 'tools' object")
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


def install(tool: str, home: Path, root: Path = ROOT) -> dict:
    """Install for one tool. Raises InstallError or RenderError before writing anything."""
    record = load_record(home)
    personal_path = home / ".agents/personal.md"
    personal = personal_path.read_text() if personal_path.is_file() else ""
    body = render_rules.render((root / "AGENTS.md").read_text(), tool, personal)
    rules = render_rules.write_block(home / RULES[tool], body)  # refuses broken markers before writing

    first_run = tool not in record["tools"]
    if first_run:
        owned = legacy_owned(home, tool, root)
    else:
        owned = [home / e for e in record["tools"][tool] if isinstance(e, str) and is_safe_entry(e, tool)]
    removed = [p for p in owned if remove(p)]
    if first_run:
        prune_legacy(home, tool, removed)

    written, skipped = [], []
    for rel, src in shipped(root, tool).items():
        dest = home / rel
        if dest.exists() or dest.is_symlink():
            skipped.append(rel)
            continue
        copy(src, dest, tool)
        written.append(rel)
    record["tools"][tool] = written
    save_record(home, record)
    dropped = sorted(str(p.relative_to(home)) for p in removed) if not first_run else []
    return {"rules": rules, "written": written, "skipped": skipped, "removed": len(removed),
            "dropped": [d for d in dropped if d not in written], "first_run": first_run}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1 or args[0] not in RULES:
        print(f"usage: install.py <{'|'.join(RULES)}>", file=sys.stderr)
        return 2
    tool, home = args[0], Path.home()
    try:
        result = install(tool, home)
    except (InstallError, render_rules.RenderError) as err:
        print(f"refused: {err}", file=sys.stderr)
        return 1
    print(f"{tool}: rules {result['rules']} ({home / RULES[tool]})")
    print(f"{tool}: installed {len(result['written'])} skills/agents into ~/{skills_dir(tool)}"
          + (f" and ~/{AGENTS_DIRS[tool]}" if tool in AGENTS_DIRS else ""))
    if result["first_run"] and result["removed"]:
        print(f"{tool}: removed {result['removed']} paths left by the previous installer")
    for rel in result["dropped"]:
        print(f"{tool}: removed {rel} (no longer in this repo)")
    for rel in result["skipped"]:
        print(f"{tool}: skipped ~/{rel}: it exists and was not installed by Prompt Base", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

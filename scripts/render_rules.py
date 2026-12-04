#!/usr/bin/env python3
"""Render AGENTS.md into one tool's global rules file, inside a marked block.

  render_rules.py <claude|gemini|codex> <rules-file> [--source AGENTS.md] [--personal ~/.agents/personal.md]

Only the text between the prompt-base markers is ours. Text outside it is the user's and is kept.
A file without markers is backed up once to <file>.pb-backup; if it is a whole-file copy written by
an older install (recognized by its title line) it is replaced by the block, otherwise the block is
appended. Standard library only. Exit codes: 0 written, 1 refused (nothing written), 2 usage error.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- prompt-base:start -->", "<!-- prompt-base:end -->"
LAYOUT_START, LAYOUT_END = "<!-- layout:start -->", "<!-- layout:end -->"
LEGACY_TITLES = ("# CLAUDE.md - Prompt Base", "# GEMINI.md - Prompt Base", "# AGENTS.md - Prompt Base")
TARGETS = {  # title, home shown in the note, column of the Layout table
    "claude": ("# CLAUDE.md - Prompt Base", "~/.claude", "Claude Code"),
    "gemini": ("# GEMINI.md - Prompt Base", "~/.gemini", "Antigravity"),
    "codex": ("# AGENTS.md - Prompt Base", "~/.codex", "Codex"),
}
SKILLS_DIRS = {"claude": "~/.claude/skills", "gemini": "~/.gemini/config/skills", "codex": "~/.agents/skills"}


class RenderError(Exception):
    """Input that must stop the install for this tool, with nothing written."""


def rewrite_paths(text: str, skills_dir: str) -> str:
    """Point repo-relative tool and skill paths (core and packs) at their installed locations.

    A backticked `skills/<name>/...` or `packs/pack-<p>/skills/<name>/...` path is rewritten too;
    a placeholder like `skills/<name>/` is not.
    """
    for old, new in (("`tools/", "`~/.agents/tools/"), ("python tools/", "python3 ~/.agents/tools/"),
                     ("python3 tools/", "python3 ~/.agents/tools/")):
        text = text.replace(old, new)
    text = re.sub(r"python3 (?:packs/pack-[a-z0-9-]+/)?skills/", f"python3 {skills_dir}/", text)
    text = re.sub(r"python (?:packs/pack-[a-z0-9-]+/)?skills/", f"python {skills_dir}/", text)
    return re.sub(r"`(?:packs/pack-[a-z0-9-]+/)?skills/(?!<)", f"`{skills_dir}/", text)


def layout_for(table: str, column: str) -> str:
    """Keep the What column, the given tool's column and the last column."""
    rows = [r for r in table.strip().splitlines() if r.startswith("|")]
    if len(rows) < 3:
        raise RenderError("Layout block has no table")
    header = [c.strip() for c in rows[0].strip("|").split("|")]
    if column not in header:
        raise RenderError(f"Layout table has no '{column}' column")
    keep = [0, header.index(column), len(header) - 1]
    out = []
    for i, row in enumerate(rows):
        cells = [c.strip() for c in row.strip("|").split("|")]
        if i == 0:
            cells = ["What", "Where", cells[-1]]
        else:
            cells = [cells[k] for k in keep]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def render(source: str, target: str, personal: str = "") -> str:
    if target not in TARGETS:
        raise RenderError(f"unknown target '{target}' (valid: {', '.join(TARGETS)})")
    title, home, column = TARGETS[target]
    for marker in (LAYOUT_START, LAYOUT_END):
        if source.count(marker) != 1:
            raise RenderError(f"source must contain {marker} exactly once")
    head, rest = source.split(LAYOUT_START)
    layout, tail = rest.split(LAYOUT_END)
    heading, _, table = layout.strip().partition("\n")
    lines = head.strip().splitlines()
    if not lines or not lines[0].startswith("# "):
        raise RenderError("source must start with a '# ' title")
    note = (f"> Installed globally at `{home}` by Prompt Base. Applies to every project. "
            "Text between the prompt-base markers is replaced on install; add your own rules outside them.")
    body = f"{title}\n\n{note}\n\n{heading}\n\n{layout_for(table, column)}\n\n{tail.strip()}\n"
    if START in personal or END in personal:
        raise RenderError("personal preferences must not contain the prompt-base markers")
    if personal.strip():
        body +=f"\n## Personal preferences\n\n{personal.strip()}\n"
    return rewrite_paths(body, SKILLS_DIRS[target])


def write_block(path: Path, body: str) -> str:
    """Write body between the markers in path. Returns what happened."""
    block = f"{START}\n{body.rstrip()}\n{END}\n"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(block)
        return "created"
    text = path.read_text()
    starts, ends = text.count(START), text.count(END)
    if starts or ends:
        if starts != 1 or ends != 1 or text.index(START) > text.index(END):
            raise RenderError(f"{path}: broken prompt-base markers (start {starts}, end {ends}); fix them by hand")
        before, rest = text.split(START)
        after = rest.split(END, 1)[1]
        path.write_text(before + block.rstrip("\n") + after if after.strip() else before + block)
        return "updated"
    backup = path.with_name(path.name + ".pb-backup")
    if not backup.exists():
        shutil.copy2(path, backup)
    if text.lstrip().startswith(LEGACY_TITLES):
        path.write_text(block)
        return f"replaced an older install (backup: {backup.name})"
    path.write_text(text.rstrip() + "\n\n" + block)
    return f"appended to your file (backup: {backup.name})"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target")
    parser.add_argument("rules_file", type=Path)
    parser.add_argument("--source", type=Path, default=ROOT / "AGENTS.md")
    parser.add_argument("--personal", type=Path, default=Path("~/.agents/personal.md"))
    args = parser.parse_args(argv)
    if args.target not in TARGETS:
        print(f"error: unknown target '{args.target}' (valid: {', '.join(TARGETS)})", file=sys.stderr)
        return 2
    personal_path = args.personal.expanduser()
    personal = personal_path.read_text() if personal_path.is_file() else ""
    try:
        body = render(args.source.read_text(), args.target, personal)
        result = write_block(args.rules_file.expanduser(), body)
    except RenderError as err:
        print(f"refused: {err}", file=sys.stderr)
        return 1
    print(f"rules for {args.target}: {result} ({args.rules_file})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

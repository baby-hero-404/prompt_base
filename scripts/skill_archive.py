#!/usr/bin/env python3
"""Move a skill or agent to archive/ (out of registry and installs) or bring it back.

  archive <name> [--drop-agent-refs]   skill: refuse while other skills reference it;
                                       agent `skills:` references block too unless dropped
  restore <name>                       skill: move it back; refresh it with /build-skill before use
  archive|restore --agent <name>       agent: refuse while skills or other agents name it;
                                       its row in the Agents table of AGENTS.md (when it has one)
                                       is removed on archive and put back on restore

Uses `git mv` so history follows the files. Trigger cases and golden evals for a skill travel with it.
Exit codes: 0 done, 1 refused, 2 usage error.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from skill_usage import agent_dependencies, dependencies

ROOT = Path(__file__).resolve().parent.parent
CASES = Path("tests/skills/trigger_cases.json")
PARKED = "trigger_cases.json"
EVALS = Path("evals/golden")  # a skill's golden tasks travel with it, parked under archive/skills/<name>/evals/
DOCS = ("ARCHITECTURE.md", "README.md", "docs/skills-guide.md", "docs/ai/PROFILE.md")
RULE_FILES = ("AGENTS.md",)  # single rules source; installs are rendered from it
AGENTS_HEADING = re.compile(r"^## Agents \((\d+)\)$", re.MULTILINE)


def git_mv(root: Path, src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "mv", str(src), str(dst)], cwd=root, check=True)


def drop_agent_refs(root: Path, name: str, agents: list[str]) -> None:
    for agent in agents:
        path = root / "agents" / f"{agent}.md"
        text = path.read_text()
        m = re.search(r"^skills:\s*(.+)$", text, re.MULTILINE)
        kept = [s.strip() for s in m.group(1).split(",") if s.strip() != name]
        path.write_text(text[:m.start(1)] + ", ".join(kept) + text[m.end(1):])
        print(f"dropped '{name}' from agents/{agent}.md skills:")


def park_cases(root: Path, name: str, folder: Path) -> int:
    """Move cases that expect only this skill; strip it from shared cases. Returns cases touched."""
    cases = json.loads((root / CASES).read_text())
    parked, kept = [], []
    for case in cases:
        if name in case.get("expect", []):
            parked.append({"prompt": case["prompt"], "expect": [name]})
            rest = [e for e in case["expect"] if e != name]
            if rest:
                kept.append({**case, "expect": rest})
        else:
            kept.append(case)
    (root / CASES).write_text(json.dumps(kept, indent=2, ensure_ascii=False) + "\n")
    if parked:
        (folder / PARKED).write_text(json.dumps(parked, indent=2, ensure_ascii=False) + "\n")
    return len(parked)


def unpark_cases(root: Path, name: str, folder: Path) -> int:
    parked_file = folder / PARKED
    if not parked_file.exists():
        return 0
    cases = json.loads((root / CASES).read_text())
    by_prompt = {c["prompt"]: c for c in cases}
    parked = json.loads(parked_file.read_text())
    for case in parked:
        if case["prompt"] in by_prompt:
            existing = by_prompt[case["prompt"]]["expect"]
            if name not in existing:
                existing.append(name)
        else:
            cases.append(case)
    (root / CASES).write_text(json.dumps(cases, indent=2, ensure_ascii=False) + "\n")
    parked_file.unlink()
    return len(parked)


def doc_mentions(root: Path, name: str) -> list[str]:
    hits = []
    for rel in DOCS:
        path = root / rel
        if path.exists():
            for number, line in enumerate(path.read_text().splitlines(), 1):
                if re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", line):
                    hits.append(f"{rel}:{number}")
    return hits


def locate_skill(root: Path, name: str) -> tuple[Path | None, str | None]:
    """Return (skill_dir, pack_dir_name_or_None) for skills/ or packs/pack-*/skills/."""
    core = root / "skills" / name
    if (core / "SKILL.md").exists():
        return core, None
    packs_dir = root / "packs"
    if packs_dir.is_dir():
        for pack_dir in sorted(packs_dir.iterdir()):
            cand = pack_dir / "skills" / name
            if pack_dir.is_dir() and pack_dir.name.startswith("pack-") and (cand / "SKILL.md").exists():
                return cand, pack_dir.name
    return None, None


def all_skill_names(root: Path) -> list[str]:
    names = [p.name for p in (root / "skills").iterdir() if (p / "SKILL.md").exists()] if (root / "skills").is_dir() else []
    packs_dir = root / "packs"
    if packs_dir.is_dir():
        for pack_dir in sorted(packs_dir.iterdir()):
            pack_skills = pack_dir / "skills"
            if pack_dir.is_dir() and pack_dir.name.startswith("pack-") and pack_skills.is_dir():
                names.extend(p.name for p in pack_skills.iterdir() if (p / "SKILL.md").exists())
    return names


def archive(root: Path, name: str, drop_agents: bool = False) -> int:
    src, origin_pack = locate_skill(root, name)
    dst = root / "archive" / "skills" / name
    if src is None:
        print(f"error: no skill at skills/{name} or packs/*/skills/{name}", file=sys.stderr)
        return 2
    names = all_skill_names(root)
    refs = dependencies(root, names)[name]
    agents = [r.split(":", 1)[1] for r in refs if r.startswith("agent:")]
    blocking = [r for r in refs if not r.startswith("agent:") or not drop_agents]
    if blocking:
        print(f"refused: '{name}' is still referenced by: {', '.join(blocking)}", file=sys.stderr)
        if agents and not drop_agents:
            print("  agent references can be removed with --drop-agent-refs", file=sys.stderr)
        return 1
    if agents:
        drop_agent_refs(root, name, agents)
    git_mv(root, src, dst)
    if origin_pack:
        (dst / ".origin-pack").write_text(origin_pack + "\n")
    if (root / EVALS / name).is_dir():
        git_mv(root, root / EVALS / name, dst / "evals")
    moved = park_cases(root, name, dst)
    print(f"archived {src.relative_to(root)} -> archive/skills/{name} ({moved} trigger case(s) parked)")
    for hit in doc_mentions(root, name):
        print(f"  update the mention at {hit}")
    print("next: make registry && make verify")
    return 0


def restore(root: Path, name: str) -> int:
    src = root / "archive" / "skills" / name
    if not (src / "SKILL.md").exists():
        print(f"error: no archived skill at archive/skills/{name}", file=sys.stderr)
        return 2
    origin_file = src / ".origin-pack"
    origin_pack = origin_file.read_text().strip() if origin_file.is_file() else ""
    if origin_pack and (root / "packs" / origin_pack).is_dir():
        dst = root / "packs" / origin_pack / "skills" / name
    else:
        dst = root / "skills" / name
    live = [d for d in [root / "skills" / name, *sorted((root / "packs").glob(f"pack-*/skills/{name}"))]
            if (d / "SKILL.md").exists()]  # only a real skill counts as a second active id
    if dst.exists() or live:  # a skill id must stay unique across core and every pack
        print(f"error: {(live or [dst])[0].relative_to(root)} already exists", file=sys.stderr)
        return 2
    restored = unpark_cases(root, name, src)
    if (src / "evals").is_dir():
        git_mv(root, src / "evals", root / EVALS / name)
    if origin_file.is_file():
        origin_file.unlink()
    git_mv(root, src, dst)
    print(f"restored archive/skills/{name} -> {dst.relative_to(root)} ({restored} trigger case(s) back)")
    print("next: refresh it with /build-skill (it was archived because nobody used it, so it may be outdated), "
          "re-add it to agents that need it, then make registry && make verify")
    return 0


def edit_agent_tables(root: Path, name: str, row: str | None) -> str:
    """Remove the agent's table row (row=None) or insert `row`; keep the count in the heading right.
    Returns the removed row."""
    removed = ""
    for rel in RULE_FILES:
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text()
        heading = AGENTS_HEADING.search(text)
        if not heading:
            continue
        next_heading = text.find("\n## ", heading.end())
        section = text[heading.end():next_heading if next_heading != -1 else len(text)]
        if row is None:
            m = re.search(rf"^\| `{re.escape(name)}` \|.*\n", section, re.MULTILINE)
            if not m:
                continue
            removed = m.group(0)
            start = heading.end() + m.start()
            text = text[:start] + text[start + len(removed):]
            delta = -1
        else:
            rows = list(re.finditer(r"^\| `[^`]+` \|.*\n", section, re.MULTILINE))
            at = heading.end() + (rows[-1].end() if rows else 0)
            text = text[:at] + row + text[at:]
            delta = 1
        count = int(heading.group(1)) + delta
        text = text[:heading.start()] + f"## Agents ({count})" + text[heading.end():]
        path.write_text(text)
    return removed


def archive_agent(root: Path, name: str) -> int:
    src, dst = root / "agents" / f"{name}.md", root / "archive" / "agents" / f"{name}.md"
    if not src.exists():
        print(f"error: no agent at agents/{name}.md", file=sys.stderr)
        return 2
    names = [p.stem for p in (root / "agents").glob("*.md")]
    refs = agent_dependencies(root, names)[name]
    if refs:
        print(f"refused: agent '{name}' is still named by: {', '.join(refs)}", file=sys.stderr)
        return 1
    git_mv(root, src, dst)
    row = edit_agent_tables(root, name, None)
    if row:
        (dst.parent / f"{name}.rules-row").write_text(row)
    print(f"archived agents/{name}.md -> archive/agents/{name}.md (rule tables {'updated' if row else 'had no row'})")
    for hit in doc_mentions(root, name):
        print(f"  update the mention at {hit}")
    print("next: make registry && make verify")
    return 0


def restore_agent(root: Path, name: str) -> int:
    src, dst = root / "archive" / "agents" / f"{name}.md", root / "agents" / f"{name}.md"
    if not src.exists():
        print(f"error: no archived agent at archive/agents/{name}.md", file=sys.stderr)
        return 2
    if dst.exists():
        print(f"error: agents/{name}.md already exists", file=sys.stderr)
        return 2
    row_file = src.parent / f"{name}.rules-row"
    if row_file.exists():
        edit_agent_tables(root, name, row_file.read_text())
        row_file.unlink()
    git_mv(root, src, dst)
    print(f"restored archive/agents/{name}.md -> agents/{name}.md; check its skills: list still names live skills, "
          "then make registry && make verify")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("archive", "restore"))
    parser.add_argument("name")
    parser.add_argument("--drop-agent-refs", action="store_true",
                        help="remove the skill from agents' skills: lists instead of refusing")
    parser.add_argument("--agent", action="store_true", help="NAME is an agent, not a skill")
    args = parser.parse_args(argv)
    if args.agent:
        return archive_agent(ROOT, args.name) if args.action == "archive" else restore_agent(ROOT, args.name)
    if args.action == "archive":
        return archive(ROOT, args.name, args.drop_agent_refs)
    return restore(ROOT, args.name)


if __name__ == "__main__":
    sys.exit(main())

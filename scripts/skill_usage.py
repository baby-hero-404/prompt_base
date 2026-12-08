#!/usr/bin/env python3
"""Report how each skill is used, what it costs, and whether to keep, refresh, slim or archive it.

Read-only. Standard library only. Reads local agent logs and prints skill names,
counts and dates only, never conversation text.

Logs read (missing folders are skipped):
  Claude Code   ~/.claude/projects/**/*.jsonl
  Codex         ~/.codex/sessions/**/*.jsonl
  Antigravity   ~/.gemini/antigravity*/brain/*/.system_generated/logs/transcript_full.jsonl

A "use" is a Claude `Skill` tool call, or any tool call that reads an installed
`.../skills/<name>/SKILL.md` (under ~/.claude, ~/.codex, ~/.gemini or ~/.agents).
Reads of this repo's own `skills/<name>/` sources count as maintenance, not use.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

from frontmatter import split_frontmatter

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ("claude", "codex", "antigravity")
SKILL_READ = re.compile(r"(?P<prefix>[\w.~/-]*?)skills/(?P<name>[a-z0-9][a-z0-9-]*)/SKILL\.md")
AGENT_READ = re.compile(r"(?P<prefix>[\w.~/-]*?)agents/(?P<name>[a-z0-9][a-z0-9-]*)\.md")
MARKERS = ("SKILL.md", '"Skill"', '"Agent"', "<command-name>", "agents/")  # cheap pre-filter before json.loads
INSTALLED = re.compile(r"\.(claude|codex|gemini|agents)/")
SLASH = re.compile(r"<command-name>/?([\w:.-]+)</command-name>")
REVIEWED = re.compile(r"^reviewed:(.*)$", re.MULTILINE)
ORDER = ("NEW", "ARCHIVE", "UNUSED-DEPENDED", "REVIEW", "SLIM", "KEEP")
SLIM_TOKENS = 2500


@dataclass(frozen=True)
class Event:
    agent: str
    name: str
    day: date
    kind: str  # use | maintenance | command | agent


@dataclass
class Skill:
    name: str
    description_tokens: int
    body_tokens: int
    reference_tokens: int
    created: date
    reviewed: date
    referenced_by: list[str] = field(default_factory=list)
    uses: Counter = field(default_factory=Counter)
    maintenance: int = 0
    last_used: date | None = None
    recommendation: str = ""


# ---- log collectors ----------------------------------------------------------

def to_day(value: object) -> date | None:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).date()
    except ValueError:
        return None


def skill_reads(agent: str, text: str, day: date) -> list[Event]:
    """Events for SKILL.md and installed agent files read inside one tool call (each name once per call)."""
    found: dict[str, str] = {}
    for m in SKILL_READ.finditer(text):
        kind = "use" if INSTALLED.search(m.group("prefix")) else "maintenance"
        if found.get(m.group("name")) != "use":
            found[m.group("name")] = kind
    events = [Event(agent, name, day, kind) for name, kind in found.items()]
    agents = {m.group("name") for m in AGENT_READ.finditer(text) if INSTALLED.search(m.group("prefix"))}
    return events + [Event(agent, name, day, "agent") for name in agents]


def json_lines(path: Path):
    """Records worth parsing: the first line (for the log's start date) and lines holding a marker."""
    with path.open(errors="ignore") as handle:
        for number, line in enumerate(handle):
            if number and not any(marker in line for marker in MARKERS):
                continue
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if isinstance(record, dict):
                yield record


def collect_claude(home: Path, first_seen: dict[str, date]) -> list[Event]:
    events: list[Event] = []
    for path in (home / ".claude" / "projects").rglob("*.jsonl"):
        for rec in json_lines(path):
            day = to_day(rec.get("timestamp"))
            if not day:
                continue
            first_seen["claude"] = min(first_seen.get("claude", day), day)
            content = (rec.get("message") or {}).get("content")
            if isinstance(content, str):
                events += [Event("claude", n, day, "command") for n in SLASH.findall(content)]
                continue
            for item in content or []:
                if not isinstance(item, dict):
                    continue
                if item.get("type") == "text":
                    events += [Event("claude", n, day, "command") for n in SLASH.findall(item.get("text", ""))]
                if item.get("type") != "tool_use":
                    continue
                payload = item.get("input") or {}
                if item.get("name") == "Skill" and payload.get("skill"):
                    events.append(Event("claude", str(payload["skill"]), day, "use"))
                elif item.get("name") == "Agent" and payload.get("subagent_type"):
                    events.append(Event("claude", str(payload["subagent_type"]), day, "agent"))
                else:
                    events += skill_reads("claude", json.dumps(payload), day)
    return events


def collect_codex(home: Path, first_seen: dict[str, date]) -> list[Event]:
    events: list[Event] = []
    for path in (home / ".codex" / "sessions").rglob("*.jsonl"):
        for rec in json_lines(path):
            day = to_day(rec.get("timestamp"))
            if not day:
                continue
            first_seen["codex"] = min(first_seen.get("codex", day), day)
            payload = rec.get("payload")
            if isinstance(payload, dict) and payload.get("type") in {"function_call", "custom_tool_call"}:
                text = payload.get("arguments") or payload.get("input") or ""
                events += skill_reads("codex", text if isinstance(text, str) else json.dumps(text), day)
    return events


def collect_antigravity(home: Path, first_seen: dict[str, date]) -> list[Event]:
    events: list[Event] = []
    pattern = "antigravity*/brain/*/.system_generated/logs/transcript_full.jsonl"
    for path in (home / ".gemini").glob(pattern):
        for rec in json_lines(path):
            day = to_day(rec.get("created_at"))
            if not day:
                continue
            first_seen["antigravity"] = min(first_seen.get("antigravity", day), day)
            for call in rec.get("tool_calls") or []:
                events += skill_reads("antigravity", json.dumps(call), day)
    return events


# ---- skill inventory -----------------------------------------------------------

def git_date(args: list[str], root: Path) -> date | None:
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=False).stdout.split()
    return date.fromisoformat(out[0]) if out else None


def review_date(skill_dir: Path, root: Path = ROOT) -> date:
    """`reviewed:` from frontmatter, else the last change (today if there are uncommitted edits)."""
    text = (skill_dir / "SKILL.md").read_text(errors="ignore")
    frontmatter = split_frontmatter(text) or ""
    m = REVIEWED.search(frontmatter)
    if m:
        return date.fromisoformat(m.group(1).strip().strip("'\""))  # ValueError on a malformed date is intended
    rel = str(skill_dir.relative_to(root))
    dirty = subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=root,
                           capture_output=True, text=True, check=False).stdout.strip()
    if dirty:
        return date.today()
    return git_date(["log", "-1", "--format=%cs", "--", rel], root) or date.today()


def mention_pattern(name: str, noun: str) -> re.Pattern:
    """Hyphenated names are distinctive: any whole-word mention counts. Plain words
    ("architecture", "debugger") count only as `name` or "name <noun>"."""
    if "-" in name:
        return re.compile(rf"(?<![\w-]){re.escape(name)}(?![\w-])")
    return re.compile(rf"`{re.escape(name)}`|\b{re.escape(name)}\s+{noun}\b", re.IGNORECASE)


def iter_skill_md_files(root: Path) -> list[tuple[str, Path]]:
    """Return (skill_name, md_path) across skills/ and packs/pack-*/skills/."""
    out: list[tuple[str, Path]] = []
    if (root / "skills").is_dir():
        for p in (root / "skills").rglob("*.md"):
            out.append((p.relative_to(root / "skills").parts[0], p))
    if (root / "packs").is_dir():
        for pack_dir in sorted((root / "packs").iterdir()):
            pack_skills = pack_dir / "skills"
            if pack_dir.is_dir() and pack_dir.name.startswith("pack-") and pack_skills.is_dir():
                for p in pack_skills.rglob("*.md"):
                    out.append((p.relative_to(pack_skills).parts[0], p))
    return out


def dependencies(root: Path, names: list[str]) -> dict[str, list[str]]:
    """Who references each skill: agent `skills:` lists, agent bodies, other skills."""
    refs: dict[str, set[str]] = defaultdict(set)
    for agent in (root / "agents").glob("*.md"):
        m = re.search(r"^skills:\s*(.+)$", agent.read_text(errors="ignore"), re.MULTILINE)
        for name in (s.strip() for s in (m.group(1).split(",") if m else [])):
            refs[name].add(f"agent:{agent.stem}")
    # Agent bodies (below the frontmatter) count separately: --drop-agent-refs only edits `skills:` lines.
    sources = [(f"agent-text:{p.stem}", p) for p in (root / "agents").glob("*.md")]
    sources += [(f"skill:{name}", p) for name, p in iter_skill_md_files(root)]
    patterns = {name: mention_pattern(name, "skill") for name in names}
    for label, path in sources:
        text = path.read_text(errors="ignore")
        if label.startswith("agent-text:"):
            text = text.split("---", 2)[-1] if text.startswith("---") else text
        for name in names:
            if label != f"skill:{name}" and patterns[name].search(text):
                refs[name].add(label)
    return {name: sorted(refs[name]) for name in names}


def agent_dependencies(root: Path, names: list[str]) -> dict[str, list[str]]:
    """Who references each agent: skills and other agents. The Agents table in
    the rule files lists every agent and is maintained by the archive tool, so it is not a dependency."""
    refs: dict[str, set[str]] = defaultdict(set)
    sources = [(f"skill:{name}", p) for name, p in iter_skill_md_files(root)]
    sources += [(f"agent:{p.stem}", p) for p in (root / "agents").glob("*.md")]
    patterns = {name: mention_pattern(name, "agent") for name in names}
    for label, path in sources:
        text = path.read_text(errors="ignore")
        for name in names:
            if label != f"agent:{name}" and patterns[name].search(text):
                refs[name].add(label)
    return {name: sorted(refs[name]) for name in names}


@dataclass
class Agent:
    name: str
    description_tokens: int
    body_tokens: int
    created: date
    referenced_by: list[str] = field(default_factory=list)
    uses: int = 0
    recommendation: str = ""


def agent_inventory(root: Path) -> dict[str, Agent]:
    registry = json.loads((root / "registry.min.json").read_text())
    agents: dict[str, Agent] = {}
    for entry in registry["agents"]:
        path = root / entry["path"]
        created = git_date(["log", "--reverse", "--format=%cs", "--", entry["path"]], root) or date.today()
        agents[entry["name"]] = Agent(entry["name"], len(entry["description"]) // 4,
                                      len(path.read_text(errors="ignore")) // 4, created)
    for name, refs in agent_dependencies(root, list(agents)).items():
        agents[name].referenced_by = refs
    return agents


def classify_agent(agent: Agent, today: date, days: int) -> str:
    if (today - agent.created).days < days:
        return "NEW"
    if agent.uses:
        return "KEEP"
    return "UNUSED-DEPENDED" if agent.referenced_by else "ARCHIVE"


def inventory(root: Path) -> dict[str, Skill]:
    registry = json.loads((root / "registry.min.json").read_text())
    skills: dict[str, Skill] = {}
    for entry in registry["skills"]:
        folder = root / entry["path"]
        body = (folder / "SKILL.md").read_text(errors="ignore")
        refs = sum(len(p.read_text(errors="ignore")) for p in folder.rglob("*.md") if p.name != "SKILL.md")
        rel = str(folder.relative_to(root))
        created = git_date(["log", "--reverse", "--format=%cs", "--", rel], root) or date.today()
        skills[entry["name"]] = Skill(entry["name"], len(entry["description"]) // 4, len(body) // 4,
                                      refs // 4, created, review_date(folder, root))
    for name, refs in dependencies(root, list(skills)).items():
        skills[name].referenced_by = refs
    return skills


# ---- analysis ------------------------------------------------------------------

def classify(skill: Skill, today: date, days: int, stale_days: int) -> str:
    used = sum(skill.uses.values())
    if (today - skill.created).days < days:
        return "NEW"
    if not used:
        return "UNUSED-DEPENDED" if skill.referenced_by else "ARCHIVE"
    if (today - skill.reviewed).days > stale_days:
        return "REVIEW"
    if skill.body_tokens > SLIM_TOKENS:
        return "SLIM"
    return "KEEP"


def analyse(skills: dict[str, Skill], events: list[Event], today: date, days: int,
            stale_days: int) -> tuple[Counter, Counter]:
    since = today - timedelta(days=days)
    unknown: Counter = Counter()
    agent_uses: Counter = Counter()
    for e in events:
        if e.day < since:
            continue
        if e.kind == "agent":
            agent_uses[e.name] += 1
        elif e.name in skills:
            skill = skills[e.name]
            if e.kind == "maintenance":
                skill.maintenance += 1
            elif e.kind in {"use", "command"}:  # a slash run (/name) of a skill is a use
                skill.uses[e.agent] += 1
                skill.last_used = max(skill.last_used or e.day, e.day)
        elif e.kind == "use":
            unknown[e.name] += 1
    for skill in skills.values():
        skill.recommendation = classify(skill, today, days, stale_days)
    return unknown, agent_uses


def unknown_status(root: Path, names: list[str]) -> dict[str, str]:
    """Why a loaded name is not in skills/: archived here, removed in git (with date), or external."""
    status = {}
    for name in names:
        if (root / "archive" / "skills" / name / "SKILL.md").exists():
            status[name] = "archived"
        elif removed := git_date(["log", "-1", "--diff-filter=D", "--format=%cs", "--",
                                  f"skills/{name}/SKILL.md"], root):
            status[name] = f"removed {removed}"
        else:
            status[name] = "external"
    return status


def held_by_unused_agents(skills: dict[str, Skill], agent_uses: Counter) -> list[str]:
    """UNUSED-DEPENDED skills whose every referrer is an agent nobody used: archive candidates."""
    def unused_agent(ref: str) -> bool:
        kind, _, name = ref.partition(":")
        return kind in {"agent", "agent-text"} and not agent_uses[name]

    return sorted(s.name for s in skills.values() if s.recommendation == "UNUSED-DEPENDED"
                  and all(unused_agent(r) for r in s.referenced_by))


def render(skills: dict[str, Skill], agents: dict[str, Agent], unknown: Counter,
           agent_uses: Counter, first_seen: dict[str, date], today: date, days: int, stale_days: int,
           status: dict[str, str] | None = None) -> str:
    status = status or {}
    since = today - timedelta(days=days)
    rows = sorted(skills.values(), key=lambda s: (ORDER.index(s.recommendation), -sum(s.uses.values()), s.name))
    counts = Counter(s.recommendation for s in rows)
    archive_tokens = sum(s.description_tokens for s in rows if s.recommendation == "ARCHIVE")
    history = ", ".join(f"{a} from {first_seen[a]}" for a in AGENTS if a in first_seen) or "no logs found"
    short = [a for a in AGENTS if a in first_seen and first_seen[a] > since]
    out = [f"# Skill usage report ({today})", "",
           f"- Window: last {days} days (since {since}); stale after {stale_days} days without review.",
           f"- Log history: {history}."]
    if short or not first_seen:
        out.append(f"- **Provisional:** history shorter than the window for: {', '.join(short) or 'all agents'}.")
    out += [f"- Skills: {len(rows)}; every session loads ~{sum(s.description_tokens for s in rows)} description tokens.",
            "- Recommendations: " + ", ".join(f"{k} {counts[k]}" for k in ORDER if counts[k]) + ".",
            f"- Archiving every ARCHIVE row saves ~{archive_tokens} tokens per session (descriptions only)."]
    held = held_by_unused_agents(skills, agent_uses)
    if held:
        out.append("- UNUSED-DEPENDED held up only by unused agents (archive with `DROP_AGENT_REFS=1`): "
                   + ", ".join(held) + ".")
    out += ["",
            "| Skill | Uses | Claude | Codex | Antigravity | Last used | Maint. reads | Desc tok | SKILL.md tok "
            "| Refs tok | Reviewed | Referenced by | Recommendation |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    def label(ref: str) -> str:  # show how often a referencing agent was itself used
        return f"{ref} ({agent_uses[ref[6:]]} uses)" if ref.startswith("agent:") else ref

    for s in rows:
        refs = ", ".join(label(r) for r in s.referenced_by[:3])
        refs += f" +{len(s.referenced_by) - 3}" if len(s.referenced_by) > 3 else ""
        out.append(f"| {s.name} | {sum(s.uses.values())} | {s.uses['claude']} | {s.uses['codex']} "
                   f"| {s.uses['antigravity']} | {s.last_used or '–'} | {s.maintenance} | {s.description_tokens} "
                   f"| {s.body_tokens} | {s.reference_tokens} | {s.reviewed} | {refs or '–'} | {s.recommendation} |")
    out += ["", "## Agents", "",
            f"Every Claude Code session lists all {len(agents)} agents (~{sum(a.description_tokens for a in agents.values())} "
            "description tokens). The Agents table in the rule files is maintained by the archive tool and is not "
            "counted as a reference.", "",
            "| Agent | Uses | Desc tok | Body tok | Referenced by | Recommendation |", "|---|---|---|---|---|---|"]
    for a in sorted(agents.values(), key=lambda a: (ORDER.index(a.recommendation), -a.uses, a.name)):
        out.append(f"| {a.name} | {a.uses} | {a.description_tokens} | {a.body_tokens} "
                   f"| {', '.join(a.referenced_by) or '–'} | {a.recommendation} |")
    others = [f"`{n}` {c}" for n, c in agent_uses.most_common() if n not in agents]
    out += ["", "Other agents used (built in or external): " + (", ".join(others) or "none") + "."]
    out += ["", "## Loaded names not in `skills/` (renamed, archived, or external)", ""]
    out += [f"- `{name}`: {n} ({status.get(name, 'external')})" for name, n in unknown.most_common()] or ["- none"]
    out += ["", "## Meaning", "",
            "- **NEW**: younger than the window; judge later.",
            "- **ARCHIVE**: no use in the window and nothing references it: `make skill-archive SKILL=<name>` after review.",
            "- **UNUSED-DEPENDED**: no use, but an agent or another skill names it. If the only references are "
            "agents with 0 uses, or passing mentions, drop the reference and archive.",
            "- **REVIEW**: used but not reviewed within the stale limit: refresh with `/build-skill`.",
            f"- **SLIM**: used and SKILL.md above ~{SLIM_TOKENS} tokens: move detail into references.",
            "- **KEEP**: used, fresh, lean.",
            "- Agents: ARCHIVE with `make agent-archive AGENT=<name>`; UNUSED-DEPENDED agents are still named by a "
            "skill or another agent.", "",
            "Counts are skill loads, not proof the agent followed the skill. Antigravity and Codex count reads "
            "of installed SKILL.md files; skills preloaded by an agent's `skills:` list leave no separate trace."]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=90, help="usage window in days (default 90)")
    parser.add_argument("--stale-days", type=int, default=180, help="review age that counts as stale (default 180)")
    parser.add_argument("--home", type=Path, default=Path.home(), help="home folder holding the agent logs")
    parser.add_argument("--out", type=Path, help="write the Markdown report here instead of stdout")
    parser.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    args = parser.parse_args(argv)

    today = date.today()
    first_seen: dict[str, date] = {}
    events = (collect_claude(args.home, first_seen) + collect_codex(args.home, first_seen)
              + collect_antigravity(args.home, first_seen))
    skills = inventory(ROOT)
    agents = agent_inventory(ROOT)
    unknown, agent_uses = analyse(skills, events, today, args.days, args.stale_days)
    for agent in agents.values():
        agent.uses = agent_uses[agent.name]
        agent.recommendation = classify_agent(agent, today, args.days)
    status = unknown_status(ROOT, list(unknown))

    if args.json:
        data = [{**asdict(s), "uses": dict(s.uses)} for s in skills.values()]
        print(json.dumps({"date": str(today), "days": args.days, "first_seen": first_seen, "skills": data,
                          "agent_details": [asdict(a) for a in agents.values()],
                          "agents": dict(agent_uses), "unknown": dict(unknown),
                          "unknown_status": status,
                          "held_by_unused_agents": held_by_unused_agents(skills, agent_uses)},
                         indent=2, default=str))
        return 0
    report = render(skills, agents, unknown, agent_uses, first_seen, today, args.days,
                    args.stale_days, status)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(report)
        print(f"wrote {args.out}")
    else:
        print(report, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())

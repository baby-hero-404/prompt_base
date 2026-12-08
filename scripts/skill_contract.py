#!/usr/bin/env python3
"""Static contract validator for skills under skills/ and packs/*/skills/."""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

from frontmatter import split_frontmatter

try:
    import yaml
except ImportError:
    yaml = None


IMPERATIVE_RE = re.compile(
    r"\b(?:apply|use|run|invoke|call|delegate(?:\s+to)?|follow|trigger|start|execute|switch\s+to)\b",
    re.IGNORECASE,
)
USER_DIRECTED_RE = re.compile(
    r"(?:\b(?:tell|ask)\s+the\s+user\s+to\b|\bthe\s+user\s+(?:can\s+)?runs?\b"
    r"|\bonly\s+for\s+projects\s+that\s+ran\b|\b(?:suggest|mention)\s+`?[/$][a-z0-9-]+)",
    re.IGNORECASE,
)
# Skills are called as /name (Claude Code, Antigravity) or $name (Codex).
SLASH_REF_RE = re.compile(r"(?:^|[\s`(])[/$]([a-z0-9-]+)(?=[\s`),.;:!?]|$)")
BARE_SLASH_STEP_RE = re.compile(r"(?:(?:[-+*]|\d+[.)])\s+)?`?[/$][a-z0-9-]+`?")
SKILL_REF_RE = re.compile(r"(?<![\w-])([a-z0-9][a-z0-9-]*)`?\s+(skill|agent)\b", re.IGNORECASE)
POSSESSIVE_SKILL_RE = re.compile(r"(?<![\w-])([a-z0-9][a-z0-9-]*)`?\s+skill's\b", re.IGNORECASE)
PACK_PATH_RE = re.compile(r"\bpacks/(pack-[a-z0-9-]+)/skills/([a-z0-9-]+)(?![\w-])")
LIST_CONTINUATION_RE = re.compile(r"[\s`]*(?:[,/]|\bor\b|\band\b)\s*`?[/$][a-z0-9-]+`?")
FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})(.*)$")


def extract_clean_content(content: str) -> str:
    """Remove YAML frontmatter, fenced code blocks, and contract:ignore blocks."""
    body = content
    if body.startswith("---"):
        end_fm = body.find("---", 3)
        if end_fm != -1:
            body = body[end_fm + 3 :]
    lines = []
    fence = ""
    for line in body.splitlines():
        match = FENCE_RE.match(line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
        elif match:
            fence = match[1]
        else:
            lines.append(line)
    return re.sub(
        r"<!--\s*contract:ignore\s*-->.*?<!--\s*/contract:ignore\s*-->",
        "",
        "\n".join(lines),
        flags=re.DOTALL,
    )


def parse_frontmatter(content: str) -> dict:
    """Parse YAML frontmatter using PyYAML when available, else simple fallback."""
    fm_str = split_frontmatter(content)
    if fm_str is None:
        return {}
    if yaml is not None:
        try:
            loaded = yaml.safe_load(fm_str)
            return loaded if isinstance(loaded, dict) else {}
        except yaml.YAMLError:
            return {}
    meta: dict[str, object] = {}
    for line in fm_str.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            val = v.strip().strip('"').strip("'")
            if val.lower() == "true":
                meta[k.strip()] = True
            elif val.lower() == "false":
                meta[k.strip()] = False
            else:
                meta[k.strip()] = val
    return meta


def iter_skill_dirs(root_dir: Path) -> list[tuple[str, Path]]:
    """Yield (pack_name, skill_dir) for skills/ ('core') and packs/pack-*/skills/."""
    found: list[tuple[str, Path]] = []
    skills_dir = root_dir / "skills"
    if skills_dir.is_dir():
        for skill_dir in sorted(skills_dir.iterdir()):
            if skill_dir.is_dir() and (skill_dir / "SKILL.md").is_file():
                found.append(("core", skill_dir))
    for skill_md in sorted((root_dir / "packs").glob("pack-*/skills/*/SKILL.md")):
        if skill_md.is_file():
            found.append((skill_md.parents[2].name, skill_md.parent))
    return found


def agent_directed_text(clause: str) -> str:
    """The clause without the user-directed instruction. "Tell the user to run /x" exempts /x only:
    anything the agent is told to do around it, with or without a comma, is still checked."""
    match = USER_DIRECTED_RE.search(clause)
    if not match:
        return clause
    tail = clause[match.start():]
    refs = [m for m in (SLASH_REF_RE.search(tail), SKILL_REF_RE.search(tail)) if m]
    rest = tail[min(refs, key=lambda m: m.start()).end():] if refs else ""
    while (more := LIST_CONTINUATION_RE.match(rest)):  # "/a / /b" or "/a or /b": the same user instruction
        rest = rest[more.end():]
    return clause[:match.start()] + " " + rest


def find_nesting_violations(
    skill_name: str, clean_body: str, user_invoked: set[str]
) -> list[str]:
    """Return nested user-invoked skill violations found in clean_body."""
    violations: list[str] = []
    for raw_line in clean_body.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        bare_step = BARE_SLASH_STEP_RE.fullmatch(line)
        clauses = [line] if bare_step else re.split(r";\s+|(?<=[.!?])\s+", line)
        for clause in (agent_directed_text(raw) for raw in clauses):
            if not (bare_step or IMPERATIVE_RE.search(clause)):
                continue
            possessives = {m[1].lower() for m in POSSESSIVE_SKILL_RE.finditer(clause)}
            candidates = set(SLASH_REF_RE.findall(clause))
            candidates.update(
                name.lower() for name, kind in SKILL_REF_RE.findall(clause)
                if kind.lower() == "skill" and name.lower() not in possessives
            )
            violations.extend(sorted((candidates & user_invoked) - {skill_name}))
    return violations


def validate_contracts(root_dir: Path) -> tuple[list[str], list[str]]:
    """Validate skill contracts under root_dir. Returns (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []

    skill_entries = iter_skill_dirs(root_dir)
    skill_packs: dict[str, str] = {}
    user_invoked: set[str] = set()
    parsed: list[tuple[str, Path, dict, str]] = []

    for pack_name, skill_dir in skill_entries:
        content = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        fm = parse_frontmatter(content)
        skill_id = skill_dir.name
        if skill_id in skill_packs:
            errors.append(f"ERROR: Duplicate skill '{skill_id}' in {skill_packs[skill_id]} and {pack_name}.")
        skill_packs[skill_id] = pack_name
        if fm.get("disable-model-invocation") is True:
            user_invoked.add(skill_id)
        parsed.append((pack_name, skill_dir, fm, content))

    valid_agents: set[str] = set()
    registry_path = root_dir / "registry.min.json"
    if registry_path.is_file():
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        for agent in registry.get("agents", []):
            valid_agents.add(agent["name"])

    for pack_name, skill_dir, fm, content in parsed:
        raw_tools = fm.get("allowed-tools", "")
        allowed_tools = (
            {p.strip() for p in str(raw_tools).split(",") if p.strip()} if raw_tools else set()
        )
        clean_content = extract_clean_content(content)

        # 1. Backticked repo paths
        for p in re.findall(r"`([a-zA-Z0-9_\-\./]+/[a-zA-Z0-9_\-\.]+)`", clean_content):
            if p.startswith("http") or "<" in p or ">" in p:
                continue
            if not (root_dir / p).exists() and not (skill_dir / p).exists():
                errors.append(f"ERROR: Path `{p}` referenced in {skill_dir.name} does not exist.")

        # 2. Referenced skills/agents + install-scope pack boundaries
        required_skills = set(PACK_PATH_RE.findall(clean_content))
        for target in SLASH_REF_RE.findall(clean_content):
            if target in skill_packs:
                required_skills.add((skill_packs[target], target))
        for ref_name, ref_type in SKILL_REF_RE.findall(clean_content):
            ref_lower = ref_name.lower()
            if ref_type.lower() == "skill":
                if ref_lower in skill_packs:
                    required_skills.add((skill_packs[ref_lower], ref_lower))
                elif "-" in ref_lower:
                    errors.append(
                        f"ERROR: Dangling reference to skill '{ref_lower}' in {skill_dir.name}."
                    )
            elif ref_type.lower() == "agent":
                if "-" in ref_lower and ref_lower not in valid_agents:
                    errors.append(
                        f"ERROR: Dangling reference to agent '{ref_lower}' in {skill_dir.name}."
                    )
        for target_pack, target in sorted(required_skills):
            if target_pack in {"core", pack_name}:
                continue
            if pack_name == "core":
                errors.append(
                    f"ERROR: Core skill '{skill_dir.name}' has required reference to pack skill '{target}' ({target_pack})."
                )
            else:
                errors.append(
                    f"ERROR: Pack skill '{skill_dir.name}' ({pack_name}) has required cross-pack reference to '{target}' ({target_pack})."
                )

        # 3. Non-nesting invariant
        for target in find_nesting_violations(skill_dir.name, clean_content, user_invoked):
            errors.append(
                f"ERROR: Non-nesting violation in {skill_dir.name}: delegates to user-invoked skill '{target}'."
            )

        # 4. Named CLIs
        for optional, cli in re.findall(r"(?i)(Optional)?\s*CLI:\s*([a-zA-Z0-9_-]+)", clean_content):
            if not shutil.which(cli):
                if optional:
                    warnings.append(
                        f"WARN: Optional CLI '{cli}' not found in environment ({skill_dir.name})."
                    )
                else:
                    errors.append(
                        f"ERROR: Required CLI '{cli}' not found in environment ({skill_dir.name})."
                    )

        # 5. Body-instructed tools
        for t in re.findall(r"use (?:the )?([A-Z][a-zA-Z/]+) tool", clean_content):
            if t not in allowed_tools:
                errors.append(
                    f"ERROR: Body-instructed tool '{t}' not in allowed-tools of {skill_dir.name}."
                )

    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if "--root" in args:
        idx = args.index("--root")
        root_dir = Path(args[idx + 1]).resolve()
    else:
        root_dir = Path(__file__).resolve().parent.parent

    if not (root_dir / "registry.min.json").exists():
        print("registry.min.json not found")
        return 1

    errors, warnings = validate_contracts(root_dir)
    for w in warnings:
        print(w)
    for e in errors:
        print(e)

    if errors:
        print(f"\nContract validation failed with {len(errors)} errors and {len(warnings)} warnings.")
        return 1
    print(f"\nContract validation passed! ({len(warnings)} warnings)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

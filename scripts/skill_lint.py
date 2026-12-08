#!/usr/bin/env python3
import sys
import json
import yaml
from datetime import date
from pathlib import Path

from frontmatter import body_after_frontmatter, split_frontmatter
from skill_usage import review_date

KNOWN_TOOLS = {"Read", "Write", "Edit", "Glob", "Grep", "Bash", "Agent", "RunCommand", "CreateFile"}
STALE_DAYS = 180  # same default as skill_usage.py --stale-days

def lint_skill(skill_dir, registry_data, pre_gen=False):
    errors = []
    warnings = []
    
    skill_md = skill_dir / 'SKILL.md'
    if not skill_md.exists():
        return [f"Missing SKILL.md in {skill_dir.name}"], []

    with open(skill_md, 'r') as f:
        content = f.read()

    frontmatter_str = split_frontmatter(content)
    if frontmatter_str is None:
        if not content.startswith('---'):
            return [f"Missing YAML frontmatter in {skill_dir.name}"], []
        return [f"Unclosed YAML frontmatter in {skill_dir.name}"], []

    try:
        fm = yaml.safe_load(frontmatter_str)
    except yaml.YAMLError as e:
        return [f"Invalid YAML in {skill_dir.name}: {e}"], []
    if not isinstance(fm, dict):
        return [f"Frontmatter must be a mapping in {skill_dir.name}"], []

    name = fm.get('name')
    if name != skill_dir.name:
        errors.append(f"Name '{name}' does not match folder '{skill_dir.name}'")

    description = fm.get('description', '')
    if 'TODO' in description:
        errors.append(f"Description contains TODO in {skill_dir.name}")
    if len(description) < 20:
        errors.append(f"Description too short (<20 chars) in {skill_dir.name}")
    
    if "Triggers on" not in description and "Use when" not in description:
        errors.append(f"Description missing 'Triggers on' or 'Use when' in {skill_dir.name}")

    allowed_tools = fm.get('allowed-tools', '')
    if allowed_tools:
        tools = [t.strip() for t in allowed_tools.split(',')]
        for t in tools:
            if t not in KNOWN_TOOLS:
                errors.append(f"Unknown tool '{t}' in allowed-tools of {skill_dir.name}")

    body = body_after_frontmatter(content).strip()
    lines = body.split('\n')
    
    if len(lines) > 300:
        errors.append(f"Body > 300 lines ({len(lines)}) in {skill_dir.name}")
    elif len(lines) > 150:
        warnings.append(f"Body > 150 lines ({len(lines)}) in {skill_dir.name}")

    try:
        reviewed = review_date(skill_dir, skill_dir.parent.parent)
    except ValueError:
        errors.append(f"'reviewed' must be a YYYY-MM-DD date in {skill_dir.name}")
    else:
        age = (date.today() - reviewed).days
        if age > STALE_DAYS:
            warnings.append(f"Not reviewed for {age} days (since {reviewed}) in {skill_dir.name}: "
                            "refresh with /build-skill, then set reviewed:")

    if not pre_gen:
        found = False
        for skill in registry_data.get('skills', []):
            if skill.get('name') == name:
                found = True
                if skill.get('description') != description:
                    errors.append(f"Description mismatch with registry.min.json for {skill_dir.name}")
                break
                
        if not found:
            errors.append(f"Skill {skill_dir.name} missing from registry.min.json")
        
    return errors, warnings

def main():
    pre_gen = '--pre-gen' in sys.argv
    root_dir = Path(__file__).resolve().parent.parent
    skills_dir = root_dir / 'skills'
    registry_path = root_dir / 'registry.min.json'
    
    with open(registry_path, 'r') as f:
        registry_data = json.load(f)
        
    total_errors = 0
    total_warnings = 0
    
    skill_dirs = []
    if skills_dir.exists():
        for skill_dir in sorted(skills_dir.iterdir()):
            if not skill_dir.is_dir():
                continue
            if skill_dir.name in {"core", "custom", "tech", "process"}:
                continue
            skill_dirs.append(skill_dir)

    packs_dir = root_dir / 'packs'
    if packs_dir.is_dir():
        for pack_dir in sorted(packs_dir.iterdir()):
            pack_skills = pack_dir / 'skills'
            if pack_dir.is_dir() and pack_dir.name.startswith('pack-') and pack_skills.is_dir():
                for skill_dir in sorted(pack_skills.iterdir()):
                    if skill_dir.is_dir():
                        skill_dirs.append(skill_dir)

    for skill_dir in skill_dirs:
        errs, warns = lint_skill(skill_dir, registry_data, pre_gen)
        for w in warns:
            print(f"WARN: {w}")
            total_warnings += 1
        for e in errs:
            print(f"ERROR: {e}")
            total_errors += 1
                
    if total_errors > 0:
        print(f"Lint failed with {total_errors} errors and {total_warnings} warnings.")
        sys.exit(1)
    else:
        print(f"Lint passed with {total_warnings} warnings.")
        sys.exit(0)

if __name__ == '__main__':
    main()

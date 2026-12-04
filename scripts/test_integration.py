import os
import sys
from pathlib import Path

def test_integration():
    print("🧪 Testing Prompt Base Global Integration...\n")
    
    # The project root is the parent of the scripts/ directory
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    print(f"📁 Project root: {project_root}")
    
    # 1. Rules: AGENTS.md is the single source; CLAUDE.md only imports it (installs are rendered)
    print("\n--- 1. Rules ---")
    agents_md = os.path.join(project_root, "AGENTS.md")
    claude_md = os.path.join(project_root, "CLAUDE.md")
    if not os.path.exists(agents_md):
        print("❌ Missing rules source: AGENTS.md")
        sys.exit(1)
    with open(claude_md) as f:
        if f.read().strip() != "@AGENTS.md":
            print("❌ CLAUDE.md must contain only @AGENTS.md")
            sys.exit(1)
    if os.path.exists(os.path.join(project_root, "GEMINI.md")):
        print("❌ GEMINI.md is rendered at install; do not keep a copy in the repo")
        sys.exit(1)
    print("✅ AGENTS.md is the rules source; CLAUDE.md imports it")

    # 3. Verify skills (core and optional packs)
    print("\n--- 3. Skills ---")
    root = Path(project_root)
    if not (root / "skills").is_dir():
        print("❌ Missing skill directory: skills/")
        sys.exit(1)
    core = {p.parent.relative_to(root).as_posix(): "core"
            for p in (root / "skills").glob("*/SKILL.md") if p.is_file()}
    packed = {p.parent.relative_to(root).as_posix(): p.parents[2].name.removeprefix("pack-")
              for p in (root / "packs").glob("pack-*/skills/*/SKILL.md") if p.is_file()}
    print(f"✅ Found {len(core)} core and {len(packed)} optional pack skills")
    
    # 4. Agents are optional (task-shaped subagents only)
    print("\n--- 4. Agents ---")
    agents_dir = os.path.join(project_root, "agents")
    agents = [f for f in os.listdir(agents_dir) if f.endswith(".md")] if os.path.isdir(agents_dir) else []
    print(f"✅ {len(agents)} agent(s)")
    
    # 5. Verify Registry
    print("\n--- 5. Registry ---")
    registry_path = os.path.join(project_root, "registry.min.json")
    if os.path.exists(registry_path):
        import json
        with open(registry_path, "r") as f:
            registry = json.load(f)
        
        skills = registry.get("skills", [])
        registered = {skill["path"]: skill.get("pack") for skill in skills}
        if len(registered) != len(skills) or registered != (core | packed):
            print("❌ Registry paths or pack membership do not match the skill tree")
            sys.exit(1)
        print("✅ Registry paths and pack membership match the skill tree")
    else:
        print(f"❌ Missing registry: registry.min.json")
        sys.exit(1)

    print("\n🎉 INTEGRATION TEST PASSED!")
    print("  Rules  → AGENTS.md (CLAUDE.md imports it) ✅")
    print("  Skills → skills/*/SKILL.md and packs/pack-*/skills/*/SKILL.md ✅")

if __name__ == "__main__":
    test_integration()

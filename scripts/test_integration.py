import os
import sys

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

    # 3. Verify Skills (skills/)
    print("\n--- 3. Skills ---")
    skill_dir = os.path.join(project_root, "skills")
    if os.path.isdir(skill_dir):
        skills = [d for d in os.listdir(skill_dir) if os.path.isdir(os.path.join(skill_dir, d))]
        print(f"✅ Skill directory exists with {len(skills)} skills")
        for skill in sorted(skills):
            print(f"   📂 {skill}/")
    else:
        print(f"❌ Missing skill directory: skills/")
        sys.exit(1)
    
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
        
        # Verify skill paths point to skills/ or packs/pack-*/skills/
        for skill in registry.get("skills", []):
            path = skill["path"]
            if not (path.startswith("skills/") or path.startswith("packs/pack-")):
                print(f"❌ Skill path not updated: {path}")
                sys.exit(1)
        print("✅ Registry exists and all skill paths use skills/ or packs/")
    else:
        print(f"❌ Missing registry: registry.min.json")
        sys.exit(1)

    print("\n🎉 INTEGRATION TEST PASSED!")
    print("  Rules  → AGENTS.md (CLAUDE.md imports it) ✅")
    print("  Skills → skills/*/SKILL.md ✅")

if __name__ == "__main__":
    test_integration()

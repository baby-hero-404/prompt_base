"""Tests for scripts/install.py, run against a temporary HOME and a small fake repo. Standard library only.

Run: python3 -m unittest discover -s tests/install -p "test_*.py"
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import install  # noqa: E402
import render_rules  # noqa: E402

AGENTS_MD = """# AGENTS.md - Prompt Base

> Source note.

<!-- layout:start -->
## Layout

| What | Claude Code | Antigravity | Codex | When it loads |
|---|---|---|---|---|
| Rules | `~/.claude/CLAUDE.md` | `~/.gemini/GEMINI.md` | `~/.codex/AGENTS.md` | Always |
<!-- layout:end -->

## Rules

**R1** Be careful.
"""


def write(path: Path, text: str = "x\n") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


class InstallTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.repo, self.home = base / "repo", base / "home"
        write(self.repo / "AGENTS.md", AGENTS_MD)
        write(self.repo / "skills/alpha/SKILL.md", "---\nname: alpha\n---\nRun `python3 skills/alpha/run.py`.\n")
        write(self.repo / "skills/beta/SKILL.md", "---\nname: beta\n---\n")
        write(self.repo / "agents/helper.md", "---\nname: helper\n---\n")
        write(self.repo / "archive/skills/old/SKILL.md")
        write(self.repo / "archive/skills/old/evals/task.json")
        write(self.repo / "archive/agents/persona.md")
        write(self.repo / "archive/workflows/plan.md")
        write(self.repo / "skills/init-memory/SKILL.md", "Convention: `skills/init-memory/templates/rules/README.md`.\n")
        write(self.repo / "skills/init-memory/templates/PROFILE.md")
        write(self.repo / "evals/golden/alpha/task.json")
        write(self.repo / "tests/test_x.py")
        self.home.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def run_install(self, tool: str) -> dict:
        return install.install(tool, self.home, self.repo)


class OwnershipTest(InstallTestCase):
    def test_user_files_survive_install_and_reinstall(self):
        write(self.home / ".claude/skills/mine/SKILL.md", "my skill\n")
        write(self.home / ".claude/agents/my-agent.md", "my agent\n")
        write(self.home / ".claude/CLAUDE.md", "# My rules\n\nAlways use tabs.\n")
        for _ in range(2):
            self.run_install("claude")
            self.assertEqual((self.home / ".claude/skills/mine/SKILL.md").read_text(), "my skill\n")
            self.assertEqual((self.home / ".claude/agents/my-agent.md").read_text(), "my agent\n")
            rules = (self.home / ".claude/CLAUDE.md").read_text()
            self.assertIn("Always use tabs.", rules)
            self.assertEqual(rules.count(render_rules.START), 1)
            self.assertTrue((self.home / ".claude/skills/alpha/SKILL.md").is_file())
            self.assertTrue((self.home / ".claude/agents/helper.md").is_file())
        record = json.loads((self.home / install.RECORD).read_text())
        self.assertEqual(sorted(record["tools"]["claude"]),
                         [".claude/agents/helper.md", ".claude/skills/alpha", ".claude/skills/beta", ".claude/skills/init-memory"])

    def test_skill_dropped_from_repo_is_removed_on_reinstall(self):
        self.run_install("claude")
        (self.repo / "skills/beta/SKILL.md").unlink()
        (self.repo / "skills/beta").rmdir()
        result = self.run_install("claude")
        self.assertFalse((self.home / ".claude/skills/beta").exists())
        self.assertTrue((self.home / ".claude/skills/alpha").is_dir())
        self.assertEqual(result["dropped"], [".claude/skills/beta"])

    def test_existing_path_not_owned_is_skipped_not_overwritten(self):
        write(self.home / ".agents/skills/alpha/SKILL.md", "hand-installed\n")
        result = self.run_install("codex")
        self.assertEqual(result["skipped"], [".agents/skills/alpha"])
        self.assertIn("`~/.agents/skills/init-memory/templates/rules/README.md`",
                      (self.home / ".agents/skills/init-memory/SKILL.md").read_text())
        self.assertEqual((self.home / ".agents/skills/alpha/SKILL.md").read_text(), "hand-installed\n")
        self.run_install("codex")  # still not ours on reinstall
        self.assertEqual((self.home / ".agents/skills/alpha/SKILL.md").read_text(), "hand-installed\n")

    def test_record_entry_outside_install_folders_is_ignored(self):
        self.run_install("claude")
        keep = write(self.home / ".ssh/config")
        record = json.loads((self.home / install.RECORD).read_text())
        record["tools"]["claude"] += [".ssh", ".claude/skills/../../.ssh", ".claude/settings.json"]
        (self.home / install.RECORD).write_text(json.dumps(record))
        write(self.home / ".claude/settings.json", "{}")
        self.run_install("claude")
        self.assertTrue(keep.is_file())
        self.assertTrue((self.home / ".claude/settings.json").is_file())


class RefusalTest(InstallTestCase):
    def test_broken_rules_markers_refuse_with_nothing_written(self):
        write(self.home / ".claude/CLAUDE.md", f"mine\n{render_rules.START}\nhalf\n")
        with self.assertRaises(render_rules.RenderError):
            self.run_install("claude")
        self.assertFalse((self.home / ".claude/skills").exists())
        self.assertFalse((self.home / install.RECORD).exists())

    def test_corrupt_record_refuses(self):
        write(self.home / install.RECORD, "not json")
        with self.assertRaises(install.InstallError):
            self.run_install("claude")
        self.assertFalse((self.home / ".claude/CLAUDE.md").exists())

    def test_cli_usage_error(self):
        self.assertEqual(install.main(["cursor"]), 2)
        self.assertEqual(install.main([]), 2)


class LegacyTest(InstallTestCase):
    def test_first_run_removes_only_what_the_old_installer_wrote(self):
        claude = self.home / ".claude"
        write(claude / "skills/alpha/stale.md")  # old copy of a shipped skill
        write(claude / "skills/old/SKILL.md")  # archived skill
        write(claude / "agents/persona.md")
        write(claude / "global_workflows/plan.md")
        own_workflow = write(claude / "global_workflows/my-flow.md")
        (claude / "commands").mkdir()
        (claude / "commands/plan.md").symlink_to(claude / "global_workflows/plan.md")
        own_command = write(claude / "commands/mine.md")
        (self.home / ".agents/tools").mkdir(parents=True)
        (claude / "tools").symlink_to(self.home / ".agents/tools")
        for f in ("ARCHITECTURE.md", "registry.min.json", "evals/golden/alpha/task.json", "evals/golden/old/task.json",
                  "tests/test_x.py", "projects/_template/PROFILE.md"):
            write(claude / f)
        transcript = write(claude / "projects/-home-user-app/session.jsonl")
        settings = write(claude / "settings.json", "{}")

        self.run_install("claude")

        self.assertFalse((claude / "skills/alpha/stale.md").exists())
        self.assertTrue((claude / "skills/alpha/SKILL.md").is_file())
        for gone in ("skills/old", "agents/persona.md", "global_workflows/plan.md", "commands/plan.md", "tools",
                     "ARCHITECTURE.md", "registry.min.json", "evals", "tests", "projects/_template"):
            self.assertFalse((claude / gone).exists() or (claude / gone).is_symlink(), gone)
        for kept in (own_workflow, own_command, transcript, settings, self.home / ".agents/tools"):
            self.assertTrue(kept.exists(), kept)

    def test_codex_moves_from_codex_skills_to_agents_skills(self):
        write(self.home / ".codex/skills/alpha/SKILL.md")
        own = write(self.home / ".codex/skills/mine/SKILL.md")
        write(self.repo / "settings.json", '{"hooks": {}}\n')
        write(self.home / ".codex/settings.json", '{"hooks": {}}\n')
        self.run_install("codex")
        self.assertFalse((self.home / ".codex/settings.json").exists())
        self.assertFalse((self.home / ".codex/skills/alpha").exists())
        self.assertTrue(own.is_file())
        installed = (self.home / ".agents/skills/alpha/SKILL.md").read_text()
        self.assertIn("python3 ~/.agents/skills/alpha/run.py", installed)
        self.assertFalse((self.home / ".agents/skills/helper.md").exists())  # no agents for Codex
        self.assertIn(render_rules.START, (self.home / ".codex/AGENTS.md").read_text())

    def test_codex_settings_that_differ_from_the_repo_are_kept(self):
        write(self.repo / "settings.json", '{"hooks": {}}\n')
        mine = write(self.home / ".codex/settings.json", '{"mine": true}\n')
        self.run_install("codex")
        self.assertTrue(mine.is_file())

    def test_tools_link_to_somewhere_else_is_kept(self):
        elsewhere = self.home / "my-tools"
        elsewhere.mkdir()
        (self.home / ".gemini").mkdir()
        (self.home / ".gemini/tools").symlink_to(elsewhere)
        self.run_install("gemini")
        self.assertTrue((self.home / ".gemini/tools").is_symlink())
        self.assertTrue((self.home / ".gemini/config/skills/beta/SKILL.md").is_file())


class RepoTest(unittest.TestCase):
    def test_real_repo_installs_into_a_temporary_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            for tool in install.RULES:
                result = install.install(tool, home)
                self.assertFalse(result["skipped"])
            self.assertTrue((home / ".claude/skills/brainstorm/SKILL.md").is_file())
            self.assertTrue((home / ".agents/skills/brainstorm/agents/openai.yaml").is_file())
            self.assertTrue((home / ".gemini/config/skills/init-memory/templates/rules/README.md").is_file())
            self.assertIn("~/.claude/skills/init-memory/templates/",
                          (home / ".claude/skills/init-memory/SKILL.md").read_text())
            self.assertFalse(any(p.name == "__pycache__" for p in home.rglob("*")))
            for leftover in ("global_workflows", "registry.min.json", "ARCHITECTURE.md"):
                self.assertFalse(list(home.rglob(leftover)), leftover)
            self.assertEqual(os.listdir(home / ".agents/prompt_base"), ["installed.json"])


if __name__ == "__main__":
    unittest.main()

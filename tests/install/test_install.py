"""Tests for scripts/install.py, run against a temporary HOME and a small fake repo. Standard library only.

Run: python3 -m unittest discover -s tests/install -p "test_*.py"
"""
from __future__ import annotations

import json
import os
import subprocess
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
        write(self.repo / "packs/pack-web/skills/web-ui/SKILL.md", "---\nname: web-ui\n---\nUI\n")
        write(self.repo / "packs/pack-backend/skills/python-best-practices/SKILL.md", "---\nname: python-best-practices\n---\nPy\n")
        write(self.repo / "evals/golden/alpha/task.json")
        write(self.repo / "tests/test_x.py")
        self.home.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def run_install(self, tool: str, packs=None) -> dict:
        return install.install(tool, self.home, self.repo, packs=packs)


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
        self.assertEqual(install.main(["claude", "--packs", "nonexistent"]), 2)


class LegacyTest(InstallTestCase):
    def test_first_run_removes_only_complete_known_legacy_trees(self):
        claude = self.home / ".claude"
        write(claude / "skills/alpha/SKILL.md", "---\nname: alpha\n---\nRun `python3 ~/.claude/skills/alpha/run.py`.\n")
        write(claude / "skills/old/SKILL.md")  # complete match to archive/skills/old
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

        self.assertTrue((claude / "skills/alpha/SKILL.md").is_file())
        for gone in ("skills/old", "agents/persona.md", "global_workflows/plan.md", "commands/plan.md", "tools",
                     "ARCHITECTURE.md", "registry.min.json", "evals", "tests", "projects/_template"):
            self.assertFalse((claude / gone).exists() or (claude / gone).is_symlink(), gone)
        for kept in (own_workflow, own_command, transcript, settings, self.home / ".agents/tools"):
            self.assertTrue(kept.exists(), kept)

    def test_codex_moves_from_codex_skills_to_agents_skills(self):
        write(self.home / ".codex/skills/alpha/SKILL.md", "---\nname: alpha\n---\nRun `python3 skills/alpha/run.py`.\n")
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

    def test_first_run_without_legacy_footprint_preserves_same_name_user_skill(self):
        user_skill = write(self.home / ".claude/skills/python-best-practices/SKILL.md", "my personal python guide\n")
        res_core = self.run_install("claude")
        self.assertEqual(user_skill.read_text(), "my personal python guide\n")
        self.assertEqual(res_core["packs"], [])
        res_pack = self.run_install("claude", packs="backend")
        self.assertEqual(user_skill.read_text(), "my personal python guide\n")
        self.assertIn(".claude/skills/python-best-practices", res_pack["skipped"])
        record = json.loads((self.home / install.RECORD).read_text())
        self.assertNotIn(".claude/skills/python-best-practices", record["tools"]["claude"])

    def test_legacy_footprint_preserves_modified_or_extra_entries_and_replaces_complete_trees(self):
        claude = self.home / ".claude"
        write(claude / "ARCHITECTURE.md", "legacy marker\n")
        write(self.repo / "packs/pack-web/skills/web-ui/helper.py", "print('upstream')\n")
        # 1) user-authored same-name skill; 2) matching SKILL.md + extra helper; 3) modified helper
        user_py = write(claude / "skills/python-best-practices/SKILL.md", "custom python rules\n")
        beta_skill = write(claude / "skills/beta/SKILL.md", "---\nname: beta\n---\n")
        beta_extra = write(claude / "skills/beta/helper.py", "user extra\n")
        web_skill = write(claude / "skills/web-ui/SKILL.md", "---\nname: web-ui\n---\nUI\n")
        web_mod = write(claude / "skills/web-ui/helper.py", "user modified\n")

        snap = lambda: {
            "py": user_py.read_text(),
            "beta_md": beta_skill.read_text(),
            "beta_ex": beta_extra.read_text(),
            "web_md": web_skill.read_text(),
            "web_mod": web_mod.read_text(),
        }
        before = snap()

        # Core-only first run: none of the three modified/extra trees may be deleted
        res1 = self.run_install("claude")
        self.assertEqual(snap(), before)
        self.assertEqual(set(res1["skipped"]), {
            ".claude/skills/beta", ".claude/skills/python-best-practices", ".claude/skills/web-ui",
        })

        # Selected-pack install + reinstall: still preserved, skipped, and absent from ownership record
        res2 = self.run_install("claude", packs="web,backend")
        self.assertEqual(snap(), before)
        self.assertIn(".claude/skills/python-best-practices", res2["skipped"])
        self.assertIn(".claude/skills/web-ui", res2["skipped"])
        self.run_install("claude", packs="none")
        self.assertEqual(snap(), before)
        rec = json.loads((self.home / install.RECORD).read_text())
        for skipped_rel in (".claude/skills/beta", ".claude/skills/python-best-practices", ".claude/skills/web-ui"):
            self.assertNotIn(skipped_rel, rec["tools"]["claude"])

        # Positive case: a complete known legacy pack tree is removed on core-only or replaced/recorded when selected
        with tempfile.TemporaryDirectory() as tmp2:
            h2 = Path(tmp2)
            write(h2 / ".claude/ARCHITECTURE.md", "legacy marker\n")
            write(h2 / ".claude/skills/web-ui/SKILL.md", "---\nname: web-ui\n---\nUI\n")
            write(h2 / ".claude/skills/web-ui/helper.py", "print('upstream')\n")
            install.install("claude", h2, self.repo, packs="web")
            rec2 = json.loads((h2 / install.RECORD).read_text())
            self.assertIn(".claude/skills/web-ui", rec2["tools"]["claude"])

            h3 = Path(tmp2) / "h3"
            write(h3 / ".claude/ARCHITECTURE.md", "legacy marker\n")
            write(h3 / ".claude/skills/web-ui/SKILL.md", "---\nname: web-ui\n---\nUI\n")
            write(h3 / ".claude/skills/web-ui/helper.py", "print('upstream')\n")
            install.install("claude", h3, self.repo)  # core-only deselects complete legacy web-ui
            self.assertFalse((h3 / ".claude/skills/web-ui").exists())

    def test_archived_pack_metadata_is_excluded_from_legacy_tree_comparison(self):
        archived = self.repo / "archive/skills/parked-ui"
        write(archived / "SKILL.md", "formerly shipped\n")
        write(archived / ".origin-pack", "pack-web\n")
        write(self.home / ".claude/ARCHITECTURE.md", "legacy marker\n")
        installed = write(self.home / ".claude/skills/parked-ui/SKILL.md", "formerly shipped\n")
        self.run_install("claude")
        self.assertFalse(installed.parent.exists())

    def test_migration_preserves_skills_under_a_symlinked_legacy_directory(self):
        shared_skills = self.home / "shared-skills"
        existing = write(shared_skills / "beta/SKILL.md", "---\nname: beta\n---\n")
        write(self.home / ".codex/ARCHITECTURE.md", "legacy marker\n")
        (self.home / ".codex/skills").symlink_to(shared_skills, target_is_directory=True)
        result = self.run_install("codex")
        self.assertTrue(existing.is_file())
        self.assertIn(".codex/skills/beta", result["skipped"])
        self.assertTrue((self.home / ".agents/skills/beta/SKILL.md").is_file())


class PackTest(InstallTestCase):
    def test_pack_selection_persists_across_bare_reinstall_and_clears_on_none(self):
        res1 = self.run_install("claude", packs="web")
        self.assertEqual(res1["packs"], ["web"])
        self.assertTrue((self.home / ".claude/skills/web-ui/SKILL.md").is_file())
        self.assertFalse((self.home / ".claude/skills/python-best-practices").exists())

        # Simulate /create-skill adding a core skill and reinstalling the recorded packs.
        write(self.repo / "skills/gamma/SKILL.md", "---\nname: gamma\n---\n")
        res2 = self.run_install("claude")
        self.assertEqual(res2["packs"], ["web"])
        self.assertTrue((self.home / ".claude/skills/web-ui/SKILL.md").is_file())
        self.assertTrue((self.home / ".claude/skills/gamma/SKILL.md").is_file())

        # Explicit PACKS=none clears recorded packs
        res3 = self.run_install("claude", packs="none")
        self.assertEqual(res3["packs"], [])
        self.assertFalse((self.home / ".claude/skills/web-ui").exists())
        self.assertTrue((self.home / ".claude/skills/gamma/SKILL.md").is_file())

    def test_unknown_pack_raises_usage_error_without_touching_disk(self):
        with self.assertRaises(install.PackUsageError):
            self.run_install("claude", packs="nonexistent")
        self.assertFalse((self.home / ".claude/CLAUDE.md").exists())
        self.assertFalse((self.home / install.RECORD).exists())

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
    def test_make_install_defaults_to_all_packs_and_developer_tool_checklist(self):
        env = {key: value for key, value in os.environ.items()
               if key not in {"PACKS", "DEV_TOOLS", "MAKEFLAGS"}}
        proc = subprocess.run(
            ["make", "-n", "install"], cwd=ROOT, env=env, capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        for tool in install.RULES:
            self.assertIn(f"scripts/install.py {tool} --packs 'all'", proc.stdout)
        self.assertIn("scripts/install_dev_tools.py 'ask'", proc.stdout)

    def test_make_install_rejects_unknown_pack_before_copying_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            proc = subprocess.run(
                ["make", "install-codex", "PACKS=nonexistent"], cwd=ROOT,
                env={**os.environ, "HOME": tmp}, capture_output=True, text=True,
            )
            self.assertNotEqual(proc.returncode, 0, proc.stdout)
            self.assertIn("unknown pack(s): nonexistent", proc.stderr)
            self.assertEqual(list(home.iterdir()), [])

    def test_parallel_make_install_records_all_tools(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            proc = subprocess.run(
                ["make", "-j3", "install", "PACKS=web, backend", "DEV_TOOLS=no"], cwd=ROOT,
                env={**os.environ, "HOME": tmp}, capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            record = json.loads((home / install.RECORD).read_text())
            self.assertEqual(set(record["tools"]), set(install.RULES))
            self.assertEqual(record["packs"], ["web", "backend"])
            for tool, paths in record["tools"].items():
                with self.subTest(tool=tool):
                    skills = install.skills_dir(tool)
                    self.assertIn(f"{skills}/ux-ui-pro-max", paths)
                    self.assertIn(f"{skills}/python-best-practices", paths)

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
            # Core-only install includes /create and app-builder without pack skills
            self.assertTrue((home / ".claude/skills/create/SKILL.md").is_file())
            self.assertTrue((home / ".claude/skills/app-builder/SKILL.md").is_file())
            self.assertFalse((home / ".claude/skills/pdf-report-writing").exists())

    def test_specialty_pack_rewrites_pdf_command_and_runs_in_temp_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            result = install.install("claude", home, packs="specialty")
            self.assertEqual(result["packs"], ["specialty"])
            installed_md = (home / ".claude/skills/pdf-report-writing/SKILL.md").read_text()
            expected_cmd = f"python3 ~/.claude/skills/pdf-report-writing/scripts/generate_pdf.py"
            self.assertIn(expected_cmd, installed_md)
            script = home / ".claude/skills/pdf-report-writing/scripts/generate_pdf.py"
            proc = subprocess.run([sys.executable, str(script), "--help"], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_mobile_and_web_packs_install_independently_and_together(self):
        with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2, tempfile.TemporaryDirectory() as tmp3:
            h_mobile, h_web, h_both = Path(tmp1), Path(tmp2), Path(tmp3)
            install.install("claude", h_mobile, packs="mobile")
            self.assertTrue((h_mobile / ".claude/skills/mobile-design/SKILL.md").is_file())
            self.assertFalse((h_mobile / ".claude/skills/ux-ui-pro-max").exists())
            mob_text = (h_mobile / ".claude/skills/mobile-design/SKILL.md").read_text()
            self.assertIn("Final UI/UX audit run locally", mob_text)

            install.install("claude", h_web, packs="web")
            self.assertTrue((h_web / ".claude/skills/ux-ui-pro-max/SKILL.md").is_file())
            self.assertFalse((h_web / ".claude/skills/mobile-design").exists())
            web_text = (h_web / ".claude/skills/ux-ui-pro-max/SKILL.md").read_text()
            self.assertIn("references/brief-and-dials.md", web_text)
            self.assertIn("references/quick-reference.md", web_text)

            install.install("claude", h_both, packs="mobile,web")
            self.assertTrue((h_both / ".claude/skills/mobile-design/SKILL.md").is_file())
            self.assertTrue((h_both / ".claude/skills/ux-ui-pro-max/SKILL.md").is_file())
            both_mob = (h_both / ".claude/skills/mobile-design/SKILL.md").read_text()
            both_web = (h_both / ".claude/skills/ux-ui-pro-max/SKILL.md").read_text()
            self.assertIn("~/.claude/skills/ux-ui-pro-max/references/ui-ux-audit.md", both_mob)
            self.assertIn("~/.claude/skills/mobile-design/references/mobile-navigation.md", both_web)


if __name__ == "__main__":
    unittest.main()

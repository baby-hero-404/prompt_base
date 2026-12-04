"""Tests for scripts/render_rules.py. Standard library only.

Run: python3 -m unittest discover -s tests/install -p "test_*.py"
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import render_rules  # noqa: E402

SOURCE = """# AGENTS.md - Prompt Base

> Source note.

<!-- layout:start -->
## Layout

| What | Claude Code | Antigravity | Codex | When it loads |
|---|---|---|---|---|
| Rules | `~/.claude/CLAUDE.md` | `~/.gemini/GEMINI.md` | `~/.codex/AGENTS.md` | Always |
<!-- layout:end -->

## Rules

**R1** Run `python3 tools/pb_trust.py --add` and `tools/verify_gate.py`.
"""


class RenderTest(unittest.TestCase):
    def test_each_target_has_its_title_paths_and_the_same_rules(self):
        rules = set()
        for target, path in (("claude", "~/.claude/CLAUDE.md"), ("gemini", "~/.gemini/GEMINI.md"),
                             ("codex", "~/.codex/AGENTS.md")):
            out = render_rules.render(SOURCE, target)
            self.assertTrue(out.startswith(render_rules.TARGETS[target][0]))
            self.assertIn(f"| Rules | `{path}` | Always |", out)
            self.assertNotIn("layout:start", out)
            rules.add(out[out.index("## Rules"):])
        self.assertEqual(len(rules), 1)
        self.assertIn("python3 ~/.agents/tools/pb_trust.py", rules.pop())

    def test_personal_preferences_only_when_given(self):
        self.assertNotIn("Personal preferences", render_rules.render(SOURCE, "codex"))
        out = render_rules.render(SOURCE, "codex", "Answer in Vietnamese.\n")
        self.assertIn("## Personal preferences\n\nAnswer in Vietnamese.", out)

    def test_personal_text_with_markers_is_refused(self):
        with self.assertRaises(render_rules.RenderError):
            render_rules.render(SOURCE, "codex", f"mine\n{render_rules.END}\n")

    def test_backticked_skill_paths_point_at_the_installed_folder(self):
        text = "See `skills/init-memory/templates/rules/README.md`; scaffold `skills/<name>/`."
        out = render_rules.rewrite_paths(text, "~/.agents/skills")
        self.assertIn("`~/.agents/skills/init-memory/templates/rules/README.md`", out)
        self.assertIn("`skills/<name>/`", out)

    def test_pack_checkout_paths_rewrite_to_installed_folder(self):
        text = (
            "Run `python3 packs/pack-specialty/skills/pdf-report-writing/scripts/generate_pdf.py` "
            "and see `packs/pack-web/skills/ux-ui-pro-max/references/ui-ux-audit.md`."
        )
        out = render_rules.rewrite_paths(text, "~/.claude/skills")
        self.assertIn("python3 ~/.claude/skills/pdf-report-writing/scripts/generate_pdf.py", out)
        self.assertIn("`~/.claude/skills/ux-ui-pro-max/references/ui-ux-audit.md`", out)

    def test_missing_layout_marker_and_unknown_target_fail(self):
        with self.assertRaises(render_rules.RenderError):
            render_rules.render(SOURCE.replace("<!-- layout:end -->", ""), "claude")
        with self.assertRaises(render_rules.RenderError):
            render_rules.render(SOURCE, "cursor")


class WriteBlockTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "CLAUDE.md"

    def tearDown(self):
        self.tmp.cleanup()

    def test_new_file_gets_only_the_block(self):
        self.assertEqual(render_rules.write_block(self.path, "BODY"), "created")
        self.assertEqual(self.path.read_text(), f"{render_rules.START}\nBODY\n{render_rules.END}\n")

    def test_user_text_survives_first_install_and_reinstall(self):
        self.path.write_text("# My rules\n\nAlways use tabs.\n")
        self.assertIn("appended", render_rules.write_block(self.path, "V1"))
        self.path.write_text(self.path.read_text() + "\nMore of mine.\n")
        self.assertEqual(render_rules.write_block(self.path, "V2"), "updated")
        text = self.path.read_text()
        self.assertIn("Always use tabs.", text)
        self.assertIn("More of mine.", text)
        self.assertIn("V2", text)
        self.assertNotIn("V1", text)
        self.assertEqual((self.path.parent / "CLAUDE.md.pb-backup").read_text(), "# My rules\n\nAlways use tabs.\n")

    def test_older_whole_file_install_is_replaced_after_backup(self):
        self.path.write_text("# CLAUDE.md - Prompt Base\n\nold rules\n")
        self.assertIn("replaced", render_rules.write_block(self.path, "NEW"))
        self.assertNotIn("old rules", self.path.read_text())
        self.assertIn("old rules", (self.path.parent / "CLAUDE.md.pb-backup").read_text())

    def test_broken_markers_refuse_without_writing(self):
        broken = f"mine\n{render_rules.START}\nhalf\n"
        self.path.write_text(broken)
        with self.assertRaises(render_rules.RenderError):
            render_rules.write_block(self.path, "NEW")
        self.assertEqual(self.path.read_text(), broken)

    def test_cli_unknown_target_is_usage_error(self):
        self.assertEqual(render_rules.main(["cursor", str(self.path)]), 2)
        self.assertFalse(self.path.exists())


class RepoSourceTest(unittest.TestCase):
    def test_repo_agents_md_renders_for_every_target(self):
        source = (ROOT / "AGENTS.md").read_text()
        for target in render_rules.TARGETS:
            out = render_rules.render(source, target)
            self.assertNotIn("registry.min.json", out)
            self.assertNotIn("global_workflows", out)


if __name__ == "__main__":
    unittest.main()

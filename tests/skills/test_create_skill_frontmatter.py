"""Scaffolded frontmatter stays valid YAML for any description; broken YAML stops the registry."""
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import create_skill  # noqa: E402
import generate_registry  # noqa: E402


class FrontmatterTest(unittest.TestCase):
    def test_description_with_quotes_and_colons_round_trips(self):
        description = 'Use when "quoted" things: matter \\ and more. Triggers on: x.'
        content = create_skill.SKILL_TEMPLATE.format(
            name="x", description=create_skill.json.dumps(description, ensure_ascii=False),
            title="X", eval_line="", reviewed="2026-01-01")
        self.assertEqual(yaml.safe_load(content.split("---")[1])["description"], description)

    def test_invalid_frontmatter_raises_instead_of_empty_description(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SKILL.md"
            path.write_text('---\nname: x\ndescription: "broken "quote" here"\n---\nbody\n')
            with self.assertRaises(ValueError) as ctx:
                generate_registry.get_frontmatter(path)
            self.assertIn("SKILL.md", str(ctx.exception))

    def test_description_containing_a_dash_rule_is_not_cut_short(self):
        description = "Use when a --- separator appears. Triggers on: x."
        content = create_skill.SKILL_TEMPLATE.format(
            name="x", description=create_skill.json.dumps(description), title="X", eval_line="", reviewed="2026-01-01")
        self.assertEqual(generate_registry.parse_frontmatter(content)["description"], description)

    def test_frontmatter_that_ends_at_the_closing_rule_only(self):
        meta = generate_registry.parse_frontmatter("---\nname: x\n---\nbody with --- inside\n")
        self.assertEqual(meta, {"name": "x"})

    def test_lint_and_registry_agree_on_a_description_containing_a_dash_rule(self):
        import skill_lint
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "x"
            skill.mkdir()
            (skill / "SKILL.md").write_text(
                '---\nname: x\ndescription: "Use when a --- separator appears in the text. Triggers on: x."\n---\nbody\n')
            errors, _ = skill_lint.lint_skill(skill, {"skills": [], "agents": []})
            self.assertNotIn("Unclosed", " ".join(errors))
            self.assertNotIn("Invalid YAML", " ".join(errors))

    def test_frontmatter_that_is_not_a_mapping_is_rejected_by_both(self):
        import skill_lint
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "x"
            skill.mkdir()
            (skill / "SKILL.md").write_text("---\n- just\n- a list\n---\nbody\n")
            errors, _ = skill_lint.lint_skill(skill, {"skills": [], "agents": []})
            self.assertTrue(any("mapping" in e for e in errors), errors)
            with self.assertRaises(ValueError):
                generate_registry.get_frontmatter(skill / "SKILL.md")


if __name__ == "__main__":
    unittest.main()

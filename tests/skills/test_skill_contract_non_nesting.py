"""Tests for Non-Nesting and Pack-Boundary checks in scripts/skill_contract.py."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import skill_contract  # noqa: E402


def write_skill(root: Path, rel_dir: str, frontmatter: str, body: str) -> None:
    path = root / rel_dir / "SKILL.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\n{frontmatter}\n---\n\n{body}\n", encoding="utf-8")


class SkillContractNonNestingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "registry.min.json").write_text(
            json.dumps({"agents": [], "skills": []}), encoding="utf-8"
        )
        write_skill(
            self.root,
            "skills/build-skill",
            'name: build-skill\ndescription: "Use when the user runs /build-skill. Only on explicit request."\ndisable-model-invocation: true',
            "Research and build.",
        )
        write_skill(
            self.root,
            "skills/helper-discipline",
            'name: helper-discipline\ndescription: "Use when checking code discipline. Triggers on discipline."',
            "Follow discipline rules.",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_legacy_backticked_create_skill_delegation_fails(self):
        write_skill(
            self.root,
            "skills/create-skill",
            'name: create-skill\ndescription: "Use when the user runs /create-skill. Only on explicit request."\ndisable-model-invocation: true',
            "1. **Parse arguments**\n   - Content not decided yet, or the skill needs research first? Use `/build-skill` instead; it ends by calling this scaffolder.",
        )
        errors, _ = skill_contract.validate_contracts(self.root)
        self.assertTrue(
            any("Non-nesting violation in create-skill" in e and "build-skill" in e for e in errors),
            errors,
        )

    def test_descriptive_user_directed_mention_and_model_invoked_pass(self):
        write_skill(
            self.root,
            "skills/create-skill",
            'name: create-skill\ndescription: "Use when the user runs /create-skill. Only on explicit request."\ndisable-model-invocation: true',
            "1. **Parse arguments**\n   - Needs research first? Stop and ask the user to run `/build-skill` directly.\n2. Run the helper-discipline skill checks.",
        )
        errors, _ = skill_contract.validate_contracts(self.root)
        self.assertEqual(errors, [])

    def test_backticked_skill_name_and_separate_delegation_clause_fail(self):
        body = 'Use the `build-skill` skill.'
        for instruction in (body, f'Ask the user to confirm; {body}', '2. `/build-skill`'):
            with self.subTest(instruction=instruction):
                write_skill(self.root, 'skills/core-orch', 'name: core-orch', instruction)
                errors, _ = skill_contract.validate_contracts(self.root)
                self.assertEqual(len(errors), 1, errors)
                self.assertIn("delegates to user-invoked skill 'build-skill'", errors[0])

    def test_nested_commands_inside_tilde_fence_are_ignored(self):
        write_skill(self.root, 'skills/core-orch', 'name: core-orch', '~~~markdown\nUse `/build-skill`.\n~~~')
        errors, _ = skill_contract.validate_contracts(self.root)
        self.assertEqual(errors, [])

    def test_duplicate_skill_id_across_core_and_pack_fails(self):
        write_skill(self.root, 'packs/pack-web/skills/helper-discipline', 'name: helper-discipline', 'Duplicate.')
        errors, _ = skill_contract.validate_contracts(self.root)
        self.assertEqual(errors, ["ERROR: Duplicate skill 'helper-discipline' in core and pack-web."])

    def test_core_to_pack_mandatory_reference_fails(self):
        write_skill(
            self.root,
            "packs/pack-web/skills/ux-ui-pro-max",
            'name: ux-ui-pro-max\ndescription: "Use when building UI. Triggers on ui."',
            "Design tokens.",
        )
        write_skill(
            self.root,
            "skills/core-orch",
            'name: core-orch\ndescription: "Use when orchestrating. Triggers on orch."',
            "Always run the ux-ui-pro-max skill next.",
        )
        errors, _ = skill_contract.validate_contracts(self.root)
        self.assertTrue(
            any("Core skill 'core-orch' has required reference to pack skill 'ux-ui-pro-max'" in e for e in errors),
            errors,
        )

    def test_core_optional_pack_references_must_be_ignored_explicitly(self):
        write_skill(self.root, 'packs/pack-web/skills/web', 'name: web', 'Design guidance.')
        for instruction in (
            'Apply the `web` skill.',
            'Run `/web` for the next step.',
            'Read `packs/pack-web/skills/web/SKILL.md` for the next step.',
            'Follow the [web guide](../packs/pack-web/skills/web/SKILL.md).',
        ):
            with self.subTest(instruction=instruction):
                write_skill(self.root, 'skills/core-orch', 'name: core-orch', instruction)
                errors, _ = skill_contract.validate_contracts(self.root)
                self.assertEqual(len(errors), 1, errors)
                self.assertIn("has required reference to pack skill 'web'", errors[0])

    def test_cross_pack_required_fails_while_optional_pointer_with_local_fallback_passes(self):
        write_skill(
            self.root,
            "packs/pack-web/skills/ux-ui-pro-max",
            'name: ux-ui-pro-max\ndescription: "Use when building UI. Triggers on ui."',
            "Local navigation and responsive guidance.\n<!-- contract:ignore -->Optional when `pack-mobile` is installed: `mobile-design` skill.<!-- /contract:ignore -->",
        )
        write_skill(
            self.root,
            "packs/pack-mobile/skills/mobile-design",
            'name: mobile-design\ndescription: "Use when designing mobile. Triggers on mobile."',
            "Mandatory check: run the ux-ui-pro-max skill.",
        )
        errors, _ = skill_contract.validate_contracts(self.root)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("Pack skill 'mobile-design' (pack-mobile) has required cross-pack reference to 'ux-ui-pro-max' (pack-web)", errors[0])

    def test_codex_dollar_syntax_is_a_nesting_violation(self):
        write_skill(self.root, "skills/orchestrator", "name: orchestrator", "Then run `$build-skill` to finish.")
        errors, _ = skill_contract.validate_contracts(self.root)
        self.assertTrue(any("Non-nesting violation in orchestrator" in e and "build-skill" in e for e in errors), errors)

    def test_codex_dollar_syntax_is_a_pack_boundary_reference(self):
        write_skill(self.root, "packs/pack-web/skills/web", "name: web", "Design guidance.")
        write_skill(self.root, "skills/core-orch", "name: core-orch", "Required step: run $web first.")
        errors, _ = skill_contract.validate_contracts(self.root)
        self.assertTrue(any("Core skill 'core-orch' has required reference to pack skill 'web'" in e for e in errors), errors)

    def test_dollar_syntax_user_directed_mention_passes(self):
        write_skill(self.root, "skills/mentioner", "name: mentioner", "Tell the user to run `$build-skill` when ready.")
        errors, _ = skill_contract.validate_contracts(self.root)
        self.assertEqual(errors, [])

    def test_user_directed_phrase_does_not_exempt_a_later_agent_delegation(self):
        write_skill(self.root, "skills/mixed", "name: mixed",
                    "Tell the user to run `/build-skill`, then run `$build-skill` yourself.")
        errors, _ = skill_contract.validate_contracts(self.root)
        self.assertTrue(any("Non-nesting violation in mixed" in e for e in errors), errors)

    def test_mention_then_run_without_a_comma_still_flags_the_second_instruction(self):
        write_skill(self.root, "skills/mixed2", "name: mixed2",
                    "Mention `/build-skill` to the user and run `$build-skill` yourself.")
        errors, _ = skill_contract.validate_contracts(self.root)
        self.assertTrue(any("Non-nesting violation in mixed2" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()


"""Structural and fixture checks for Two-Axis code-review packets and fallbacks."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE_REVIEW_MD = ROOT / "skills" / "code-review" / "SKILL.md"
AXIS_PROMPTS_MD = ROOT / "skills" / "code-review" / "references" / "axis-prompts.md"


def build_axis_b_packet(template: str, criteria: list[str], diff: str) -> str:
    """Populate the Axis B packet template with bounded criteria and diff only."""
    criteria_block = "\n".join(f"- {c}" for c in criteria)
    return (
        template.replace("{OPENSPEC_EXCERPT_OR_USER_REQUEST}", criteria_block)
        .replace("{DIFF_AND_UNTRACKED_FILES}", diff)
    )


class CodeReviewStructureTest(unittest.TestCase):
    def test_small_fix_without_openspec_uses_user_criteria_and_excludes_history(self):
        skill_text = CODE_REVIEW_MD.read_text(encoding="utf-8")
        prompts_text = AXIS_PROMPTS_MD.read_text(encoding="utf-8")

        self.assertIn("small fix with no OpenSpec", skill_text)
        self.assertIn("relevant user request and any referenced issue criteria", skill_text)
        self.assertIn("never pass unrelated conversation history", skill_text)

        criteria = [
            "Reject empty --packs flag with exit code 2",
            "Keep existing installed.json untouched on usage error",
        ]
        packet = build_axis_b_packet(prompts_text, criteria, "+ if not packs: return 2")
        for c in criteria:
            self.assertIn(c, packet)
        self.assertIn("no parent conversation history", packet)
        self.assertNotIn("unrelated session chat", packet)

    def test_unavailable_dispatch_uses_sequential_fallback_and_discloses_reason(self):
        skill_text = CODE_REVIEW_MD.read_text(encoding="utf-8")
        prompts_text = AXIS_PROMPTS_MD.read_text(encoding="utf-8")

        self.assertIn("Execution mode: parallel isolated subagents (fork_context=false) | sequential fallback: <reason>", skill_text)
        self.assertIn("Axis A (Standards & Smells):", skill_text)
        self.assertIn("Axis B (Conformance):", skill_text)
        self.assertIn("Execution mode: sequential fallback: <reason>", prompts_text)
        self.assertIn("Pass 1 (Axis A)", prompts_text)
        self.assertIn("Pass 2 (Axis B)", prompts_text)


if __name__ == "__main__":
    unittest.main()


"""Tests for scripts/skill_usage.py and scripts/skill_archive.py. Standard library only.

Run: python3 -m unittest discover -s tests/skills -p "test_*.py"
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import skill_archive  # noqa: E402
import skill_usage  # noqa: E402

TODAY = date(2026, 12, 1)


def write_jsonl(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in records))


class SkillReadsTest(unittest.TestCase):
    def test_installed_copy_is_use_and_repo_source_is_maintenance(self):
        events = skill_usage.skill_reads("codex", "cat ~/.codex/skills/foo/SKILL.md skills/bar/SKILL.md", TODAY)
        self.assertEqual({(e.name, e.kind) for e in events}, {("foo", "use"), ("bar", "maintenance")})

    def test_one_event_per_skill_per_call(self):
        text = "sed -n 1,40p ~/.claude/skills/foo/SKILL.md; sed -n 41,80p ~/.claude/skills/foo/SKILL.md"
        self.assertEqual(len(skill_usage.skill_reads("claude", text, TODAY)), 1)

    def test_installed_agent_file_is_an_agent_event(self):
        events = skill_usage.skill_reads("antigravity", "/home/u/.gemini/agents/debugger.md", TODAY)
        self.assertEqual([(e.name, e.kind) for e in events], [("debugger", "agent")])


class CollectorsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_claude_skill_tool_agent_and_slash_command(self):
        write_jsonl(self.home / ".claude/projects/p/s.jsonl", [
            {"timestamp": "2026-11-02T10:00:00Z", "message": {"content": "<command-name>/enhance</command-name>"}},
            {"timestamp": "2026-11-03T10:00:00Z", "message": {"content": [
                {"type": "tool_use", "name": "Skill", "input": {"skill": "foo"}},
                {"type": "tool_use", "name": "Agent", "input": {"subagent_type": "debugger", "prompt": "x"}},
                {"type": "tool_use", "name": "Read", "input": {"file_path": "/repo/skills/bar/SKILL.md"}},
            ]}},
        ])
        seen: dict = {}
        events = skill_usage.collect_claude(self.home, seen)
        self.assertEqual({(e.name, e.kind) for e in events},
                         {("enhance", "command"), ("foo", "use"), ("debugger", "agent"), ("bar", "maintenance")})
        self.assertEqual(seen["claude"], date(2026, 11, 2))

    def test_codex_tool_calls_only(self):
        write_jsonl(self.home / ".codex/sessions/2026/11/01/r.jsonl", [
            {"timestamp": "2026-11-01T08:00:00Z", "type": "session_meta",
             "payload": {"instructions": "skills: ~/.codex/skills/listed/SKILL.md"}},
            {"timestamp": "2026-11-01T08:01:00Z", "type": "response_item",
             "payload": {"type": "custom_tool_call", "name": "exec", "input": "cat ~/.codex/skills/foo/SKILL.md"}},
        ])
        events = skill_usage.collect_codex(self.home, {})
        self.assertEqual([(e.name, e.kind) for e in events], [("foo", "use")])  # the listing is not a use

    def test_antigravity_tool_calls(self):
        path = self.home / ".gemini/antigravity/brain/abc/.system_generated/logs/transcript_full.jsonl"
        write_jsonl(path, [
            {"created_at": "2026-10-01T00:00:00Z", "type": "USER_INPUT", "content": "read skills/foo/SKILL.md"},
            {"created_at": "2026-10-02T00:00:00Z", "tool_calls": [
                {"name": "view_file", "args": {"path": "/home/u/.gemini/antigravity/skills/foo/SKILL.md"}}]},
        ])
        seen: dict = {}
        events = skill_usage.collect_antigravity(self.home, seen)
        self.assertEqual([(e.name, e.kind, e.day) for e in events], [("foo", "use", date(2026, 10, 2))])
        self.assertEqual(seen["antigravity"], date(2026, 10, 1))


def make_skill(**overrides) -> skill_usage.Skill:
    values = dict(name="foo", description_tokens=30, body_tokens=800, reference_tokens=0,
                  created=TODAY - timedelta(days=200), reviewed=TODAY - timedelta(days=10))
    values.update(overrides)
    return skill_usage.Skill(**values)


class ClassifyTest(unittest.TestCase):
    def check(self, skill, expected):
        self.assertEqual(skill_usage.classify(skill, TODAY, 90, 180), expected)

    def test_new_skill_is_not_judged(self):
        self.check(make_skill(created=TODAY - timedelta(days=5)), "NEW")

    def test_unused_and_unreferenced_is_archive(self):
        self.check(make_skill(), "ARCHIVE")

    def test_unused_but_referenced(self):
        self.check(make_skill(referenced_by=["agent:debugger"]), "UNUSED-DEPENDED")

    def test_used_and_stale_is_review(self):
        self.check(make_skill(uses=Counter(codex=2), reviewed=TODAY - timedelta(days=400)), "REVIEW")

    def test_used_and_heavy_is_slim(self):
        self.check(make_skill(uses=Counter(claude=1), body_tokens=4000), "SLIM")

    def test_used_fresh_lean_is_keep(self):
        self.check(make_skill(uses=Counter(antigravity=3)), "KEEP")

    def test_events_outside_window_do_not_count(self):
        skills = {"foo": make_skill()}
        old = skill_usage.Event("codex", "foo", TODAY - timedelta(days=120), "use")
        skill_usage.analyse(skills, [old], TODAY, 90, 180)
        self.assertEqual(skills["foo"].recommendation, "ARCHIVE")

    def test_slash_run_of_a_skill_counts_as_use(self):
        skills = {"foo": make_skill()}
        run = skill_usage.Event("claude", "foo", TODAY - timedelta(days=1), "command")
        skill_usage.analyse(skills, [run], TODAY, 90, 180)
        self.assertEqual(skills["foo"].uses["claude"], 1)
        self.assertEqual(skills["foo"].recommendation, "KEEP")

    def test_slash_run_of_a_non_skill_is_ignored(self):
        skills = {"foo": make_skill()}
        builtin = skill_usage.Event("claude", "model", TODAY - timedelta(days=1), "command")
        unknown, _ = skill_usage.analyse(skills, [builtin], TODAY, 90, 180)
        self.assertEqual((sum(skills["foo"].uses.values()), unknown), (0, Counter()))


class HeldByUnusedAgentsTest(unittest.TestCase):
    def test_only_unused_agents_is_listed(self):
        skills = {"foo": make_skill(referenced_by=["agent:debugger", "agent-text:debugger"],
                                    recommendation="UNUSED-DEPENDED")}
        self.assertEqual(skill_usage.held_by_unused_agents(skills, Counter()), ["foo"])

    def test_skill_reference_or_used_agent_keeps_it_off_the_list(self):
        skills = {
            "foo": make_skill(name="foo", referenced_by=["agent:debugger", "skill:create"],
                              recommendation="UNUSED-DEPENDED"),
            "bar": make_skill(name="bar", referenced_by=["agent:planner"], recommendation="UNUSED-DEPENDED"),
            "baz": make_skill(name="baz", referenced_by=["agent:debugger"], recommendation="KEEP"),
        }
        self.assertEqual(skill_usage.held_by_unused_agents(skills, Counter(planner=2)), [])


RULES = """## Rules

R1.

## Agents (2)

| Agent | Domain |
|---|---|
| `helper` | Helping |
| `reviewer` | Reviewing |

## Final

| `step` | Not an agent row |
"""


def make_repo(root: Path) -> None:
    for name, body in {"architecture": "System design.", "foo": "Foo skill.", "bar": "Pairs with `foo`."}.items():
        (root / "skills" / name).mkdir(parents=True)
        (root / "skills" / name / "SKILL.md").write_text(f"---\nname: {name}\n---\n\n{body}\n")
    (root / "agents").mkdir()
    (root / "agents" / "helper.md").write_text("---\nname: helper\nskills: architecture, foo\n---\n")
    (root / "skills" / "plan").mkdir()
    (root / "skills" / "plan" / "SKILL.md").write_text("---\nname: plan\n---\n\nThink about the architecture first.\n")
    (root / "tests" / "skills").mkdir(parents=True)
    (root / "tests" / "skills" / "trigger_cases.json").write_text(json.dumps([
        {"prompt": "only foo", "expect": ["foo"]},
        {"prompt": "foo and bar", "expect": ["foo", "bar"]},
    ]))
    (root / "ARCHITECTURE.md").write_text("| Other | `foo` |\n")
    (root / "agents" / "reviewer.md").write_text("---\nname: reviewer\nskills: bar\n---\n\nReviews code.\n")
    (root / "AGENTS.md").write_text(RULES)
    git = ["git", "-c", "user.name=test", "-c", "user.email=test@example.com"]
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    subprocess.run([*git, "commit", "-qm", "init"], cwd=root, check=True)


class RepoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        make_repo(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def test_plain_word_mentions_are_not_references(self):
        refs = skill_usage.dependencies(self.root, ["architecture", "foo", "bar"])
        self.assertEqual(refs["architecture"], ["agent:helper"])  # "the architecture" in another skill is prose
        self.assertEqual(refs["foo"], ["agent:helper", "skill:bar"])
        self.assertEqual(refs["bar"], ["agent:reviewer"])

    def test_unknown_names_are_archived_removed_or_external(self):
        git = ["git", "-c", "user.name=test", "-c", "user.email=test@example.com"]
        subprocess.run(["git", "rm", "-rq", "skills/bar"], cwd=self.root, check=True)
        subprocess.run([*git, "commit", "-qm", "drop bar"], cwd=self.root, check=True)
        (self.root / "archive" / "skills" / "old").mkdir(parents=True)
        (self.root / "archive" / "skills" / "old" / "SKILL.md").write_text("---\nname: old\n---\n")
        status = skill_usage.unknown_status(self.root, ["old", "bar", "elsewhere"])
        self.assertEqual(status["old"], "archived")
        self.assertRegex(status["bar"], r"^removed \d{4}-\d{2}-\d{2}$")
        self.assertEqual(status["elsewhere"], "external")

    def test_review_date_from_frontmatter_and_invalid_value(self):
        skill = self.root / "skills" / "bar"
        (skill / "SKILL.md").write_text("---\nname: bar\nreviewed: 2026-11-20\n---\n")
        self.assertEqual(skill_usage.review_date(skill, self.root), date(2026, 11, 20))
        (skill / "SKILL.md").write_text("---\nname: bar\nreviewed: last week\n---\n")
        with self.assertRaises(ValueError):
            skill_usage.review_date(skill, self.root)

    def test_archive_refuses_while_referenced_by_another_skill(self):
        self.assertEqual(skill_archive.archive(self.root, "foo", drop_agents=True), 1)
        self.assertTrue((self.root / "skills" / "foo" / "SKILL.md").exists())

    def test_archive_and_restore_round_trip(self):
        (self.root / "skills" / "bar" / "SKILL.md").write_text("---\nname: bar\n---\n\nStandalone.\n")
        self.assertEqual(skill_archive.archive(self.root, "foo"), 1)  # agent reference blocks by default
        self.assertEqual(skill_archive.archive(self.root, "foo", drop_agents=True), 0)

        self.assertTrue((self.root / "archive" / "skills" / "foo" / "SKILL.md").exists())
        self.assertIn("skills: architecture\n", (self.root / "agents" / "helper.md").read_text())
        cases = json.loads((self.root / "tests" / "skills" / "trigger_cases.json").read_text())
        self.assertEqual(cases, [{"prompt": "foo and bar", "expect": ["bar"]}])

        self.assertEqual(skill_archive.restore(self.root, "foo"), 0)
        self.assertTrue((self.root / "skills" / "foo" / "SKILL.md").exists())
        cases = json.loads((self.root / "tests" / "skills" / "trigger_cases.json").read_text())
        self.assertEqual(sorted(json.dumps(c, sort_keys=True) for c in cases), sorted([
            json.dumps({"prompt": "foo and bar", "expect": ["bar", "foo"]}, sort_keys=True),
            json.dumps({"prompt": "only foo", "expect": ["foo"]}, sort_keys=True),
        ]))

    def test_restore_refuses_when_another_active_skill_has_the_same_id(self):
        archived = self.root / "archive" / "skills" / "baz"
        archived.mkdir(parents=True)
        (archived / "SKILL.md").write_text("---\nname: baz\n---\n")
        (archived / ".origin-pack").write_text("pack-web\n")
        (self.root / "packs" / "pack-web" / "skills").mkdir(parents=True)
        (self.root / "skills" / "baz").mkdir()
        (self.root / "skills" / "baz" / "SKILL.md").write_text("---\nname: baz\n---\n")
        self.assertEqual(skill_archive.restore(self.root, "baz"), 2)
        self.assertTrue((archived / "SKILL.md").exists())
        self.assertFalse((self.root / "packs" / "pack-web" / "skills" / "baz").exists())

    def test_restore_ignores_a_same_name_folder_that_is_not_a_skill(self):
        skill = self.root / "packs" / "pack-web" / "skills" / "baz"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: baz\n---\n\nStandalone.\n")
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)
        self.assertEqual(skill_archive.archive(self.root, "baz"), 0)
        (self.root / "skills" / "baz").mkdir()  # leftover folder, no SKILL.md
        self.assertEqual(skill_archive.restore(self.root, "baz"), 0)
        self.assertTrue(skill.joinpath("SKILL.md").is_file())

    def test_golden_eval_travels_with_the_skill(self):
        (self.root / "skills" / "bar" / "SKILL.md").write_text("---\nname: bar\n---\n\nStandalone.\n")
        (self.root / "agents" / "reviewer.md").write_text("---\nname: reviewer\n---\n")
        eval_dir = self.root / "evals" / "golden" / "bar"
        eval_dir.mkdir(parents=True)
        (eval_dir / "task1.yaml").write_text("task: x\n")
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)

        self.assertEqual(skill_archive.archive(self.root, "bar"), 0)
        self.assertFalse(eval_dir.exists())
        self.assertTrue((self.root / "archive" / "skills" / "bar" / "evals" / "task1.yaml").exists())

        self.assertEqual(skill_archive.restore(self.root, "bar"), 0)
        self.assertTrue((eval_dir / "task1.yaml").exists())
        self.assertFalse((self.root / "skills" / "bar" / "evals").exists())

    def test_agent_body_mention_blocks_even_with_drop_agent_refs(self):
        (self.root / "skills" / "bar" / "SKILL.md").write_text("---\nname: bar\n---\n\nStandalone.\n")
        helper = self.root / "agents" / "helper.md"
        helper.write_text(helper.read_text() + "\nLoad the foo skill before coding.\n")
        self.assertIn("agent-text:helper", skill_usage.dependencies(self.root, ["foo", "bar"])["foo"])
        self.assertEqual(skill_archive.archive(self.root, "foo", drop_agents=True), 1)

    def test_agent_named_by_a_skill_is_refused(self):
        (self.root / "skills" / "plan" / "SKILL.md").write_text("---\nname: plan\n---\n\nDelegate to `reviewer`.\n")
        self.assertEqual(skill_archive.archive_agent(self.root, "reviewer"), 1)
        self.assertTrue((self.root / "agents" / "reviewer.md").exists())

    def test_agent_archive_and_restore_round_trip_updates_the_rules_table(self):
        self.assertEqual(skill_archive.archive_agent(self.root, "reviewer"), 0)
        self.assertTrue((self.root / "archive" / "agents" / "reviewer.md").exists())
        text = (self.root / "AGENTS.md").read_text()
        self.assertIn("## Agents (1)", text)
        self.assertNotIn("`reviewer`", text)
        self.assertIn("| `step` | Not an agent row |", text)

        self.assertEqual(skill_archive.restore_agent(self.root, "reviewer"), 0)
        self.assertEqual((self.root / "AGENTS.md").read_text(), RULES)
        self.assertFalse((self.root / "archive" / "agents" / "reviewer.rules-row").exists())

    def test_classify_agent(self):
        old = TODAY - timedelta(days=200)
        make = lambda **kw: skill_usage.Agent(**{"name": "a", "description_tokens": 10, "body_tokens": 100,
                                                  "created": old, **kw})
        self.assertEqual(skill_usage.classify_agent(make(uses=1), TODAY, 90), "KEEP")
        self.assertEqual(skill_usage.classify_agent(make(), TODAY, 90), "ARCHIVE")
        self.assertEqual(skill_usage.classify_agent(make(referenced_by=["skill:create"]), TODAY, 90),
                         "UNUSED-DEPENDED")
        self.assertEqual(skill_usage.classify_agent(make(created=TODAY), TODAY, 90), "NEW")

    def test_restore_unknown_skill_is_a_usage_error(self):
        self.assertEqual(skill_archive.restore(self.root, "nope"), 2)


if __name__ == "__main__":
    unittest.main()

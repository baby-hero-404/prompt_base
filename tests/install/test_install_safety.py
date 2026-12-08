"""install.py never deletes, overwrites or half-writes what it cannot prove it owns."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from unittest import mock

from test_install import InstallTestCase, install, write


def commit_all(repo) -> None:
    for cmd in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c"]):
        subprocess.run(["git", *cmd], cwd=repo, check=True, capture_output=True)


class SkillFolderOwnershipTest(InstallTestCase):
    def test_files_added_or_edited_inside_an_installed_skill_survive_reinstall(self):
        self.run_install("claude")
        skill = self.home / ".claude/skills/alpha"
        write(skill / "mine.txt", "my notes\n")
        (skill / "SKILL.md").write_text("my edited skill\n")
        result = self.run_install("claude")
        self.assertEqual((skill / "mine.txt").read_text(), "my notes\n")
        self.assertEqual((skill / "SKILL.md").read_text(), "my edited skill\n")
        self.assertIn(".claude/skills/alpha/SKILL.md", result["skipped"])
        self.assertTrue((self.home / ".claude/skills/beta/SKILL.md").is_file())
        self.assertIn(".claude/skills/alpha", result["written"])  # still owned: the next reinstall keeps merging

    def test_unmodified_skill_is_replaced_by_the_new_version(self):
        self.run_install("claude")
        (self.repo / "skills/alpha/SKILL.md").write_text("---\nname: alpha\n---\nnew\n")
        self.run_install("claude")
        self.assertIn("new", (self.home / ".claude/skills/alpha/SKILL.md").read_text())

    def test_record_from_an_older_version_without_hashes_still_reinstalls(self):
        self.run_install("claude")
        record = json.loads((self.home / install.RECORD).read_text())
        del record["files"]
        (self.home / install.RECORD).write_text(json.dumps(record))
        result = self.run_install("claude")
        self.assertEqual(result["skipped"], [])
        self.assertTrue((self.home / ".claude/skills/alpha/SKILL.md").is_file())


class OlderRecordTest(InstallTestCase):
    def downgrade_record(self):
        record = json.loads((self.home / install.RECORD).read_text())
        del record["files"]
        (self.home / install.RECORD).write_text(json.dumps(record))

    def test_older_record_keeps_user_files_it_cannot_verify(self):
        self.run_install("claude")
        skill = self.home / ".claude/skills/alpha"
        write(skill / "mine.txt", "my notes\n")
        self.downgrade_record()
        self.run_install("claude")
        self.assertEqual((skill / "mine.txt").read_text(), "my notes\n")
        self.assertTrue((skill / "SKILL.md").is_file())

    def test_older_record_keeps_an_edited_file_but_replaces_released_ones(self):
        self.run_install("claude")
        (self.home / ".claude/skills/alpha/SKILL.md").write_text("my edit\n")
        self.downgrade_record()
        result = self.run_install("claude")
        self.assertEqual((self.home / ".claude/skills/alpha/SKILL.md").read_text(), "my edit\n")
        self.assertIn(".claude/skills/alpha/SKILL.md", result["skipped"])
        self.assertTrue((self.home / ".claude/skills/beta/SKILL.md").is_file())

    def test_older_record_replaces_a_skill_from_an_earlier_release_in_git_history(self):
        commit_all(self.repo)
        (self.repo / "skills/beta/SKILL.md").write_text("---\nname: beta\n---\nv2\n")
        self.run_install("claude")  # installs v2
        (self.home / ".claude/skills/beta/SKILL.md").write_text("---\nname: beta\n---\n")  # the committed v1
        self.downgrade_record()
        result = self.run_install("claude")
        self.assertIn("v2", (self.home / ".claude/skills/beta/SKILL.md").read_text())
        self.assertNotIn(".claude/skills/beta/SKILL.md", result["skipped"])

    def test_identical_file_already_there_is_not_taken_over(self):
        self.run_install("claude")
        skill_md = self.home / ".claude/skills/alpha/SKILL.md"
        shipped_next = "---\nname: alpha\n---\nnew\n"
        skill_md.write_text(shipped_next)  # user edit that happens to equal the next release
        (self.repo / "skills/alpha/SKILL.md").write_text(shipped_next)
        self.run_install("claude")
        record = json.loads((self.home / install.RECORD).read_text())
        self.assertNotIn("SKILL.md", record["files"]["claude"][".claude/skills/alpha"])
        (self.repo / "skills/alpha/SKILL.md").write_text("---\nname: alpha\n---\nnewer\n")
        self.run_install("claude")
        self.assertEqual(skill_md.read_text(), shipped_next)


class SymlinkAndStagingTest(InstallTestCase):
    def test_symlinked_folder_inside_a_skill_is_never_followed(self):
        write(self.repo / "skills/alpha/sub/x.md", "shipped\n")
        self.run_install("claude")
        outside = self.home / "shared"
        write(outside / "x.md", "shipped\n")
        sub = self.home / ".claude/skills/alpha/sub"
        for f in sub.iterdir():
            f.unlink()
        sub.rmdir()
        sub.symlink_to(outside)
        self.run_install("claude")
        self.assertEqual((outside / "x.md").read_text(), "shipped\n")

    def test_existing_hidden_stage_folder_is_not_deleted(self):
        mine = write(self.home / ".claude/skills/.alpha.pb-stage/notes.txt", "mine\n")
        self.run_install("claude")
        self.assertEqual(mine.read_text(), "mine\n")

    def test_write_error_while_merging_fails_the_install_and_keeps_ownership(self):
        self.run_install("claude")
        write(self.home / ".claude/skills/alpha/mine.txt", "mine\n")
        (self.home / ".claude/skills/alpha/SKILL.md").write_text("my edit\n")
        (self.repo / "skills/alpha/extra.md").write_text("new file\n")
        real_replace = install.os.replace

        def failing(src, dst):
            if ".pb-stage" in str(src):
                raise OSError("disk full")
            real_replace(src, dst)

        with mock.patch.object(install.os, "replace", failing):
            with self.assertRaises(install.InstallError):
                self.run_install("claude")
        record = json.loads((self.home / install.RECORD).read_text())
        self.assertIn(".claude/skills/alpha", record["tools"]["claude"])
        self.run_install("claude")
        self.assertTrue((self.home / ".claude/skills/alpha/extra.md").is_file())


class UpgradeFailureTest(InstallTestCase):
    def test_copy_failure_during_upgrade_leaves_the_old_install_working(self):
        self.run_install("claude")
        (self.repo / "skills/alpha/SKILL.md").write_text("---\nname: alpha\n---\nnew\n")
        (self.repo / "skills/beta/SKILL.md").write_text("---\nname: beta\n---\nnew\n")
        real_copy, calls = install.copy, []

        def flaky(src, dest, tool):
            calls.append(dest)
            if len(calls) == 2:
                raise OSError("disk full")
            real_copy(src, dest, tool)

        with mock.patch.object(install, "copy", flaky):
            with self.assertRaises(install.InstallError):
                self.run_install("claude")
        for name in ("alpha", "beta"):
            self.assertTrue((self.home / f".claude/skills/{name}/SKILL.md").is_file(), name)
            self.assertNotIn("new", (self.home / f".claude/skills/{name}/SKILL.md").read_text())

    def test_interruption_after_the_first_publish_is_recovered_with_ownership(self):
        self.run_install("claude")
        (self.repo / "skills/alpha/SKILL.md").write_text("---\nname: alpha\n---\nnew\n")
        (self.repo / "skills/beta/SKILL.md").write_text("---\nname: beta\n---\nnew\n")
        real_replace, published = install.os.replace, []

        def interrupted(src, dst):
            if ".pb-stage" in str(src):
                published.append(dst)
                if len(published) == 2:
                    raise OSError("killed")
            real_replace(src, dst)

        with mock.patch.object(install.os, "replace", interrupted):
            with self.assertRaises(install.InstallError):
                self.run_install("claude")
        record = json.loads((self.home / install.RECORD).read_text())
        self.assertIn(".claude/skills/alpha", record["tools"]["claude"])  # the published one is owned
        result = self.run_install("claude")
        self.assertEqual(result["skipped"], [])
        for name in ("alpha", "beta"):
            self.assertIn("new", (self.home / f".claude/skills/{name}/SKILL.md").read_text())


class MalformedStateTest(InstallTestCase):
    def test_symlink_replacing_a_recorded_skill_is_left_alone(self):
        self.run_install("claude")
        mine = self.home / "my-alpha"
        write(mine / "SKILL.md", "my own skill\n")
        skill = self.home / ".claude/skills/alpha"
        for f in skill.iterdir():
            f.unlink()
        skill.rmdir()
        skill.symlink_to(mine)
        result = self.run_install("claude")
        self.assertTrue(skill.is_symlink())
        self.assertEqual((mine / "SKILL.md").read_text(), "my own skill\n")
        self.assertIn(".claude/skills/alpha", result["skipped"])

    def test_symlinked_skills_folder_leading_outside_home_is_not_touched(self):
        self.run_install("claude")
        outside = self.home.parent / "outside-skills"
        write(outside / "alpha/SKILL.md", "elsewhere\n")
        shutil_target = self.home / ".claude/skills"
        import shutil
        shutil.rmtree(shutil_target)
        shutil_target.symlink_to(outside)
        self.run_install("claude")
        self.assertEqual((outside / "alpha/SKILL.md").read_text(), "elsewhere\n")

    def test_null_manifest_does_not_authorise_deleting_the_folder(self):
        self.run_install("claude")
        write(self.home / ".claude/skills/alpha/mine.txt", "mine\n")
        record = json.loads((self.home / install.RECORD).read_text())
        record["files"]["claude"][".claude/skills/alpha"] = None
        (self.home / install.RECORD).write_text(json.dumps(record))
        self.run_install("claude")
        self.assertEqual((self.home / ".claude/skills/alpha/mine.txt").read_text(), "mine\n")


class InterruptedInstallTest(InstallTestCase):
    def test_failed_copy_leaves_nothing_half_written_and_next_run_recovers(self):
        real_copy = install.copy
        calls = []

        def flaky(src, dest, tool):
            calls.append(dest)
            if len(calls) == 2:
                real_copy(src, dest, tool)
                raise OSError("disk full")
            real_copy(src, dest, tool)

        with mock.patch.object(install, "copy", flaky):
            with self.assertRaises(install.InstallError):
                self.run_install("claude")
        skills = self.home / ".claude/skills"
        self.assertFalse([p.name for p in skills.iterdir() if p.name.startswith(".")], "staging folder left behind")
        result = self.run_install("claude")
        self.assertEqual(result["skipped"], [])
        for name in ("alpha", "beta", "init-memory"):
            self.assertTrue((skills / name / "SKILL.md").is_file(), name)


class LegacyWorkflowTest(InstallTestCase):
    def test_user_workflow_named_like_a_skill_is_not_a_legacy_footprint_or_deleted(self):
        mine = write(self.home / ".claude/global_workflows/beta.md", "my own workflow\n")
        self.run_install("claude", packs="none")
        self.assertEqual(mine.read_text(), "my own workflow\n")

    def test_user_workflow_survives_even_with_a_real_legacy_footprint(self):
        write(self.home / ".claude/ARCHITECTURE.md", "legacy marker\n")
        mine = write(self.home / ".claude/global_workflows/plan.md", "my plan workflow\n")
        write(self.repo / "archive/workflows/plan.md", "shipped plan\n")
        result = self.run_install("claude", packs="none")
        self.assertEqual(mine.read_text(), "my plan workflow\n")
        self.assertIn(".claude/global_workflows/plan.md", result["skipped"])

    def test_workflow_from_an_earlier_release_in_git_history_is_replaced(self):
        write(self.repo / "global_workflows/beta.md", "old release\n")
        commit_all(self.repo)
        (self.repo / "global_workflows/beta.md").unlink()
        write(self.home / ".claude/ARCHITECTURE.md", "legacy marker\n")
        old = write(self.home / ".claude/global_workflows/beta.md", "old release\n")
        self.run_install("claude")
        self.assertFalse(old.exists())


class SymlinkWorkflowTest(InstallTestCase):
    def test_alias_of_the_users_own_workflow_is_kept(self):
        write(self.home / ".claude/ARCHITECTURE.md", "legacy marker\n")
        mine = write(self.home / ".claude/global_workflows/my-flow.md", "mine\n")
        alias = self.home / ".claude/commands/my-flow.md"
        alias.parent.mkdir(parents=True)
        alias.symlink_to(mine)
        self.run_install("claude", packs="none")
        self.assertTrue(alias.is_symlink())

    def test_symlinked_workflow_with_foreign_content_is_kept(self):
        write(self.home / ".claude/ARCHITECTURE.md", "legacy marker\n")
        target = write(self.repo / "docs/notes.md", "not a shipped workflow\n")
        link = self.home / ".claude/global_workflows/plan.md"
        link.parent.mkdir(parents=True)
        link.symlink_to(target)
        self.run_install("claude", packs="none")
        self.assertTrue(link.is_symlink())


class ToolsLinkTest(InstallTestCase):
    def setUp(self):
        super().setUp()
        (self.home / ".agents/tools").mkdir(parents=True)
        write(self.home / ".claude/ARCHITECTURE.md", "legacy marker\n")
        (self.home / ".claude/tools").symlink_to(self.home / ".agents/tools")

    def test_link_stays_while_a_custom_hook_still_uses_it(self):
        write(self.home / ".claude/settings.json", json.dumps(
            {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "python3 $HOME/.claude/tools/mine.py"}]}]}}))
        self.run_install("claude")
        self.assertTrue((self.home / ".claude/tools").is_symlink())

    def test_twin_under_another_matcher_does_not_count_as_migrated(self):
        write(self.home / ".claude/settings.json", json.dumps({"hooks": {"Stop": [
            {"matcher": "a", "hooks": [{"type": "command", "command": "python3 $HOME/.claude/tools/gate.py"}]},
            {"matcher": "b", "hooks": [{"type": "command", "command": "python3 $HOME/.agents/tools/gate.py"}]}]}}))
        self.run_install("claude")
        self.assertTrue((self.home / ".claude/tools").is_symlink())

    def test_link_is_removed_when_only_migrated_hooks_use_it(self):
        write(self.repo / "settings.json", json.dumps({"hooks": {"Stop": [{"matcher": "", "hooks": [
            {"type": "command", "command": "python3 $HOME/.agents/tools/gate.py"}]}]}}))
        write(self.home / ".claude/settings.json", json.dumps({"hooks": {"Stop": [{"hooks": [
            {"type": "command", "command": "python3 $HOME/.claude/tools/gate.py"},
            {"type": "command", "command": "python3 $HOME/.agents/tools/gate.py"}]}]}}))
        self.run_install("claude")
        self.assertFalse((self.home / ".claude/tools").exists())


class SharedRuntimeTest(InstallTestCase):
    def setUp(self):
        super().setUp()
        self.tools = self.home / ".agents/tools"

    def runtime(self):
        return install.install_runtime(self.home, self.repo)

    def test_copies_new_files_and_updates_its_own_unmodified_ones(self):
        write(self.repo / "tools/gate.py", "v1\n")
        self.assertEqual(self.runtime()["written"], ["gate.py"])
        (self.repo / "tools/gate.py").write_text("v2\n")
        self.assertEqual(self.runtime()["written"], ["gate.py"])
        self.assertEqual((self.tools / "gate.py").read_text(), "v2\n")

    def test_same_name_file_it_did_not_write_is_kept(self):
        write(self.repo / "tools/gate.py", "shipped\n")
        mine = write(self.tools / "gate.py", "my own tool\n")
        result = self.runtime()
        self.assertEqual(mine.read_text(), "my own tool\n")
        self.assertEqual(result["kept"], ["gate.py"])

    def test_file_edited_after_install_is_kept(self):
        write(self.repo / "tools/gate.py", "v1\n")
        self.runtime()
        (self.tools / "gate.py").write_text("my edit\n")
        (self.repo / "tools/gate.py").write_text("v2\n")
        self.assertEqual(self.runtime()["kept"], ["gate.py"])
        self.assertEqual((self.tools / "gate.py").read_text(), "my edit\n")

    def test_tool_importing_a_kept_tool_is_not_upgraded_alone(self):
        write(self.repo / "tools/core.py", "def api(): ...\n")
        write(self.repo / "tools/user.py", "import core\nVERSION = 2\n")
        write(self.tools / "core.py", "my customised core\n")
        write(self.tools / "user.py", "import core\nVERSION = 1\n")
        import hashlib
        old = (self.tools / "user.py").read_bytes()
        install.save_record(self.home, {"version": 1, "packs": [], "tools": {},
                                        "runtime": {"user.py": hashlib.sha256(old).hexdigest()}})
        result = self.runtime()
        self.assertEqual(sorted(result["kept"]), ["core.py", "user.py"])
        self.assertEqual((self.tools / "user.py").read_bytes(), old)

    def test_copy_from_an_earlier_release_is_updated_without_a_record(self):
        write(self.repo / "tools/gate.py", "v1\n")
        commit_all(self.repo)
        (self.repo / "tools/gate.py").write_text("v2\n")
        write(self.tools / "gate.py", "v1\n")
        self.assertEqual(self.runtime()["written"], ["gate.py"])
        self.assertEqual((self.tools / "gate.py").read_text(), "v2\n")


if __name__ == "__main__":
    unittest.main()

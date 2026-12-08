from __future__ import annotations

import io
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from typing import ClassVar
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import install_dev_tools as installer
from dev_tool_integrations import register_mcp


class SelectionTest(unittest.TestCase):
    groups: ClassVar[list] = [("Search", "find code", ["rg", "fd"]), ("Checks", "verify code", ["trivy"])]

    def test_enter_confirms_every_tool_by_default(self):
        with patch("builtins.input", return_value=""), patch("builtins.print"):
            self.assertEqual(installer.select_tools(self.groups, "ask", interactive=True), ["rg", "fd", "trivy"])

    def test_numbers_toggle_tools_before_confirmation(self):
        with patch("builtins.input", side_effect=["bogus", "2,3", "3", ""]), patch("builtins.print"):
            self.assertEqual(installer.select_tools(self.groups, "ask", interactive=True), ["rg", "trivy"])

    def test_cancellation_does_not_install_anything(self):
        with patch("builtins.input", return_value="n"), patch("builtins.print"):
            self.assertEqual(installer.select_tools(self.groups, "ask", interactive=True), [])

    def test_noninteractive_runs_only_when_enabled(self):
        with patch("builtins.input") as prompt:
            self.assertEqual(installer.select_tools(self.groups, "ask", interactive=False), [])
            self.assertEqual(installer.select_tools(self.groups, "no", interactive=True), [])
            self.assertEqual(installer.select_tools(self.groups, "yes", interactive=False), ["rg", "fd", "trivy"])
        prompt.assert_not_called()


class ArchiveTest(unittest.TestCase):
    def archive(self, name: str) -> io.BytesIO:
        result = io.BytesIO()
        with tarfile.open(fileobj=result, mode="w:gz") as archive:
            content = b"example executable"
            member = tarfile.TarInfo(name)
            member.size = len(content)
            archive.addfile(member, io.BytesIO(content))
        result.seek(0)
        return result

    def test_only_expected_executable_is_read(self):
        self.assertEqual(
            installer.archive_binary(self.archive("release/tool"), "tool"),
            b"example executable",
        )

    def test_traversal_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsafe archive"):
            installer.archive_binary(self.archive("../tool"), "tool")

    def test_checksum_mismatch_leaves_no_binary(self):
        release = {"repo": "owner/project", "tag": "v1", "assets": {
            "linux-x86_64": ["tool-linux", "0" * 64],
        }}
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            with patch.object(installer, "urlopen", return_value=io.BytesIO(b"unverified")), self.assertRaisesRegex(
                ValueError, "SHA-256 mismatch"
            ):
                installer.install_release("tool", release, directory, "linux-x86_64")
            self.assertEqual(list(directory.iterdir()), [])

    def test_catalog_has_sha256_for_every_native_platform(self):
        catalog = json.loads(installer.CATALOG.read_text(encoding="utf-8"))
        for name, release in catalog["releases"].items():
            self.assertEqual(set(release["assets"]), {
                "linux-x86_64", "linux-aarch64", "darwin-x86_64", "darwin-aarch64",
            })
            for filename, digest in release["assets"].values():
                with self.subTest(tool=name, asset=filename):
                    self.assertEqual(len(bytes.fromhex(digest)), 32)


class ExistingToolTest(unittest.TestCase):
    def test_existing_binary_is_wrapped_without_being_replaced(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            executable = home / "trivy"
            executable.write_text("existing", encoding="utf-8")
            executable.chmod(0o755)
            with patch.object(installer, "find_tool", return_value=executable), patch.object(
                installer, "install_missing"
            ) as install_missing:
                launcher = installer.ensure_tool("trivy", {}, home)
            install_missing.assert_not_called()
            self.assertEqual(executable.read_text(encoding="utf-8"), "existing")
            self.assertIn("TRIVY_DISABLE_TELEMETRY=true", launcher.read_text())
            self.assertTrue((home / ".local/bin/trivy").samefile(launcher))
            with patch.object(installer, "find_tool", return_value=home / ".local/bin/trivy"):
                self.assertEqual(installer.ensure_tool("trivy", {}, home), launcher)

    def test_platform_aliases_match_catalog_keys(self):
        self.assertEqual(installer.platform_key("Linux", "amd64"), "linux-x86_64")
        self.assertEqual(installer.platform_key("Darwin", "arm64"), "darwin-aarch64")
        self.assertIsNone(installer.platform_key("Windows", "AMD64"))


class IntegrationTest(unittest.TestCase):
    def test_json_registration_keeps_existing_entries(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "mcp_config.json"
            config = {"mcpServers": {"existing": {"command": "existing-command"}}, "other": True}
            path.write_text(json.dumps(config), encoding="utf-8")
            register_mcp(path, Path("/tools/headroom"))
            result = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(result["other"], True)
            self.assertEqual(result["mcpServers"]["existing"], config["mcpServers"]["existing"])
            self.assertEqual(result["mcpServers"]["headroom"], {
                "command": "/tools/headroom", "args": ["mcp", "serve"],
            })
            register_mcp(path, Path("/other/headroom"))
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), result)

    def test_invalid_existing_configuration_is_preserved(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "mcp_config.json"
            path.write_text("{invalid", encoding="utf-8")
            with self.assertRaises(ValueError):
                register_mcp(path, Path("/tools/headroom"))
            self.assertEqual(path.read_text(encoding="utf-8"), "{invalid")

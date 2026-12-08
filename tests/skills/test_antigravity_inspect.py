"""antigravity-ops inspector: sandbox variables of the calling app must not decide the install type."""
import importlib.util
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

PATH = Path(__file__).resolve().parents[2] / "skills" / "antigravity-ops" / "scripts" / "inspect_environment.py"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("inspect_environment", PATH)
inspector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inspector)


class ContainerDetectionTest(unittest.TestCase):
    def detect(self, **env):
        clean = {k: v for k, v in os.environ.items() if k not in ("FLATPAK_ID", "SNAP", "SNAP_NAME", "APPIMAGE")}
        with mock.patch.dict(os.environ, {**clean, **env}, clear=True):
            return inspector.detect_container_install()

    def test_variables_of_another_application_are_ignored(self):
        self.assertIsNone(self.detect(FLATPAK_ID="org.mozilla.firefox"))
        self.assertIsNone(self.detect(SNAP="/snap/code/1", SNAP_NAME="code"))
        self.assertIsNone(self.detect(APPIMAGE="/home/u/Apps/Obsidian.AppImage"))
        self.assertIsNone(self.detect(APPIMAGE="/opt/antigravity-tools/Obsidian.AppImage"))
        self.assertIsNone(self.detect(SNAP="/snap/code/1"))

    def test_variables_naming_antigravity_are_used(self):
        self.assertEqual(self.detect(FLATPAK_ID="com.google.Antigravity")["type"], "flatpak")
        self.assertEqual(self.detect(SNAP="/snap/antigravity/9")["type"], "snap")
        self.assertEqual(self.detect(APPIMAGE="/opt/Antigravity.AppImage")["type"], "appimage")


if __name__ == "__main__":
    unittest.main()

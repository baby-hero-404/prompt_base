"""ux-ui-pro-max persistence: a page override must not replace an existing MASTER.md."""
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "packs" / "pack-web" / "skills" / "ux-ui-pro-max" / "scripts"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPTS))
import design_system  # noqa: E402


def master_of(out: Path) -> Path:
    return next(out.glob("docs/design-system/*/MASTER.md"))


class PersistTest(unittest.TestCase):
    def generate(self, out: Path, query: str, page=None):
        system = design_system.DesignSystemGenerator().generate(query, "demo")
        design_system.persist_design_system(system, page, str(out), query)

    def test_page_override_keeps_existing_master(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            self.generate(out, "saas dashboard")
            master = master_of(out)
            master.write_text("# my hand-edited master\n")
            self.generate(out, "playful kids game", page="home")
            self.assertEqual(master.read_text(), "# my hand-edited master\n")
            self.assertTrue((master.parent / "pages" / "home.md").is_file())

    def test_page_override_creates_master_when_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.generate(Path(tmp), "saas dashboard", page="home")
            self.assertTrue(master_of(Path(tmp)).is_file())

    def test_persist_without_page_rewrites_master(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            self.generate(out, "saas dashboard")
            master_of(out).write_text("stale\n")
            self.generate(out, "saas dashboard")
            self.assertNotEqual(master_of(out).read_text(), "stale\n")


if __name__ == "__main__":
    unittest.main()

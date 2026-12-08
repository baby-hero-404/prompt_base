"""Tests for packs/pack-specialty/skills/pdf-report-writing/scripts. Standard library only.

Run: python3 -m unittest discover -s tests/skills -p "test_*.py"
Integration tests need poppler-utils and are skipped without it.
"""
from __future__ import annotations

import importlib.util
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of the installed skill folder
SCRIPTS = Path(__file__).resolve().parents[2] / "packs" / "pack-specialty" / "skills" / "pdf-report-writing" / "scripts"
HAS_POPPLER = all(shutil.which(t) for t in ("pdfinfo", "pdffonts", "pdftotext", "pdftoppm"))


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclasses look the module up while the class is created
    spec.loader.exec_module(module)
    return module


generate = load("generate_pdf")
validate = load("validate_pdf")
layout = load("check_layout")

PDFFONTS_OUTPUT = """\
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
ABCDEF+NotoSans-Regular              CID TrueType      Identity-H       yes yes yes      7  0
Helvetica                            Type 1            Standard         no  no  no       5  0
"""


def minimal_pdf(catalog_extra: bytes = b"", info: bytes | None = None, text: str = "Hello report") -> bytes:
    """A one-page PDF with a non-embedded Helvetica font."""
    stream = f"BT /F1 24 Tf 72 720 Td ({text}) Tj ET".encode()
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R " + catalog_extra + b">>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R"
        b" /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    if info is not None:
        objs.append(info)
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    for off in offsets:
        out += b"%010d 00000 n \n" % off
    info_ref = b" /Info 6 0 R" if info is not None else b""
    out += b"trailer\n<< /Size %d /Root 1 0 R%s >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, info_ref, xref)
    return bytes(out)


class PickEngineTest(unittest.TestCase):
    def test_typst_source_uses_typst(self):
        self.assertEqual(generate.pick_engine(Path("r.typ"), "auto"), "typst")

    def test_explicit_engine_wins(self):
        self.assertEqual(generate.pick_engine(Path("r.html"), "chromium"), "chromium")

    def test_html_source_uses_an_html_engine(self):
        self.assertIn(generate.pick_engine(Path("r.html"), "auto"), {"weasyprint", "chromium"})

    def test_unknown_extension_is_rejected(self):
        with self.assertRaises(ValueError):
            generate.pick_engine(Path("r.docx"), "auto")


class BuildCommandTest(unittest.TestCase):
    def test_typst_ua_and_fonts(self):
        cmd = generate.build_command("typst", Path("r.typ"), Path("r.pdf"), True, Path("fonts"))
        self.assertEqual(cmd, ["typst", "compile", "--pdf-standard", "ua-1", "--font-path", "fonts", "r.typ", "r.pdf"])

    def test_weasyprint_without_ua(self):
        cmd = generate.build_command("weasyprint", Path("r.html"), Path("r.pdf"), False, None)
        self.assertEqual(cmd, ["weasyprint", "r.html", "r.pdf"])

    def test_chromium_has_no_command_line(self):
        with self.assertRaises(ValueError):
            generate.build_command("chromium", Path("r.html"), Path("r.pdf"), False, None)

    def test_missing_source_is_a_usage_error(self):
        self.assertEqual(generate.main(["does-not-exist.typ"]), 2)


class ValidateEvaluateTest(unittest.TestCase):
    GOOD_INFO = {"Title": "Water access review", "Tagged": "yes", "Pages": "12", "Page size": "595 x 842 pts (A4)"}
    GOOD_FONTS = [{"name": "NotoSans", "emb": "yes", "sub": "yes", "uni": "yes"}]

    def levels(self, checks):
        return {c.name: c.level for c in checks}

    def test_well_formed_pdf_has_no_fail_or_warn(self):
        raw = b"/StructTreeRoot 8 0 R /Lang (en) /Outlines 9 0 R"
        checks = validate.evaluate(self.GOOD_INFO, self.GOOD_FONTS, "some words", raw)
        self.assertEqual({c.level for c in checks}, {"PASS"})

    def test_marked_but_no_structure_tree_warns(self):
        checks = validate.evaluate(self.GOOD_INFO, self.GOOD_FONTS, "words", b"/Lang /Outlines")
        self.assertEqual(self.levels(checks)["structure-tree"], "WARN")

    def test_missing_title_tags_and_text_fail(self):
        checks = validate.evaluate({"Tagged": "no"}, self.GOOD_FONTS, "  ", b"")
        levels = self.levels(checks)
        self.assertEqual(levels["title"], "FAIL")
        self.assertEqual(levels["tagged"], "FAIL")
        self.assertEqual(levels["text"], "FAIL")
        self.assertEqual(levels["language"], "WARN")
        self.assertEqual(levels["outline"], "WARN")

    def test_unembedded_font_fails(self):
        fonts = validate.parse_pdffonts(PDFFONTS_OUTPUT)
        checks = validate.evaluate(self.GOOD_INFO, fonts, "text", b"/Lang /Outlines")
        levels = self.levels(checks)
        self.assertEqual(levels["fonts-embedded"], "FAIL")
        self.assertEqual(levels["fonts-unicode"], "WARN")


class ParseTest(unittest.TestCase):
    def test_parse_pdffonts_handles_spaces_in_type(self):
        rows = validate.parse_pdffonts(PDFFONTS_OUTPUT)
        self.assertEqual([r["name"] for r in rows], ["ABCDEF+NotoSans-Regular", "Helvetica"])
        self.assertEqual([r["emb"] for r in rows], ["yes", "no"])
        self.assertEqual([r["uni"] for r in rows], ["yes", "no"])

    def test_parse_pdffonts_without_table(self):
        self.assertEqual(validate.parse_pdffonts(""), [])

    def test_parse_pdfinfo(self):
        info = validate.parse_pdfinfo("Title:          Q3 report\nTagged:         yes\nPages:          3\n")
        self.assertEqual(info["Title"], "Q3 report")
        self.assertEqual(info["Tagged"], "yes")

    def test_parse_page_sizes(self):
        text = "Page    1 size:  595.28 x 841.89 pts (A4)\nPage    1 rot:   0\nPage    2 size:  612 x 792 pts (letter)\n"
        self.assertEqual(layout.parse_page_sizes(text), {1: (595, 842), 2: (612, 792)})


class LayoutEvaluateTest(unittest.TestCase):
    def test_consistent_pages_pass(self):
        findings = layout.evaluate({1: (595, 842), 2: (595, 842)}, {1: 40, 2: 300})
        self.assertEqual([lvl for lvl, _ in findings], ["PASS"])

    def test_mixed_sizes_and_blank_page_warn(self):
        findings = layout.evaluate({1: (595, 842), 2: (612, 792), 3: (595, 842)}, {1: 10, 2: 0, 3: 50})
        self.assertEqual([lvl for lvl, _ in findings], ["WARN", "WARN"])
        self.assertIn("[2]", findings[0][1])

    def test_image_only_pdf_fails(self):
        findings = layout.evaluate({1: (595, 842)}, {1: 0})
        self.assertEqual(findings[0][0], "FAIL")

    def test_zero_pages_fails(self):
        self.assertEqual(layout.evaluate({}, {}), [("FAIL", "PDF has 0 readable pages")])


class VeraPdfOutputTest(unittest.TestCase):
    def test_fail_status_line_is_detected(self):
        self.assertTrue(validate.FAIL_LINE.search("PASS /a/ok.pdf\nFAIL /a/report.pdf ua1\n"))

    def test_fail_inside_a_path_is_ignored(self):
        self.assertIsNone(validate.FAIL_LINE.search("PASS /reports/FAIL_draft.pdf ua1\n"))


@unittest.skipUnless(HAS_POPPLER, "poppler-utils not installed")
class IntegrationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, data: bytes) -> Path:
        path = self.dir / "report.pdf"
        path.write_bytes(data)
        return path

    def test_bare_pdf_fails_validation(self):
        pdf = self.write(minimal_pdf())
        self.assertEqual(validate.main([str(pdf)]), 1)

    def test_title_and_tags_are_read_but_unembedded_font_still_fails(self):
        pdf = self.write(minimal_pdf(
            catalog_extra=b"/MarkInfo << /Marked true >> /Lang (en) ",
            info=b"<< /Title (Water access review) >>",
        ))
        info = validate.parse_pdfinfo(validate.run(["pdfinfo", str(pdf)]).stdout)
        self.assertEqual(info["Title"], "Water access review")
        self.assertEqual(info["Tagged"], "yes")
        self.assertEqual(validate.main([str(pdf)]), 1)  # Helvetica is not embedded

    def test_layout_writes_previews(self):
        pdf = self.write(minimal_pdf())
        out = self.dir / "preview"
        self.assertEqual(layout.main([str(pdf), "--out", str(out)]), 0)
        self.assertEqual(len(list(out.glob("page*.png"))), 1)

    def test_missing_file_is_a_usage_error(self):
        self.assertEqual(validate.main([str(self.dir / "nope.pdf")]), 2)
        self.assertEqual(layout.main([str(self.dir / "nope.pdf")]), 2)


def fake_run(failing: str, pages: int = 2):
    """Stand-in for the poppler `run` helper: every tool succeeds except `failing`."""
    def run(cmd, timeout=60):
        tool = cmd[0]
        if tool == failing:
            return subprocess.CompletedProcess(cmd, 1, "", f"{tool} exploded")
        if tool == "pdfinfo" and "-f" in cmd:
            return subprocess.CompletedProcess(cmd, 0, "", "")  # prints no per-page sizes
        if tool == "pdfinfo":
            return subprocess.CompletedProcess(cmd, 0, f"Title: t\nTagged: yes\nPages: {pages}\n", "")
        if tool == "pdffonts":
            return subprocess.CompletedProcess(cmd, 0, PDFFONTS_OUTPUT, "")
        return subprocess.CompletedProcess(cmd, 0, "words here", "")
    return run


class ToolFailureTest(unittest.TestCase):
    def run_main(self, module, failing, argv):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "a.pdf"
            pdf.write_bytes(minimal_pdf())
            with mock.patch.object(module, "run", fake_run(failing)), \
                 mock.patch.object(module.shutil, "which", return_value="/usr/bin/x"), \
                 mock.patch("sys.stderr", new_callable=io.StringIO) as err, \
                 mock.patch("sys.stdout", new_callable=io.StringIO):
                return module.main([str(pdf), *argv]), err.getvalue()

    def test_pdffonts_failure_is_a_verification_error_not_a_warning(self):
        code, err = self.run_main(validate, "pdffonts", [])
        self.assertEqual(code, 2)
        self.assertIn("pdffonts", err)

    def test_missing_page_sizes_are_an_error_not_consistent_size(self):
        code, err = self.run_main(layout, "none", ["--no-previews"])
        self.assertEqual(code, 2)
        self.assertIn("page", err)


if __name__ == "__main__":
    unittest.main()

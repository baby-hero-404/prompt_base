#!/usr/bin/env python3
"""Check a report PDF's structure: title, tags, fonts, text, language, outline, PDF/UA.

Standard library only. Uses poppler-utils (pdfinfo, pdffonts, pdftotext) and, with
--ua, veraPDF when it is installed. Machine checks only: alt text quality and
reading order still need a human look.

Exit codes: 0 no FAIL, 1 at least one FAIL, 2 usage error or poppler missing.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

POPPLER = ("pdfinfo", "pdffonts", "pdftotext")
FAIL_LINE = re.compile(r"^\s*FAIL\b", re.MULTILINE)


@dataclass(frozen=True)
class Check:
    level: str  # PASS, WARN, FAIL
    name: str
    detail: str


def run(cmd: list[str], timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)


def parse_pdfinfo(text: str) -> dict[str, str]:
    """`pdfinfo` prints `Key:   value` lines."""
    info: dict[str, str] = {}
    for line in text.splitlines():
        key, sep, value = line.partition(":")
        if sep:
            info[key.strip()] = value.strip()
    return info


def parse_pdffonts(text: str) -> list[dict[str, str]]:
    """Rows of the `pdffonts` table below its dashed line.

    Columns end with `emb sub uni object-number generation`; type and encoding may
    contain spaces and long names shift columns, so read the fixed fields from the right.
    """
    lines = text.splitlines()
    dash_index = next((i for i, line in enumerate(lines) if line.startswith("---")), None)
    if dash_index is None:
        return []
    rows = []
    for line in lines[dash_index + 1:]:
        tokens = line.split()
        if len(tokens) < 6:
            continue
        rows.append({"name": tokens[0], "emb": tokens[-5], "sub": tokens[-4], "uni": tokens[-3]})
    return rows


def evaluate(info: dict[str, str], fonts: list[dict[str, str]], text: str, raw: bytes) -> list[Check]:
    checks: list[Check] = []

    title = info.get("Title", "")
    checks.append(Check("PASS", "title", title) if title
                  else Check("FAIL", "title", "no document title; set it in the source"))

    tagged = info.get("Tagged", "").lower()
    checks.append(Check("PASS", "tagged", "tag tree present") if tagged == "yes"
                  else Check("FAIL", "tagged", "not tagged; enable tagging in the engine"))

    if not fonts:
        checks.append(Check("WARN", "fonts", "no fonts listed (image-only or empty PDF?)"))
    else:
        unembedded = [f.get("name", "?") for f in fonts if f.get("emb", "").lower() != "yes"]
        checks.append(Check("FAIL", "fonts-embedded", "not embedded: " + ", ".join(unembedded)) if unembedded
                      else Check("PASS", "fonts-embedded", f"{len(fonts)} font(s) embedded"))
        no_unicode = [f.get("name", "?") for f in fonts if f.get("uni", "").lower() != "yes"]
        if no_unicode:
            checks.append(Check("WARN", "fonts-unicode", "no Unicode map (copy/search may break): "
                                + ", ".join(no_unicode)))

    checks.append(Check("PASS", "text", f"{len(text.split())} words extracted") if text.strip()
                  else Check("FAIL", "text", "no extractable text; output is image-only or empty"))

    # Catalog entries can sit inside compressed object streams, so absence is only a warning.
    if tagged == "yes" and b"/StructTreeRoot" not in raw:
        checks.append(Check("WARN", "structure-tree", "marked as tagged but no /StructTreeRoot marker found"))
    if b"/Lang" not in raw:
        checks.append(Check("WARN", "language", "no /Lang marker found; set the document language"))
    if b"/Outlines" not in raw:
        checks.append(Check("WARN", "outline", "no /Outlines marker found; bookmarks may be missing"))

    pages = info.get("Pages", "?")
    checks.append(Check("PASS", "pages", f"{pages} page(s), {info.get('Page size', 'unknown size')}"))
    return checks


def verapdf_check(pdf: Path) -> Check:
    if not shutil.which("verapdf"):
        return Check("WARN", "pdf-ua", "veraPDF not installed; PDF/UA-1 not validated")
    result = run(["verapdf", "--flavour", "ua1", "--format", "text", str(pdf)], timeout=600)
    output = (result.stdout + result.stderr).strip()
    # Match the status word at the start of a result line, not inside an echoed file path.
    if result.returncode == 0 and not FAIL_LINE.search(output):
        return Check("PASS", "pdf-ua", "veraPDF PDF/UA-1 profile passed")
    tail = " | ".join(output.splitlines()[-5:])
    return Check("FAIL", "pdf-ua", f"veraPDF reported problems: {tail}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--ua", action="store_true", help="also validate PDF/UA-1 with veraPDF")
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    args = parser.parse_args(argv)

    if not args.pdf.is_file():
        print(f"error: file not found: {args.pdf}", file=sys.stderr)
        return 2
    missing = [tool for tool in POPPLER if not shutil.which(tool)]
    if missing:
        print(f"error: missing {', '.join(missing)}; install poppler-utils", file=sys.stderr)
        return 2

    info_result = run(["pdfinfo", str(args.pdf)])
    if info_result.returncode != 0:
        print(f"error: pdfinfo could not read the file: {info_result.stderr.strip()}", file=sys.stderr)
        return 2
    info = parse_pdfinfo(info_result.stdout)
    fonts_result = run(["pdffonts", str(args.pdf)])
    if fonts_result.returncode != 0:
        print(f"error: pdffonts failed: {fonts_result.stderr.strip()}", file=sys.stderr)
        return 2
    fonts = parse_pdffonts(fonts_result.stdout)
    text_result = run(["pdftotext", "-q", str(args.pdf), "-"])
    if text_result.returncode != 0:
        print(f"error: pdftotext failed: {text_result.stderr.strip()}", file=sys.stderr)
        return 2
    text = text_result.stdout
    checks = evaluate(info, fonts, text, args.pdf.read_bytes())
    if args.ua:
        checks.append(verapdf_check(args.pdf))

    if args.json:
        print(json.dumps([asdict(c) for c in checks], indent=2))
    else:
        for c in checks:
            print(f"{c.level:4} {c.name}: {c.detail}")
        print("Manual checks still needed: alt text states the point, reading order, table headers, numbers agree.")
    return 1 if any(c.level == "FAIL" for c in checks) else 0


if __name__ == "__main__":
    sys.exit(main())

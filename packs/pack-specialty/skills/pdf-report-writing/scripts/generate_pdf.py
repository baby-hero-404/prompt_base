#!/usr/bin/env python3
"""Render a report source (Typst or HTML) to PDF with tagging on.

Standard library only. Engines are external: the `typst` or `weasyprint` command,
or Playwright imported from the project's own environment. Nothing is installed.

Exit codes: 0 rendered, 1 engine reported an error, 2 usage error or engine missing.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ENGINES = ("typst", "weasyprint", "chromium")
INSTALL_HINTS = {
    "typst": "install the Typst binary (release page or system package manager)",
    "weasyprint": "install WeasyPrint in the project's virtual environment",
    "chromium": "install Playwright in the project's environment, then `playwright install chromium`",
}


def pick_engine(source: Path, requested: str) -> str:
    """Return the engine for a source file; `auto` decides by extension."""
    if requested != "auto":
        return requested
    suffix = source.suffix.lower()
    if suffix == ".typ":
        return "typst"
    if suffix in {".html", ".htm"}:
        return "weasyprint" if shutil.which("weasyprint") else "chromium"
    raise ValueError(f"cannot pick an engine for '{source.name}': use .typ or .html, or pass --engine")


def build_command(engine: str, source: Path, output: Path, ua: bool, font_path: Path | None) -> list[str]:
    """Command line for the CLI engines (typst, weasyprint)."""
    if engine == "typst":
        cmd = ["typst", "compile"]
        if ua:
            cmd += ["--pdf-standard", "ua-1"]
        if font_path:
            cmd += ["--font-path", str(font_path)]
        return cmd + [str(source), str(output)]
    if engine == "weasyprint":
        cmd = ["weasyprint"]
        if ua:
            cmd += ["--pdf-variant", "pdf/ua-1"]
        return cmd + [str(source), str(output)]
    raise ValueError(f"no command line for engine '{engine}'")


def render_chromium(source: Path, output: Path) -> int:
    try:
        from playwright.sync_api import sync_playwright  # project dependency, imported lazily
    except ImportError:
        print(f"error: Playwright is not importable; {INSTALL_HINTS['chromium']}", file=sys.stderr)
        return 2
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(source.resolve().as_uri(), wait_until="networkidle")
            page.pdf(path=str(output), tagged=True, outline=True,
                     print_background=True, prefer_css_page_size=True)
        finally:
            browser.close()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path, help="report source (.typ or .html)")
    parser.add_argument("-o", "--output", type=Path, help="PDF path (default: source name with .pdf)")
    parser.add_argument("--engine", choices=("auto", *ENGINES), default="auto")
    parser.add_argument("--ua", action="store_true", help="request PDF/UA-1 (typst, weasyprint)")
    parser.add_argument("--font-path", type=Path, help="extra font folder (typst)")
    args = parser.parse_args(argv)

    if not args.source.is_file():
        print(f"error: source not found: {args.source}", file=sys.stderr)
        return 2
    output = args.output or args.source.with_suffix(".pdf")
    try:
        engine = pick_engine(args.source, args.engine)
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2

    if engine == "chromium":
        if args.ua:
            print("warning: Chromium writes basic tags only; PDF/UA-1 is not available", file=sys.stderr)
        print(f"render: chromium {args.source} -> {output}")
        code = render_chromium(args.source, output)
    else:
        if not shutil.which(engine):
            print(f"error: '{engine}' not found; {INSTALL_HINTS[engine]}", file=sys.stderr)
            return 2
        cmd = build_command(engine, args.source, output, args.ua, args.font_path)
        print("render:", " ".join(cmd))
        result = subprocess.run(cmd, check=False)
        code = 0 if result.returncode == 0 else 1

    if code == 0:
        print(f"ok: {output}  (next: validate_pdf.py, then check_layout.py)")
    return code


if __name__ == "__main__":
    sys.exit(main())

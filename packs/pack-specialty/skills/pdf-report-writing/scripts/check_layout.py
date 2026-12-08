#!/usr/bin/env python3
"""Check a report PDF's pages and write PNG previews for visual review.

Standard library only; uses poppler-utils (pdfinfo, pdftotext, pdftoppm).
Finds mixed page sizes, pages without text and image-only output. Clipped tables,
orphan headings and font fallback boxes need eyes: open every preview it writes.

Exit codes: 0 no FAIL, 1 at least one FAIL, 2 usage error or poppler missing.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

POPPLER = ("pdfinfo", "pdftotext", "pdftoppm")
PAGE_SIZE = re.compile(r"^Page\s+(\d+)\s+size:\s+([\d.]+)\s+x\s+([\d.]+)")


def run(cmd: list[str], timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)


def parse_page_sizes(text: str) -> dict[int, tuple[int, int]]:
    """`pdfinfo -f 1 -l N` prints `Page    3 size: 595.28 x 841.89 pts (A4)` per page."""
    sizes = {}
    for line in text.splitlines():
        m = PAGE_SIZE.match(line)
        if m:
            sizes[int(m.group(1))] = (round(float(m.group(2))), round(float(m.group(3))))
    return sizes


def evaluate(sizes: dict[int, tuple[int, int]], words_per_page: dict[int, int]) -> list[tuple[str, str]]:
    if not words_per_page:
        return [("FAIL", "PDF has 0 readable pages")]
    findings: list[tuple[str, str]] = []
    if len(set(sizes.values())) > 1:
        common = Counter(sizes.values()).most_common(1)[0][0]
        odd = [p for p, s in sorted(sizes.items()) if s != common]
        findings.append(("WARN", f"mixed page sizes; pages differing from {common} pt: {odd}"))
    empty = [p for p, n in sorted(words_per_page.items()) if n == 0]
    if len(empty) == len(words_per_page):
        findings.append(("FAIL", "no page has text: image-only or empty PDF"))
    elif empty:
        findings.append(("WARN", f"pages without text (blank, cover or image-only?): {empty}"))
    if not findings:
        findings.append(("PASS", f"{len(words_per_page)} page(s), consistent size, text on every page"))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--out", type=Path, help="preview folder (default: <pdf name>-preview next to the PDF)")
    parser.add_argument("--dpi", type=int, default=60, help="preview resolution (default 60)")
    parser.add_argument("--no-previews", action="store_true", help="skip PNG rendering")
    args = parser.parse_args(argv)

    if not args.pdf.is_file():
        print(f"error: file not found: {args.pdf}", file=sys.stderr)
        return 2
    missing = [tool for tool in POPPLER if not shutil.which(tool)]
    if missing:
        print(f"error: missing {', '.join(missing)}; install poppler-utils", file=sys.stderr)
        return 2

    info = run(["pdfinfo", str(args.pdf)])
    if info.returncode != 0:
        print(f"error: pdfinfo could not read the file: {info.stderr.strip()}", file=sys.stderr)
        return 2
    m = re.search(r"^Pages:\s+(\d+)", info.stdout, re.MULTILINE)
    pages = int(m.group(1)) if m else 0

    sizes: dict[int, tuple[int, int]] = {}
    words: dict[int, int] = {}
    if pages > 0:
        sizes_result = run(["pdfinfo", "-f", "1", "-l", str(pages), str(args.pdf)])
        sizes = parse_page_sizes(sizes_result.stdout)
        if sizes_result.returncode != 0 or len(sizes) != pages:
            print(f"error: pdfinfo could not report the size of every page: {sizes_result.stderr.strip()}",
                  file=sys.stderr)
            return 2
        words = {}
        for p in range(1, pages + 1):
            page_text = run(["pdftotext", "-q", "-f", str(p), "-l", str(p), str(args.pdf), "-"])
            if page_text.returncode != 0:
                print(f"error: pdftotext failed on page {p}: {page_text.stderr.strip()}", file=sys.stderr)
                return 2
            words[p] = len(page_text.stdout.split())
    findings = evaluate(sizes, words)
    for level, detail in findings:
        print(f"{level:4} layout: {detail}")

    if not args.no_previews and pages:
        out = args.out or args.pdf.with_name(f"{args.pdf.stem}-preview")
        out.mkdir(parents=True, exist_ok=True)
        result = run(["pdftoppm", "-png", "-r", str(args.dpi), str(args.pdf), str(out / "page")], timeout=600)
        if result.returncode != 0:
            print(f"WARN previews: pdftoppm failed: {result.stderr.strip()}")
        else:
            previews = sorted(out.glob("page*.png"))
            print(f"previews: {len(previews)} PNG file(s) in {out}")
            print("Open each one and look for: clipped tables or figures, a heading alone at the "
                  "bottom of a page, blank pages, boxes instead of letters, overlapping text.")

    return 1 if any(level == "FAIL" for level, _ in findings) else 0


if __name__ == "__main__":
    sys.exit(main())

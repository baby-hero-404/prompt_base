# Design: pdf-report-writing scripts

All scripts: Python 3.10+ standard library, one `run(cmd)` helper (`subprocess.run(list, capture_output=True, text=True, timeout=...)`), `argparse`, output lines `PASS|WARN|FAIL <check>: <detail>`, `--json` for machine output.

## generate_pdf.py
| Engine | Command |
|---|---|
| typst | `typst compile SRC OUT [--pdf-standard ua-1] [--font-path DIR]` (Typst 0.14+ tags by default) |
| weasyprint | `weasyprint SRC OUT [--pdf-variant pdf/ua-1]` (UA support is experimental; validate) |
| chromium | Playwright imported lazily from the project's environment: `page.pdf(path=OUT, tagged=True, outline=True, print_background=True, prefer_css_page_size=True)` |

Missing engine -> exit 2 with an install hint; the script never installs anything.

## validate_pdf.py
| Check | Source | Level |
|---|---|---|
| Title present | `pdfinfo` `Title:` | FAIL |
| Tagged | `pdfinfo` `Tagged: yes` | FAIL |
| Fonts embedded | `pdffonts` column `emb` | FAIL |
| Fonts have Unicode map | `pdffonts` column `uni` | WARN |
| Has text | `pdftotext` non-empty | FAIL |
| Language / outline | raw bytes contain `/Lang` / `/Outlines` (may sit in compressed object streams, so only WARN) | WARN |
| PDF/UA-1 | `verapdf --flavour ua1 --format text` when `--ua`; missing veraPDF = WARN | FAIL on non-compliance |

## check_layout.py
`pdfinfo -f 1 -l N` page sizes (WARN if mixed); `pdftotext -f i -l i` per page (WARN empty page, FAIL if all empty); `pdftoppm -png -r DPI` previews into `--out` (default: a `<pdf name>-preview` folder next to the PDF); a PDF with zero readable pages FAILs, list the files for the agent to open.

## Tests
Pure functions (`parse_pdfinfo`, `parse_pdffonts`, `evaluate`, `pick_engine`, `build_command`) tested with captured tool output. One integration test writes a minimal hand-made PDF (Helvetica, not embedded, untagged, no title) and expects validate to FAIL; skipped without poppler.

#!/usr/bin/env python3
"""Generate a small, generic, PII-free PDF fixture for k-pdf tests and demos.

    uv run --with pymupdf python scripts/make_generic_fixture.py

Creates `assets/ex/generic/sample.pdf` (2 pages, selectable text, zero personal
data) so pdfinfo, pdftotext, pdf-fonts.py, pdf-probe.py and pdf-structure.py
can be exercised without shipping real documents.
"""

from __future__ import annotations

import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "ex" / "generic"


def main() -> int:
    import pymupdf

    OUT.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open()
    for page_no in (1, 2):
        page = doc.new_page(width=595.28, height=841.89)  # A4
        page.insert_text(
            (56, 72),
            f"Generic Sample Document - Page {page_no}",
            fontname="hebo",
            fontsize=16,
            color=(0.02, 0.05, 0.07),
        )
        page.draw_rect(
            pymupdf.Rect(56, 84, 539, 88), fill=(0.11, 0.43, 0.59), color=None
        )
        lines = [
            "This synthetic fixture contains no personal or confidential data.",
            "It exists solely to exercise extraction, font audit and probing.",
            "Section A: selectable text in a standard built-in font.",
            "Section B: vector rules and a simple measured text box.",
            "Metric: 100 percent reproducible, 0 external dependencies.",
        ]
        for i, line in enumerate(lines):
            page.insert_text(
                (56, 130 + i * 22),
                line,
                fontname="helv",
                fontsize=10.5,
                color=(0.08, 0.16, 0.23),
            )
        page.draw_rect(
            pymupdf.Rect(56, 260, 260, 296),
            color=(0.11, 0.43, 0.59),
            fill=(0.97, 0.98, 0.99),
            width=1,
        )
        page.insert_text(
            (68, 282),
            "BOX / ANCHOR",
            fontname="cour",
            fontsize=9,
            color=(0.11, 0.43, 0.59),
        )
    pdf = OUT / "sample.pdf"
    doc.set_metadata(
        {
            "title": "Generic Sample Document",
            "author": "k-pdf fixture",
            "subject": "Synthetic PII-free test fixture",
        }
    )
    doc.save(str(pdf), garbage=4, deflate=True)
    doc.close()

    subprocess.run(
        ["pdfinfo", str(pdf)], stdout=(OUT / "pdfinfo.txt").open("w"), check=True
    )
    subprocess.run(["pdftotext", str(pdf), str(OUT / "pdftotext.txt")], check=True)
    subprocess.run(
        [
            "uv",
            "run",
            "--with",
            "pdfminer.six",
            "python",
            str(ROOT / "scripts" / "pdf-fonts.py"),
            str(pdf),
            str(OUT / "fonts.txt"),
        ],
        check=True,
    )
    print(f"[fixture] generic PII-free fixture -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Automated visual-deck PDF audit aligned with k-ui / pi-ui.

    uv run --with pymupdf python scripts/pdf_deck_audit.py build/deck.pdf --slides 5
    uv run --with pymupdf python scripts/pdf_deck_audit.py build/deck.pdf --json audit.json

Checks:
  * pdfinfo: exact 16:9 (960 x 540 pt tolerance) and page count == slide count
  * pdffonts: fails on substituted fonts (Noto Sans / ArialMT / Carlito / ...)
  * pymupdf: U+2014 in text, projected spans < 16 pt (excluding declared
    caption/footer roles), text overflowing the page box, large flat #FFFFFF /
    #000000 rect fills, more than 2 decorative accent colours.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

SUBSTITUTES = {
    "noto sans",
    "arialmt",
    "arial",
    "carlito",
    "liberation sans",
    "dejavu sans",
    "nimbus sans",
    "calibri",
}
# k-ui D1 Obsidienne / L1 Brume ground and neutral colours (not decorative accents).
KUI_NEUTRALS = {
    (4, 4, 5),
    (3, 3, 4),
    (6, 6, 7),
    (10, 10, 12),
    (14, 14, 17),
    (244, 249, 252),
    (226, 239, 247),
    (205, 225, 238),
    (188, 214, 231),
    (215, 231, 242),
    (255, 255, 255),
    (248, 252, 255),
    (5, 12, 18),
    (21, 42, 58),
    (53, 80, 100),
    (15, 38, 56),
    (220, 220, 228),
    (166, 166, 176),
}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def pdfinfo(pdf: pathlib.Path) -> dict[str, str]:
    out = subprocess.run(
        ["pdfinfo", str(pdf)], capture_output=True, text=True, check=True
    ).stdout
    return dict(line.split(":", 1) for line in out.splitlines() if ":" in line)


def pdffonts(pdf: pathlib.Path) -> list[str]:
    out = subprocess.run(
        ["pdffonts", str(pdf)], capture_output=True, text=True, check=True
    ).stdout
    return [line.split()[0] for line in out.splitlines()[2:] if len(line.split()) >= 2]


def audit(
    pdf: pathlib.Path,
    *,
    slides: int | None = None,
    min_font: float = 16.0,
    allow_fonts: set[str] | None = None,
) -> dict:
    import pymupdf

    allow = {norm(x) for x in (allow_fonts or set())}
    issues: list[str] = []
    info = pdfinfo(pdf)
    pages = int(info.get("Pages", "0").strip())
    size = info.get("Page size", "").strip()
    m = re.search(r"([\d.]+)\s*x\s*([\d.]+)", size)
    w, h = (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)
    if slides is not None and pages != slides:
        issues.append(f"page count {pages} != slide count {slides}")
    if abs(w - 960) > 2 or abs(h - 540) > 2:
        issues.append(f"page size {w:.1f} x {h:.1f} pt is not 16:9 (960 x 540 pt)")

    for family in pdffonts(pdf):
        if norm(family) in SUBSTITUTES and norm(family) not in allow:
            issues.append(f"substituted PDF font: {family}")

    accents: set[tuple[int, int, int]] = set()
    doc = pymupdf.open(str(pdf))
    for pno, page in enumerate(doc, 1):
        rect = page.rect
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = span.get("text", "")
                    size_pt = float(span.get("size", 0))
                    bbox = pymupdf.Rect(span["bbox"])
                    if "\u2014" in text:
                        issues.append(f"p{pno}: U+2014 in projected text {text[:40]!r}")
                    if size_pt < min_font and not (
                        "caption" in text.lower() or "source" in text.lower()
                    ):
                        issues.append(
                            f"p{pno}: span {size_pt:.1f}pt < {min_font}pt: {text[:40]!r}"
                        )
                    if not rect.contains(bbox):
                        issues.append(f"p{pno}: text overflows page box: {text[:40]!r}")
        for d in page.get_drawings():
            fill = d.get("fill")
            if fill and all(isinstance(c, (int, float)) for c in fill[:3]):
                rgb = tuple(round(c * 255) for c in fill[:3])
                drect = d.get("rect")
                if (
                    rgb in {(255, 255, 255), (0, 0, 0)}
                    and drect
                    and drect.get_area() > 0.15 * rect.get_area()
                ):
                    issues.append(
                        f"p{pno}: large flat {'#FFFFFF' if rgb[0] else '#000000'} fill"
                    )
                if rgb not in KUI_NEUTRALS:
                    accents.add(rgb)
    doc.close()
    if len(accents) > 2:
        issues.append(f"more than 2 decorative accent colours: {sorted(accents)}")

    return {
        "pdf": str(pdf),
        "pages": pages,
        "page_size_pt": [w, h],
        "fonts": pdffonts(pdf),
        "decorative_accents": [
            f"#{r:02X}{g:02X}{b:02X}" for r, g, b in sorted(accents)
        ],
        "issues": issues,
        "ok": not issues,
    }


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf", type=pathlib.Path)
    ap.add_argument("--slides", type=int, default=None)
    ap.add_argument("--min-font", type=float, default=16.0)
    ap.add_argument("--allow-font", action="append", default=[])
    ap.add_argument("--json", type=pathlib.Path, default=None)
    args = ap.parse_args(argv)
    result = audit(
        args.pdf,
        slides=args.slides,
        min_font=args.min_font,
        allow_fonts=set(args.allow_font),
    )
    if args.json:
        args.json.write_text(
            json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

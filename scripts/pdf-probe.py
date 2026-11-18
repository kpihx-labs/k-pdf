#!/usr/bin/env python3
"""Probe a PDF's vector structure: text spans (with fonts/sizes), drawings, images.

Usage:
    uv run --with pymupdf python pdf-probe.py <input.pdf> [page_number]
"""

import sys

import pymupdf


def probe(path: str, page_no: int | None = None):
    doc = pymupdf.open(path)
    pages = [page_no] if page_no else range(1, doc.page_count + 1)
    for pno in pages:
        page = doc[pno - 1]
        print(f"===== PAGE {pno} / {doc.page_count}  rect={page.rect} =====")

        d = page.get_text("dict")
        print("--- SPANS (text, font, size, bbox, origin) ---")
        for block in d["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    txt = span["text"].strip()
                    if not txt:
                        continue
                    b = [round(v, 1) for v in span["bbox"]]
                    o = [round(v, 1) for v in span["origin"]]
                    print(
                        f"  bbox={b} origin={o} size={span['size']:.1f} "
                        f"font={span['font'][:22]:22} {txt[:60]!r}"
                    )

        print("--- DRAWINGS (rects / lines / curves) ---")
        dr = page.get_drawings()
        print(f"  count={len(dr)}")
        for i, item in enumerate(dr):
            r = item["rect"]
            print(
                f"  [{i}] type={item['type']} rect=({r.x0:.1f},{r.y0:.1f},{r.x1:.1f},{r.y1:.1f}) "
                f"w={r.width:.1f} h={r.height:.1f} fill={item.get('fill')} color={item.get('color')} "
                f"items={len(item['items'])}"
            )
        doc.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    probe(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None)

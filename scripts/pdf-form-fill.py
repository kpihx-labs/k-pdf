#!/usr/bin/env python3
"""Semantic anchor-based filler for flat (non-AcroForm) PDF forms.

Approach A: locate printed labels with page.search_for(), compute the true
typographic baseline from the nearest span, and place values relative to it.
Comb rows (one box per character) get per-cell centered glyphs. Checkboxes get
a centered X inside the detected empty square. Absolute xy is a last resort.

Usage:
    uv run --with pymupdf python pdf-form-fill.py <config.json>

Config format (JSON):
    {
      "source": "/path/to/form.pdf",
      "output": "/path/to/filled.pdf",
      "color": [0.04, 0.18, 0.39],
      "fields": [
        {"kind": "anchor_text", "label": "Nom de naissance", "value": "[REDACTED]",
         "dx": 60, "dy": 0, "size": 9},
        {"kind": "comb", "cells": [[x0,y0,x1,y1], ...], "value": "ABC", "size": 9},
        {"kind": "checkbox", "rect": [x0,y0,x1,y1]},
        {"kind": "checkbox Near", "label": "Monsieur", "occurrence": 0},
        {"kind": "xy_text", "x": 100, "baseline": 286.0, "value": "text", "size": 9}
      ]
    }

Coordinate system: PDF points, top-left origin (SAME as get_text dict bboxes
and page.search_for results). No flipping. insert_text point = baseline start.
"""

import json
import sys

import pymupdf

BLUE = (0.04, 0.18, 0.39)


def find_label(page, label, occurrence=0):
    """Return the rect of the occurrence-th match of label text."""
    hits = page.search_for(label)
    if not hits or occurrence >= len(hits):
        raise ValueError(f"label not found: {label!r} (occurrence {occurrence})")
    return hits[occurrence]


def nearest_span_baseline(page, x, y):
    """Return the baseline (origin y) of the text span nearest to (x, y)."""
    best, best_d = None, 1e9
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                if not span["text"].strip():
                    continue
                ox, oy = span["origin"]
                d = abs(ox - x) + abs(oy - y)
                if d < best_d:
                    best_d, best = d, oy
    return best


def draw_text(page, x, baseline_y, text, size=9, color=BLUE, font="helv"):
    page.insert_text(
        pymupdf.Point(x, baseline_y), text, fontname=font, fontsize=size, color=color
    )


def draw_comb(page, cells, value, size=9, color=BLUE, font="helv"):
    """Place one character centered in each cell (cells = list of [x0,y0,x1,y1])."""
    for i, ch in enumerate(value):
        if i >= len(cells):
            break
        x0, y0, x1, y1 = cells[i]
        if ch == " ":
            continue
        w = pymupdf.get_text_length(ch, fontname=font, fontsize=size)
        cx = (x0 + x1) / 2
        cy = (y0 + y1) / 2
        page.insert_text(
            pymupdf.Point(cx - w / 2, cy + size * 0.35),
            ch,
            fontname=font,
            fontsize=size,
            color=color,
        )


def draw_checkbox(page, rect, size=9, color=BLUE):
    """Draw a centered X inside rect [x0,y0,x1,y1]."""
    x0, y0, x1, y1 = rect
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w = pymupdf.get_text_length("X", fontname="hebo", fontsize=size)
    page.insert_text(
        pymupdf.Point(cx - w / 2, cy + size * 0.35),
        "X",
        fontname="hebo",
        fontsize=size,
        color=color,
    )


def find_box_near_label(page, label, occurrence=0, max_dist=60):
    """Find the small empty square closest to a label's right or left edge."""
    lab = find_label(page, label, occurrence)
    best, best_d = None, 1e9
    for d in page.get_drawings():
        r = d["rect"]
        if 8 < r.width < 14 and 8 < r.height < 14:
            cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            # distance to label bbox
            dx = (
                0 if lab.x0 <= cx <= lab.x1 else min(abs(cx - lab.x0), abs(cx - lab.x1))
            )
            dy = (
                0 if lab.y0 <= cy <= lab.y1 else min(abs(cy - lab.y0), abs(cy - lab.y1))
            )
            dist = (dx * dx + dy * dy) ** 0.5
            if dist < best_d and dist < max_dist:
                best_d, best = dist, (r.x0, r.y0, r.x1, r.y1)
    if best is None:
        raise ValueError(f"no checkbox found near label {label!r}")
    return best


def comb_row_cells(page, y_band, x_min=0, x_max=1e9):
    """Auto-detect a horizontal row of comb cells near y_band. Returns sorted cell rects."""
    cells = []
    for d in page.get_drawings():
        r = d["rect"]
        if 8 < r.width < 14 and 8 < r.height < 18 and abs(r.y0 - y_band) < 6:
            if x_min <= r.x0 <= x_max:
                cells.append((r.x0, r.y0, r.x1, r.y1))
    return sorted(cells)


def apply_field(page, field, color):
    kind = field["kind"]
    size = field.get("size", 9)
    if kind == "anchor_text":
        lab = find_label(page, field["label"], field.get("occurrence", 0))
        base = nearest_span_baseline(page, lab.x1, (lab.y0 + lab.y1) / 2)
        if base is None:
            base = lab.y1 - 2
        draw_text(
            page,
            lab.x1 + field.get("dx", 4),
            base + field.get("dy", 0),
            field["value"],
            size=size,
            color=color,
        )
    elif kind == "xy_text":
        draw_text(
            page, field["x"], field["baseline"], field["value"], size=size, color=color
        )
    elif kind == "comb":
        draw_comb(page, field["cells"], field["value"], size=size, color=color)
    elif kind == "comb_row":
        cells = comb_row_cells(
            page, field["y"], field.get("x_min", 0), field.get("x_max", 1e9)
        )
        draw_comb(page, cells, field["value"], size=size, color=color)
    elif kind == "checkbox":
        draw_checkbox(page, field["rect"], size=field.get("size", 9), color=color)
    elif kind == "checkbox_near":
        rect = find_box_near_label(page, field["label"], field.get("occurrence", 0))
        draw_checkbox(page, rect, size=field.get("size", 9), color=color)
    else:
        raise ValueError(f"unknown field kind: {kind}")


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        cfg = json.load(f)
    color = tuple(cfg.get("color", list(BLUE)))
    doc = pymupdf.open(cfg["source"])
    for page_idx, fields in cfg["pages"].items():
        page = doc[int(page_idx)]
        for field in fields:
            apply_field(page, field, color)
    doc.save(cfg["output"])
    doc.close()
    print(f"OK: filled -> {cfg['output']}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    main()

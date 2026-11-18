# Form Filling, Flat PDF Forms (Approach A: Semantic Anchoring)

Filling a flat PDF (no AcroForm fields) without hand-tuned coordinates.
Validated live on the DGFiP Cerfa 2042 millesime 2026 (19/09/2026).

## The problem

Official forms (Cerfa, tax, admin) are usually flat vector PDFs: an
`/AcroForm` key may exist but `/Fields` is empty. No fillable widgets.
Hand-placing text with ReportLab means fighting two traps:

1. Flipped origin. `pdftotext -bbox` reports top-left origin (y grows
   downward). ReportLab counts from bottom-left. A naive `h - y` flip
   shifts every line by CapHeight plus descender and lands text on rules.
2. Proportional drift. `drawString` with Helvetica accumulates kerning
   error across a comb row (one box per character). Cell 1 is centered,
   cell 15 overlaps the border.

## The solution, semantic anchors (PyMuPDF)

One coordinate system everywhere. PyMuPDF `get_text("dict")` bboxes,
`page.search_for()` hits, and `page.insert_text()` points all share the
same top-left origin. No flip, ever.

| Primitive | How it places text |
|---|---|
| `anchor_text` | `search_for(label)` finds the printed label. Baseline equals nearest span `origin[1]` (the true typographic baseline, ascender aware). Value starts at `label.x1 + dx` on that exact baseline. |
| `comb` | Cell rects come from `page.get_drawings()` (white vector boxes, 8 to 14 pt wide). One glyph per cell, centered: `x = cx - textlen/2`, `y = cy + size*0.35`. |
| `comb_row` | Auto-detects a comb row: drawings grouped by `round(y0)` band, filtered `8 < w < 14`, `8 < h < 18`. Pass `y` band plus optional x range. |
| `checkbox` and `checkbox_near` | Explicit rect, or auto-find: smallest square drawing within 60 pt of the label, then centered `X`. |
| `xy_text` | Last resort. `x` plus `baseline` in PDF points, top-left origin. |

## Measured geometry (Cerfa 2042-2026, 595.276 x 864.567 pt)

| Zone | Geometry |
|---|---|
| Comb cells (N FIP, fiscal, identity) | 11.1 pt wide, 12.5 to 14.7 pt high, step 11.1 |
| Status, Monsieur, C boxes | About 10.6 to 10.9 pt squares |
| Wide write-in strips (address) | 476.9 pt wide, 14.6 pt high, baseline = y1 minus 3.5 at 9 pt |
| INFORMATIONS ruled lines | 5.5 pt spacing: use one line in two at 8 pt, or 6.5 pt max continuous |
| Date demenagement | 8 comb cells, first 4 = JJMM, year pre-printed |

## Usage

```bash
uv run --with pymupdf python scripts/pdf-form-fill.py fill_config.json
```

Config: `source`, `output`, `color`, `pages: {page_idx: [fields]}`.
Script edits the document in place and saves all pages (untouched pages kept).

## Installation

```bash
uv tool install pymupdf
```

This gives the persistent CLI (`pymupdf show`, `clean`, `gettext`, ...).
Scripts consume the library ephemerally (`uv run --with pymupdf`), consistent
with the `pdfminer.six` pattern used by `pdf-fonts.py`. PyMuPDF is AGPLv3,
which is fine for local sovereign use with no distribution.

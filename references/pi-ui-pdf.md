# k-ui / π-ui PDF alignment

`k-pdf` is the PDF verification and export companion of `k-ui` and
`k-presentation`. Single source of truth for all styling:
`k-ui/pi-ui/tokens/tokens.json` and `k-ui/pi-ui/tokens/tokens.css`
(also vendored in `k-presentation/assets/pi-deck/vendor/tokens.css`).

## Locked palettes (D1 Obsidienne / L1 Brume)

| Theme | Ground | Ink | Accent | π rgb |
|---|---|---|---|---|
| `light` (L1 Brume, default for decks, reports, letters) | `#f4f9fc` to `#bcd6e7` mist gradient, **never flat `#ffffff`** | `#050c12` / `#152a3a` | `#1d6f96` | `66, 138, 176` |
| `dark` (D1 Obsidienne, tech / infra) | `#030304` to `#0e0e11`, **ZERO blue** | `#ffffff` / `#dcdce4` | `#d4a15e` | `224, 224, 228` |

Geometry: `4px` / `8px` radii only (never > 8px except circles).
Typography: self-hosted `Inter` + `JetBrains Mono` fallback stack.
Editorial: zero em-dash (U+2014), zero AI-cliche accents
(`indigo`, `violet`, `purple`, `cyan`), litote (1 heading + 1 short line per
card), zero cherry-picking (k-ui Law 5).

## WeasyPrint / PyMuPDF token bridge

Load the canonical JSON directly, never hardcode palette hex:

```python
import json
from pathlib import Path

tokens = json.loads(
    Path.home()
    .joinpath(".agents/skills/k-ui/pi-ui/tokens/tokens.json")
    .read_text(encoding="utf-8")
)
theme = tokens["themes"]["light"]  # or "dark"
css = f"""
@page {{ size: A4; margin: 18mm; }}
body {{
  background: linear-gradient(125deg, {", ".join(theme["bgStops"])});
  color: {theme["textPrimary"]};
  font-family: "Inter", sans-serif;
}}
h1, a {{ color: {theme["accent"]}; }}
.card {{ border-radius: {tokens["geometry"]["radiusMd"]}; }}
"""
# PyMuPDF RGB tuples:
ink_rgb = tuple(int(theme["textPrimary"][i : i + 2], 16) for i in (1, 3, 5))
pi_rgb = tuple(theme["piRgb"])
```

If the canonical `k-ui` tree is unavailable, parse the vendored
`k-presentation/assets/pi-deck/vendor/tokens.css` (same values, deterministic
CSS custom-property reader in `k-presentation/scripts/tokens_pptx.py`).

## Playwright deck PDF export (Engine A)

```bash
uv run --with playwright python scripts/deck_export_pdf.py \
  dist/index.html dist/deck.pdf --theme light --slides 5
```

The exporter sets `emulate_media(media="print", color_scheme=theme)`, waits for
`document.fonts.ready` plus two animation frames (so the π-field settles),
then writes `13.333in x 7.5in` (960 x 540 pt), `print_background=True`,
zero margins, no headers/footers, and verifies `Pages:` == slide count.
OS-first theme resolution remains in the deck runtime; `--theme` forces the
print variant (`dark` = D1 Obsidienne, `light` = L1 Brume).

## Automated visual-deck audit

```bash
uv run --with pymupdf python scripts/pdf_deck_audit.py build/deck.pdf \
  --slides 5 --json build/deck-audit.json
```

Checks `pdfinfo` page count + 16:9 geometry, `pdffonts` substitutions
(`Noto Sans`, `ArialMT`, `Carlito`, `Liberation Sans`, ...), and via PyMuPDF:
U+2014 in projected text, spans below 16 pt outside declared caption roles,
text overflow, large flat `#ffffff` / `#000000` fills, and more than two
decorative accent colours. Returns non-zero on any issue.

For template-bound `.pptx` decks (Engine B), convert first and run the same
audit:

```bash
libreoffice --headless --convert-to pdf --outdir build build/deck.pptx
uv run --with pymupdf python scripts/pdf_deck_audit.py build/deck.pdf --slides 5
```

This catches the Maven Pro -> Noto Sans / ArialMT / Carlito drift before
delivery. Fix by running
`python k-presentation/scripts/check_fonts.py --from-theme theme.py --install-bundled`
before rebuilding.

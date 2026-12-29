---
name: k-pdf
description: >
  KπX PDF toolkit — classic tools (pdftotext, pdftoppm, pdfinfo, pdffonts),
  Docling (JSON/MD/images), font audit, and structural analysis scripts.
  Load when touching any PDF: understand, extract, audit, compare, fill.
  Flat forms (Cerfa, no AcroForm fields): semantic anchor filling via PyMuPDF.
metadata:
  author: KpihX
  scope: operations
---

# KπX — PDF Toolkit

> **Reflex:** When an agent touches a PDF, load k-pdf FIRST. Choose the right tool for the job.

## Signature assets

Signature PNGs live in `assets/signatures/`:
- `[REDACTED_SIGNATURE].png` is the primary digital signature (transparent background RGBA). It is injected by `taxes_declaration_filler_fr.py`.
- `[REDACTED_SIGNATURE].png` is a thinner variant, kept in `assets/signatures/` for when a finer stroke is needed. No script references it unless explicitly chosen.

The blank form template lives at `assets/taxes_declaration_form_fr_2025.pdf`: it is the
`TEMPLATE_PATH` constant of `scripts/taxes_declaration_filler_fr.py` (the script takes
a single output parameter, never an input one). Fill a copy, never the asset in place.

## Pandoc: md → PDF

Cover letters and other short controlled PDFs: see **`references/pandoc-md-to-pdf.md`** (engines, geometry, `implicit_figures` trap, empty-alt signature, LM recipe). One-liner without `Figure N`:

```bash
pandoc -f markdown-implicit_figures letter.md -o letter.pdf \
  --pdf-engine=pdflatex -V papersize=a4 -V geometry:margin=0.55in -V fontsize=10pt
```

Md signature line: `![](sig.png){width=150px}` (empty alt), never `![Signature](…)`.

## Decision Tree

```
Working with a PDF?
├── Find a PDF/book and verify identity            → references/document-discovery.md (browser: k-browser)
├── Build PDF from markdown (pandoc)               → references/pandoc-md-to-pdf.md
├── Raw content (text, metadata)                   → Classic tools (pdftotext, pdfinfo)
├── Structure (pages, layout, bbox)                → Docling JSON
├── Extracted images/figures                       → Docling --image-export-mode referenced
├── Visual rendering                               → pdftoppm → PNG pages
├── Font audit                                     → pdf-fonts.py (scripts/)
├── Structural analysis                            → pdf-structure.py (scripts/)
├── OCR (scanned PDF)                              → tesseract on rendered PNG
└── Fill a flat form (no AcroForm fields)           → pdf-form-fill.py (scripts/)
```

## Decision Table

| Situation | Tool | Why |
|-----------|------|-----|
| "Find a PDF or book" | `references/document-discovery.md`; `k-browser` for site interaction | source catalogue, existing-download check, format and identity verification |
| "Build PDF from markdown / cover letter" | pandoc (see `references/pandoc-md-to-pdf.md`) | controlled A4 letter; signature without `Figure N` |
| "What text is in this PDF?" | `pdftotext` | 0.1s, 100% native text |
| "How many pages? Format?" | `pdfinfo` | 0.01s, full metadata |
| "What fonts and sizes?" | `pdf-fonts.py` | complete font/size/occurrence audit |
| "Page-by-page structure?" | `pdf-structure.py` | JSON→page tree with labels, bbox |
| "Extracted images" | `docling --image-export-mode referenced` | separate PNGs + bounding boxes |
| "Markdown tables" | `docling --to md` | structured pipe tables |
| "Everything: structure+images+text" | `docling --to json --to md --image-export-mode referenced` | all 3 in 1 run |
| "Scanned PDF" | `pdftoppm` → `tesseract` | render PNG then OCR |
| "Visual page view" | `pdftoppm -png -r 150` | 1 PNG per page |
| "Fill a flat form" | `pdf-form-fill.py` + JSON config | anchor/comb/checkbox, PyMuPDF |

---

## Classic Tools (poppler-utils + tesseract)

System tools, zero install, zero GPU.

| Command | Output | Usage |
|---------|--------|-------|
| `pdftotext input.pdf output.txt` | Raw text | Full extraction, 0.1s |
| `pdfinfo input.pdf` | Metadata | Pages, size, author |
| `pdftoppm -png -r 150 input.pdf page` | PNG per page | Visual render |
| `pdffonts input.pdf` | Font list | Names only (no sizes) |
| `pdfunite a.pdf b.pdf out.pdf` | Merged PDF | Concatenate PDFs |

### tesseract (OCR)

```bash
pdftoppm -png -r 300 input.pdf page
tesseract page-1.png output -l fra+eng
```

⚠️ **USELESS on native text PDFs.** Scans only.

---

## Docling — Structured Parser (IBM, MIT)

Best tool for deep PDF understanding. 3 formats in 1 run.

```bash
docling --from pdf --to md --to json --image-export-mode referenced \
  --output /var/tmp/kpihx-agents-scratch/pdf/output/ input.pdf
```

Full reference: the 3 key options, the mandatory output-subfolder layout, the
JSON per-block schema (`page_no`/`label`/`bbox`/`text`) with the label dictionary,
the MD vs JSON trade-offs, known errors, and the tool comparison table
(pdftotext / tesseract / Docling MD / Docling JSON / Marker) →
**`references/docling.md`**.

---

## Scripts k-pdf

### pdf-structure.py — Full Structural Tree

```bash
uv run python scripts/pdf-structure.py <docling_output_dir> <output_file>
```

Produces tree: `PAGE N (title)` → blocks `key/idx label "text"` → meta (schema, version, counts).

See `assets/ex/docling/structure.txt`.

### pdf-fonts.py — Font/Size Audit

```bash
uv run --with pdfminer.six python scripts/pdf-fonts.py <input.pdf> <output_file>
```

Produces table: `Font | Size | Occurrences | Usage`.

See `assets/ex/classic/fonts.txt`.

### pdf-form-fill.py : Semantic Anchor Filling for Flat Forms

```bash
uv run --with pymupdf python scripts/pdf-form-fill.py fill_config.json
```

Fills flat PDFs (Cerfa, no AcroForm fields) without hand-tuned coordinates.
Primitives: `anchor_text` (label search plus true baseline), `comb` and
`comb_row` (one glyph per detected cell, centered), `checkbox` and
`checkbox_near` (centered X), `xy_text` (last resort). Top-left origin
everywhere, no flip. Full architecture: `references/form-filling.md`.

### pdf-probe.py : Vector Structure Probe

```bash
uv run --with pymupdf python scripts/pdf-probe.py <doc.pdf> [page]
```

Dumps text spans (bbox, origin, font, size) plus vector drawings (rects,
lines) to map write-in boxes before building a fill config.

⚠️ Requires `pymupdf` via `uv run --with pymupdf` (as in the command above).

---

## Pixel-Level Vision (when parsers fall short)

For visual content (filled forms, signatures, handwritten annotations):

1. `pdftoppm -png -r 300 input.pdf page`
2. Send PNG to a **VLM** (GPT-4o, Qwen2.5-VL, Gemini)
3. VLM sees the page like a human

Only method for capturing **visual position** of checkboxes, signatures, or handwritten notes.

---

## Examples

### assets/ex/docling/ — LaTeX Internship Report (20 pages)

| File | Content |
|------|---------|
| `main.pdf` | Source PDF |
| `main.md` | Docling MD (73 KB) |
| `main.json` | Docling JSON (519 KB) |
| `main_artifacts/` | 20 page PNGs + 8 figure PNGs |
| `structure.txt` | Tree from `pdf-structure.py` |

### assets/ex/classic/ — Native tools on same rapport (20 pages)

| File | Content |
|------|---------|
| `page-*.png` | 20 PNG renders at 150 DPI |
| `pdfinfo.txt` | PDF metadata |
| `pdftotext.txt` | Raw text extraction |
| `tesseract.txt` | OCR output |
| `fonts.txt` | Font audit (18 combos) |

---

## Pipelines

### Minimal (raw content)
```bash
pdftotext input.pdf /var/tmp/kpihx-agents-scratch/pdf/text.txt && pdfinfo input.pdf
```

### Structured (understand the document)
```bash
docling --from pdf --to json --to md --image-export-mode referenced \
  --output /var/tmp/kpihx-agents-scratch/pdf/docling/ input.pdf
uv run python scripts/pdf-structure.py /var/tmp/kpihx-agents-scratch/pdf/docling/ /var/tmp/kpihx-agents-scratch/pdf/structure.txt
uv run --with pdfminer.six python scripts/pdf-fonts.py input.pdf /var/tmp/kpihx-agents-scratch/pdf/fonts.txt
```

### Full Audit (form + content)
```bash
pdftotext input.pdf /var/tmp/kpihx-agents-scratch/pdf/text.txt
docling --from pdf --to json --output /var/tmp/kpihx-agents-scratch/pdf/docling/ input.pdf
docling --from pdf --image-export-mode referenced --output /var/tmp/kpihx-agents-scratch/pdf/images/ input.pdf
uv run --with pdfminer.six python scripts/pdf-fonts.py input.pdf /var/tmp/kpihx-agents-scratch/pdf/fonts.txt
pdftoppm -png -r 300 input.pdf /var/tmp/kpihx-agents-scratch/pdf/pages/page
```

### Compliance Check (report vs directives)
```bash
pdftotext rapport.pdf /var/tmp/kpihx-agents-scratch/pdf/rapport.txt
docling --from pdf --to json --output /var/tmp/kpihx-agents-scratch/pdf/docling/ rapport.pdf
uv run --with pdfminer.six python scripts/pdf-fonts.py rapport.pdf /var/tmp/kpihx-agents-scratch/pdf/fonts.txt
pdfinfo rapport.pdf | grep Pages
```

### Final authored-report humanization gate

Only for authored documents to submit or present to others in an academic or
professional setting, run this closure pass after the visual/page-count audit:

```bash
pdftotext final.pdf /var/tmp/kpihx-agents-scratch/pdf/final-detector.txt
uncanny scan /var/tmp/kpihx-agents-scratch/pdf/final-detector.txt --format json
lynote-ai scan /var/tmp/kpihx-agents-scratch/pdf/final-detector.txt --json
houtini-ai scan --file /var/tmp/kpihx-agents-scratch/pdf/final-detector.txt --json
```

Record each verdict and wall-clock time. Inspect prose flagged by the tools,
then improve authentic specificity, evidence, sentence rhythm and KpihX voice
when generic agent-like prose is revealed. Rebuild and rerun after substantive
rewrites. Do not treat scores as authorship proof and do not use obfuscation to
evade them. For LaTeX/PDF extraction, exclude TOC, equations, captions,
bibliography, forms and page debris when a prose-only source is available.
Authoritative policy: `rules/document-humanize.md` → Detector-Assisted
Humanization Gate. Do not run detectors for internal skills/references, personal Drive archives, project documentation or read/classify tasks unless explicitly requested; ordinary accuracy/rendering checks still apply. Audience and purpose decide, not PDF format or storage location.

---

## Installed Instruments

| Tool | Source | Usage |
|------|--------|-------|
| `pdftotext` | poppler-utils | Raw text |
| `pdfinfo` | poppler-utils | Metadata |
| `pdftoppm` | poppler-utils | PNG per page |
| `pdffonts` | poppler-utils | Font names (no sizes) |
| `pdfunite` | poppler-utils | PDF merge |
| `tesseract` | system (eng+fra) | OCR scans |
| `docling` | `uv tool install docling` | Structured parser |
| `pdfminer.six` | `uv run --with` | Fonts + sizes |
| `pymupdf` | `uv tool install pymupdf` (CLI) plus `uv run --with` (scripts) | Text spans, drawings, anchor fill |
| `taxes_declaration_filler_fr.py` | `k-pdf/scripts/` | Fill French 2042 tax declaration, inject `[REDACTED_SIGNATURE].png`, single output parameter |

> **Marker**: installed but not recommended — needs llama.cpp, slow on CPU, broken tables. Use Docling instead.

---

## Insights

- Docling 700× slower than pdftotext but 100× more structured info
- JSON costs ~7× more tokens than MD — MD for reading, JSON for analysis
- `pdffonts` gives font NAMES without sizes — `pdf-fonts.py` (pdfminer) for sizes
- `L '` spurious spaces = LaTeX ligature artifacts, not UTF-8 bug
- Native text PDF: `pdftotext` is the most faithful source
- Scanned PDF: `pdftoppm` + tesseract is the way
- PyMuPDF shares the top-left origin with `pdftotext -bbox`: use span origin directly, never flip
- Comb rows: one glyph per cell centered beats proportional strings (kerning drift kills alignment)
- INFORMATIONS ruled lines at 5.5 pt spacing take one line in two at 8 pt

---



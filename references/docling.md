# Docling  -  Structured Parser (IBM, MIT)

Moved out of `SKILL.md` on 2026-10-03 (335 lines, over the 300-line cap). The
routing decision stays in `SKILL.md` → `## Decision Tree` / `## Decision Table`:
Docling is the tool when the question is structure, not raw text. This file holds
the full command reference, the per-block JSON schema, and the tool comparison.

## Command

```bash
docling --from pdf --to md --to json --image-export-mode referenced \
  --output /tmp/output/ input.pdf
```

## The 3 Key Options

| Option | Output | When to use |
|--------|--------|-------------|
| `--to md` | Markdown with tables | Human reading, structured text extraction |
| `--to json` | JSON DoclingDocument (~15K lines) | Programmatic analysis, bbox, labels, pages |
| `--image-export-mode referenced` | Separate PNGs in `*_artifacts/` | Extract figures, logos, diagrams |

## Always redirect to an output subfolder

```
output/
├── document.md              ← Readable Markdown
├── document.json            ← Structured JSON (15K+ lines)
└── document_artifacts/
    ├── page_000001.png      ← Per-page render
    └── image_000001.png     ← Extracted figures
```

## JSON Docling  -  per-block data

- `page_no` → page number
- `label` → block type
- `bbox` → `(left, top, right, bottom)` in PDF points
- `text` → text content

| Label | Meaning |
|-------|---------|
| `section_header` | Section/subsection title |
| `text` | Body paragraph |
| `table` | Structured table |
| `picture` | Figure, logo, diagram |
| `footnote` | Footnote |
| `page_footer` | Page number |
| `page_header` | Section number (top) |
| `caption` | Figure/table caption |
| `document_index` | Table of contents |
| `list_item` | Bullet point |

## MD vs JSON

| Criterion | MD | JSON |
|-----------|:---:|:---:|
| Human-readable | ✅ | ❌ |
| Pagination | ❌ | ✅ |
| Bounding boxes | ❌ | ✅ |
| Semantic labels | ❌ | ✅ |
| Token cost | ~18K | ~130K |
| Page boundaries | ❌ | ✅ |

## Known Errors

| Error | Impact | Fix |
|-------|--------|-----|
| `L'` → `L '` (spurious space) | ~20/doc | `sed "s/L '/L'/g"` post-processing |
| `R&amp;D` → `R&D` (HTML entity) | non-bug | ignore in Markdown viewer |
| TOC corrupted | words scattered in cells | use pdftotext for TOC |
| Figures = raw text in MD | diagram labels unreadable | use JSON for bbox |

## Quick Comparison

| Criterion | pdftotext | tesseract | Docling MD | Docling JSON | Marker |
|-----------|:---------:|:---------:|:----------:|:------------:|:------:|
| Speed | ⚡ 0.1s | 🐌 2s | 🐌 15s/p | 🐌 15s/p | 🐌 4s/p |
| Tables | ❌ | ❌ | ✅ | ✅ | ⚠️ broken |
| Images | ❌ | ❌ | base64 | base64 | JPEG |
| Pagination | ❌ | ❌ | ❌ | ✅ | ✅ |
| Bbox | ❌ | ❌ | ❌ | ✅ | ✅ |
| GPU | No | No | No | No | Recommended |
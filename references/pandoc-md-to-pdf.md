# Pandoc: Markdown to PDF

General recipe for turning `.md` into PDF via pandoc + a TeX engine. The cover-letter (LM) case is a thin specialization at the end.

## When to use

| Goal | Prefer |
|------|--------|
| Controlled 1-page letter / short note from markdown | **pandoc → PDF** (this page) |
| Read / audit an existing PDF | classic tools + Docling (`SKILL.md`) |
| Word-origin letter already finalized | leave as `.docx` / export from Word; do not re-pandoc unless asked |

## Minimal command

```bash
pandoc input.md -o output.pdf --pdf-engine=pdflatex \
  -V papersize=a4 \
  -V geometry:margin=2cm \
  -V fontsize=11pt
```

| Flag / variable | Role |
|-----------------|------|
| `--pdf-engine=pdflatex` | Default TeX path. Use `xelatex` when you need system fonts / unicode-heavy headers (fancyhdr + DejaVu). |
| `-V papersize=a4` | Force A4 (otherwise Letter on some hosts). |
| `-V geometry:margin=…` | Page margins. Tight letters often use `0.55in`; freer prose ~`2cm`. |
| `-V fontsize=…` | Body size (`10pt` / `10.5pt` / `11pt`). |

Always verify after build:

```bash
pdfinfo output.pdf          # Pages, Page size (must be A4)
pdftotext -layout output.pdf - | head
```

Target for a cover letter: **1 page**, **A4**.

## Images and the `implicit_figures` trap

Pandoc markdown extension `implicit_figures` (ON by default):

- An image **alone in its paragraph** with a **non-empty alt text** becomes a LaTeX `figure` float.
- The alt text becomes the caption → PDF shows `Figure 1: …`.
- Floats are typically **centered**, not left-aligned.

| Markdown | Default pandoc | Result |
|----------|----------------|--------|
| `![Signature](sig.png){width=150px}` | figure + caption | centered + `Figure 1: Signature` |
| `![](sig.png){width=150px}` | paragraph image | left, no caption |
| any image + `-f markdown-implicit_figures` | paragraph image | left, no caption from alt |

**Belt and suspenders for signature / logo blocks:**

1. Empty alt in the md: `![](path){width=150px}`
2. Reader flag: `-f markdown-implicit_figures`

```bash
pandoc -f markdown-implicit_figures input.md -o output.pdf \
  --pdf-engine=pdflatex \
  -V papersize=a4 \
  -V geometry:margin=0.55in \
  -V fontsize=10pt
```

Do **not** use `![Signature](…)` as alt if you want a letter-style signature. Alt text is not a harmless label under `implicit_figures`; it is the caption.

Raw TeX `\includegraphics` also works, but needs a correct graphicx context; prefer empty-alt + `-implicit_figures` for markdown-first workflows.

## Other useful switches

| Need | Approach |
|------|----------|
| Math-heavy course notes (`\[...\]`, `\(...\)`) | `-f markdown+tex_math_single_backslash` (prevents `\mathbf` outside math mode errors) |
| Standard course notes margin (`2.5cm` / `70.9pt`) | `-V geometry:margin=2.5cm` (avoids article class default ~4.7cm over-compression) |
| System fonts / fancy header | `--pdf-engine=xelatex` + header includes |
| No page number | `-V pagestyle=empty` or a small header-includes file |
| Unicode dashes elsewhere in the stack | keep md keyboard-native (`document-humanize`); do not invent en/em dashes in the letter body |

## Math-heavy Course Notes & Syntheses (KπX Academic)

For academic course syntheses and revisions containing explicit LaTeX display/inline math blocks (`\[ ... \]`, `\( ... \)`) combined with commands like `\mathbf{\boxed{...}}` (e.g. `Collaborative_Learning-APM_51178/`):

```bash
pandoc -f markdown+tex_math_single_backslash input.md -o output.pdf \
  --pdf-engine=pdflatex \
  -V geometry:margin=2.5cm
```

- **Why `+tex_math_single_backslash` :** Default Pandoc reader escapes `\[` as literal text. This leaves `\mathbf` or `\boxed` outside math mode, triggering fatal LaTeX compilation errors.
- **Why `-V geometry:margin=2.5cm` :** Preserves the exact 2.50 cm (70.9 pt) left/top margin and 470 pt text width uniform across the entire course series (A1, A2, A3), avoiding the default LaTeX `article` 4.7 cm margins.
- **Verification via PyMuPDF :**
  ```bash
  uv run --with pymupdf python3 -c "import fitz; doc=fitz.open('output.pdf'); print('Margin left:', round(doc[0].get_text('blocks')[0][0], 1))"
  # Target: 70.9 pt
  ```

## Cover letter (LM) specialization (KπX)

Synthetic pattern used for 3A internship LMs under `Gdrive_X/Docs/Pro/*/Admission/`:

1. **Source** = `LM_<Company>_<Role>.md` next to the PDF.
2. **Body style** = short paragraphs + optional bullet block for differentiators (keep bullets if that is the agreed series style).
3. **Closing**:
   ```markdown
   Yours faithfully,

   ![]($HOME/assets/signatures/sig.png){width=150px}

   [REDACTED] [REDACTED] [REDACTED]
   ```
   (path may be absolute on the workstation; prefer `$HOME` in new docs.)
4. **Build** (signature left, no `Figure N`):
   ```bash
   pandoc -f markdown-implicit_figures LM_….md -o LM_….pdf \
     --pdf-engine=pdflatex \
     -V papersize=a4 \
     -V geometry:margin=0.55in \
     -V fontsize=10pt
   ```
5. **Gate**: `pdfinfo` → 1 page A4; `pdftotext` → no `Figure`; optional pymupdf bbox `sig_x0 < 80` (left margin).

Alten-style letters without an embedded PNG skip the image line entirely and need no `-implicit_figures` special case.

## Anti-patterns

- Rebuilding an already-sent PDF “for style” without an explicit request.
- Taking the last agent-built LM as the universal standard without checking an older human exemplar.
- Using nonempty alt on a lone signature image under default pandoc.
- Shell-redirection edits of the md; patch with Edit/Write (on FUSE mounts: write under `/tmp`, then `cp`).

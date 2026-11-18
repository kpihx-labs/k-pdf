# Document discovery and format verification

## Sources observed on 2026-10-26

| Site | Role and limitation |
|---|---|
| Z-Library: `https://fr.1lib.sk/`, `https://hy.1lib.sk/` | Observed language subdomains; EPUB catalogue records were visible. Domain identity, availability and rights are not guaranteed. A catalogue entry is not proof of an authorized or complete download. |
| `https://www.pdfdrive.com/` | PDF-oriented search site; failed/empty responses in this session do not prove a title is absent. |
| `https://libgen.im/` | Library Genesis catalogue endpoint tried; do not infer absent books from an invented search URL or one failed fetch. |
| `https://fr.scribd.com/` | Document platform; recommendations and title mentions are not the requested full document. Access/download conditions vary. |
| Google Scholar, DOAJ, institutional repositories, publisher/author sites | Prefer authorized/open-access editions, excerpts, papers and library access. |

The two 1lib hosts were observed, not certified as permanent official mirrors.
Use HTTPS, do not expose session cookies, install extensions, execute downloaded
helpers or bypass access controls. Check applicable rights before downloading.
EPUB and PDF are different formats: a renamed HTML error page is neither.

## Workflow

1. Check `$HOME/Downloads` and the requested destination BEFORE another download;
   compare hashes if copies exist. Preserve originals and never delete duplicates
   without authorization.
2. Compare quoted-title searches with `pdf` and `filetype:pdf`; the latter is a
   search-engine hint, not a completeness or MIME guarantee. Search author/ISBN too.
3. Follow actual site links or use its visible search form. A failed guessed URL
   is not a negative search result. Browser-specific interactions belong to
   `k-browser/references/sites/document-search.md`.
4. Verify response status, MIME, file signature, title/author and document extent.
   Reviews, extracts and bibliographies must not be reported as full books.
5. Use `pdfinfo`/`pdftotext` for native PDF text; OCR only when needed. `web doc`
   helps inspect extracted text but never establishes copyright permissions.
6. For an authorized local EPUB conversion, preserve the EPUB and write a separate
   PDF; check fonts, missing glyphs, pages and embedded metadata. Do not change
   source publication dates by guessing.

## Changelog

- 2026-10-26 [LIVE]: Recorded observed discovery sites, mirror uncertainty,
  existing-download checks and document-identity verification.

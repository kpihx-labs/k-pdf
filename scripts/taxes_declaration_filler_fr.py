#!/usr/bin/env python3
"""
taxes_declaration_filler_fr.py — Fill a French 2042 tax declaration PDF.

Philosophy: Approach A from k-pdf (references/form-filling.md).
Placement reuses pdf-form-fill.py primitives (comb_row auto-detected cells,
centered checkboxes, xy_text on measured baselines, top-left origin, no flip).
Field geometry below is the validated 2026-09-19 run
(opencode session "Fisc & Impots", config /tmp/tax2042/fill_2042_config.json),
minus the INFORMATIONS note lines, plus direct signature injection.

Usage:
    python taxes_declaration_filler_fr.py <output.pdf>

Single parameter: output path. Everything else is a constant below.
For next year: copy the new blank template to
../assets/taxes_declaration_form_fr_<year>.pdf, point TEMPLATE_PATH at it,
then update the VALUE constants (address, signature date).
The script does NOT inject any INFORMATIONS note.
"""

import sys
from pathlib import Path

# =============================================================================
# CONFIGURATION — Everything lives here. The only CLI parameter is the
# output path. Edit these constants for each new declaration.
# =============================================================================

# Blank template (default). For next year, drop the new blank form next to it
# as taxes_declaration_form_fr_<year>.pdf and update this path.
TEMPLATE_PATH = (
    Path(__file__).resolve().parent.parent
    / "assets"
    / "taxes_declaration_form_fr_2025.pdf"
)

# Signature image (RGBA PNG, transparent background). Primary.
SIGNATURE_PATH = (
    Path(__file__).resolve().parent.parent
    / "assets"
    / "signatures"
    / "[REDACTED_SIGNATURE].png"
)

# Signature box on page 0 (PDF points, top-left origin). Verified visually.
SIG_RECT = (190, 775, 290, 812)

# Ink color (DGFiP blue). Same as the validated run.
COLOR = (0.04, 0.18, 0.39)

# --- Field values (revenus 2025, millesime 2026) ---
VAL_FIP = "910638882300597893 A"
VAL_FISCAL = "3072492439184 C"
VAL_NOM_NAISSANCE = "[REDACTED] [REDACTED]"
VAL_PRENOMS = "[REDACTED] HAROLD"
VAL_NAISSANCE = "18102003"
VAL_LIEU_DEPT = "99"
VAL_LIEU_COMMUNE = "CAMEROUN (BAHAM)"
VAL_NOM_USAGE = "[REDACTED] [REDACTED]"
VAL_TEL = "0605957785"
VAL_MEL = "user@example.com"
VAL_ADRESSE_RUE = "9 BOULEVARD DES MARECHAUX"
VAL_ADRESSE_CP_COMMUNE = "91120 PALAISEAU"
VAL_APPARTEMENT = "09.30.22 BATIMENT MAUNOURY"
VAL_DEMENAGEMENT_JJMM = "0404"
VAL_ANCIENNE_RUE = "53 AVENUE MASSENAT DEROCHE"
VAL_ANCIENNE_CP_COMMUNE = "91460 MARCOUSSIS"
VAL_SIGNATURE_LIEU = "Palaiseau"
VAL_SIGNATURE_DATE = "20/09/2026"


# =============================================================================
# FIELDS — Validated geometry of the 2026-09-19 run. Values reference the
# VAL_* constants above; geometry (comb bands, checkbox rects, baselines)
# is unchanged. Page 1 carries the celibataire checkbox only: no note lines.
# =============================================================================


def build_fields():
    """Assemble the per-page field list from the VAL_* constants."""
    return {
        0: [
            {
                "kind": "comb_row",
                "y": 175,
                "x_min": 330,
                "x_max": 560,
                "value": VAL_FIP,
                "size": 9,
            },
            {
                "kind": "comb_row",
                "y": 191,
                "x_min": 330,
                "x_max": 560,
                "value": VAL_FISCAL,
                "size": 9,
            },
            {"kind": "checkbox", "rect": [173.9, 256.5, 184.5, 266.8]},
            {
                "kind": "comb_row",
                "y": 271,
                "x_min": 80,
                "x_max": 320,
                "value": VAL_NOM_NAISSANCE,
                "size": 9,
            },
            {
                "kind": "comb_row",
                "y": 288,
                "x_min": 80,
                "x_max": 320,
                "value": VAL_PRENOMS,
                "size": 9,
            },
            {
                "kind": "comb_row",
                "y": 304,
                "x_min": 80,
                "x_max": 200,
                "value": VAL_NAISSANCE,
                "size": 9,
            },
            {
                "kind": "comb_row",
                "y": 321,
                "x_min": 85,
                "x_max": 125,
                "value": VAL_LIEU_DEPT,
                "size": 9,
            },
            {
                "kind": "comb_row",
                "y": 321,
                "x_min": 130,
                "x_max": 320,
                "value": VAL_LIEU_COMMUNE,
                "size": 9,
            },
            {
                "kind": "comb_row",
                "y": 365,
                "x_min": 80,
                "x_max": 320,
                "value": VAL_NOM_USAGE,
                "size": 9,
            },
            {
                "kind": "comb_row",
                "y": 381,
                "x_min": 80,
                "x_max": 320,
                "value": VAL_TEL,
                "size": 9,
            },
            {"kind": "xy_text", "x": 88, "baseline": 410, "value": VAL_MEL, "size": 8},
            {
                "kind": "xy_text",
                "x": 90,
                "baseline": 459.5,
                "value": VAL_ADRESSE_RUE,
                "size": 9,
            },
            {
                "kind": "xy_text",
                "x": 90,
                "baseline": 476,
                "value": VAL_ADRESSE_CP_COMMUNE,
                "size": 9,
            },
            {
                "kind": "xy_text",
                "x": 90,
                "baseline": 492.5,
                "value": VAL_APPARTEMENT,
                "size": 9,
            },
            {"kind": "checkbox", "rect": [130.1, 500.4, 141.0, 511.4]},
            {
                "kind": "comb_row",
                "y": 552,
                "x_min": 270,
                "x_max": 312,
                "value": VAL_DEMENAGEMENT_JJMM,
                "size": 9,
            },
            {
                "kind": "xy_text",
                "x": 90,
                "baseline": 580.5,
                "value": VAL_ANCIENNE_RUE,
                "size": 9,
            },
            {
                "kind": "xy_text",
                "x": 90,
                "baseline": 597,
                "value": VAL_ANCIENNE_CP_COMMUNE,
                "size": 9,
            },
            {
                "kind": "xy_text",
                "x": 45,
                "baseline": 775.5,
                "value": VAL_SIGNATURE_LIEU,
                "size": 10,
            },
            {
                "kind": "xy_text",
                "x": 152,
                "baseline": 775.5,
                "value": VAL_SIGNATURE_DATE,
                "size": 10,
            },
        ],
        1: [
            {"kind": "checkbox", "rect": [280.3, 44.6, 290.9, 54.9]},
        ],
    }


# =============================================================================
# FILLING LOGIC — Reuses the pdf-form-fill.py engine (same directory).
# =============================================================================


def _load_engine():
    """Import apply_field from pdf-form-fill.py living next to this script."""
    import importlib.util

    engine_path = Path(__file__).resolve().parent / "pdf-form-fill.py"
    spec = importlib.util.spec_from_file_location(
        "pdf_form_fill_engine", str(engine_path)
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fill_declaration(output_path: Path) -> Path:
    """Fill the template, inject the signature, save a single signed PDF."""
    import pymupdf

    if not TEMPLATE_PATH.exists():
        raise FileNotFoundError(f"Template not found: {TEMPLATE_PATH}")
    engine = _load_engine()
    doc = pymupdf.open(str(TEMPLATE_PATH))
    fields = build_fields()
    total = 0
    for page_idx, page_fields in fields.items():
        page = doc[int(page_idx)]
        for field in page_fields:
            engine.apply_field(page, field, COLOR)
            total += 1
    if SIGNATURE_PATH and Path(SIGNATURE_PATH).exists():
        page0 = doc[0]
        page0.insert_image(
            pymupdf.Rect(*SIG_RECT),
            filename=str(SIGNATURE_PATH),
            overlay=True,
            keep_proportion=True,
        )
    else:
        print("No signature image found, skipping signature injection.")
    doc.save(str(output_path), garbage=4, deflate=True)
    doc.close()
    print(f"Declaration generated: {output_path} ({total} fields)")
    return output_path


# =============================================================================
# CLI — Single parameter: output path. Everything else is a constant above.
# =============================================================================


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        print("Usage: python taxes_declaration_filler_fr.py <output.pdf>")
        sys.exit(2)
    output_path = Path(sys.argv[1])
    fill_declaration(output_path)


if __name__ == "__main__":
    main()

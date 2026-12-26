# Retired sheets

Sheets that have been taken off Open Learning but kept on file. Nothing in this folder is listed on the site or included in its search, and `_build/check_catalog.py` skips it. The files are still part of the published repository, so a direct link to one still opens it.

| Sheet | Retired | Replaced by |
|---|---|---|
| `SAT-Desmos-Strategies.html` (SAT Math: Desmos Strategies) | 2026-11-12 | The SAT Desmos series in `test-prep/sat/`: `SAT-Desmos-1-Core-Moves.html`, `SAT-Desmos-2-Next-Steps.html`, `SAT-Desmos-3-Mixed-Practice.html` |
| `IVT_EVT_MVT_Extrema_Sheet.html` (IVT, EVT, MVT & Extrema: Existence Theorems) | 2026-11-18 | `calculus/ivt-mvt-rolles-theorem-study-sheet.html` for the theorems; the max and min rules are covered by `calculus/practice-extrema-mvt-worksheet.html` and `calculus/Derivative Tests Study Sheet.html` |
| `polynomials_rational_functions_worksheet.html` (Polynomials & Rational Functions) | 2026-12-25 | `precalc/asymptotes-discontinuities-worksheet.html` for rational functions; `test-prep/sat/SAT-Math-9-Polynomials-and-Factoring.html` (SAT Math 10) for zeros and factors; `test-prep/act/ACT-Math-Functions-and-Graphs.html` for end behavior |

The old address, `test-prep/sat/SAT-Desmos-Strategies.html`, now holds a short forwarding page that points to the series, so existing links and bookmarks still lead somewhere useful. Its catalog record is marked `"hidden": true`.

The same goes for `calculus/IVT_EVT_MVT_Extrema_Sheet.html`: that address holds a forwarding page to the new study sheet and the two extrema sheets, and its catalog record is marked `"hidden": true`.

`algebra/polynomials_rational_functions_worksheet.html` was retired because it predates the current sheet format. That address holds a forwarding page to the three sheets in its row, and its catalog record is marked `"hidden": true`. One of its topics has no course sheet yet: sketching a polynomial graph from its end behavior and the multiplicity of its zeros. The three sheets teach the pieces.

## Retiring another sheet

1. Move the file into this folder.
2. If other pages or students may still have the old link, leave a short forwarding page at the old address and mark its catalog record `"hidden": true`. Otherwise remove the catalog record.
3. Add a row to the table above.
4. Run `python3 _build/check_catalog.py`, then publish.

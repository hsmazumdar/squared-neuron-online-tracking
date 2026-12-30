# Exp09 addendum: verdict counts in the W/T/L column (30 Dec 2026, IST)

This addendum corrects how the "W/T/L vs FQ" column in `REPORT.md` (and in `results/report_tables.md`, `exp09_table.tex`) should be read. The locked files (`PREREGISTRATION.md`, `analyze9.py`, `verdicts.json`, `paired_vs_baselines.csv`) are unchanged; no verdict or hypothesis outcome changes.

## What the old column counted
`analyze9.py` (line 160) builds `wtl = (better, equivalent + inconclusive, worse, equivalent)` from the per-cell paired bootstrap verdicts (margin 0.01). The middle number "T" ("tied") therefore **lumps equivalent and inconclusive cells together**, as the preregistration's descriptive win/tie/loss definition says. The G1 non-inferiority count uses a different rule: a cell is non-inferior when its CI upper bound is below +0.01. That includes all better and equivalent cells and **some** inconclusive cells (those whose CI spans −0.01 but stays below +0.01). So "better + tied" is not the non-inferiority count, and "0 worse" does not mean "all 72 passed".

## Regenerated counts (per-rank frozen configurations, vs full-quadratic NLMS, 72 cells)
Produced by `verdict_breakdown.py` from the locked `results/paired_vs_baselines.csv`; output `results/verdict_breakdown.csv` (all baselines). The NI column equals `cells_noninferior` in `verdicts.json` for every focal method.

| Method | better | equivalent | inconclusive | worse | non-inferior (G1 cell rule) | inconclusive & non-inferior | inconclusive & not non-inferior | old W/T/L |
|---|---|---|---|---|---|---|---|---|
| sq (k=r) | 16 | 9 | 9 | 38 | 33 | 8 | 1 | 16/18/38 |
| shared (k=r) | 28 | 4 | 8 | 32 | 33 | 1 | 7 | 28/12/32 |
| dual (k=r) | 17 | 3 | 17 | 35 | 24 | 4 | 13 | 17/20/35 |
| shared (k=2r) | 48 | 6 | 18 | 0 | 64 | 10 | 8 | 48/24/0 |
| dual (k=2r) | 48 | 6 | 18 | 0 | 63 | 9 | 9 | 48/24/0 |
| truncated RLS | 39 | 2 | 18 | 13 | 48 | 7 | 11 | 39/20/13 |

Linear NLMS, static and persistence are worse in all 72 cells.

## Correction to REPORT.md, interpretation point 2
"non-inferior to full-quadratic NLMS in 63–64 of 72 cells and never worse" should read: non-inferior in 63 (dual) and 64 (shared) of 72 cells; 48 cells better beyond the margin, 6 equivalent, 18 inconclusive, 0 worse. The 9 (dual) and 8 (shared) cells that are not non-inferior are inconclusive (CI upper bound ≥ +0.01), not demonstrated losses. G1 still passes (pooled CI upper < +0.01 and ≥ 58 cells).

Manuscript v4 Table 4 shows better / equivalent / inconclusive / worse and the non-inferiority count in a separate column.

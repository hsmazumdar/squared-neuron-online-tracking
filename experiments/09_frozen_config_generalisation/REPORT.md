# Exp09 REPORT: frozen-configuration generalisation across unknown drift regimes and input statistics (synthetic robustness test)

Analysis run: 2026-12-30 10:56:41 IST (locked `analyze9.py`, sha256 8ec59640…9104c, unchanged; `sha256sum -c PREREGISTRATION.sha256` and `ANALYSIS_LOCK.sha256` both OK immediately before the run).
Sweep: `python3 oadapt9.py sweep --phase all`, started 2026-12-30 10:02:53 IST, finished 10:55:42 IST: **1728/1728 tasks, 0 errors**, 3168.5 s on 7 workers. No reduction of stream length, seeds or grids.
Design (unchanged from PREREGISTRATION.md): 72 cells = 6 drift regimes (rotate_slow, rotate_fast, eigdrift, mixed, abrupt, switching) × 4 input types (iid, corr κ∈[10,30], AR(1) ρ=0.9, corr AR(1)) × ranks 2/4/8; d = 16, noise 0.1, 2,000-sample warm start, 16,000-sample stream; 4 development seeds (9100–9103) and 20 fresh evaluation seeds (9200–9219) per cell. One configuration per method and rank (PRIMARY) chosen on the 96 pooled development streams of that rank, frozen, evaluated on the evaluation seeds. Margin 0.01 nRMSE; stratified bootstrap 95% CIs (10,000 resamples).

**Framing.** This is a SYNTHETIC robustness test. No real-data claim follows from it; a real chronological data stream is still pending.

## Preregistered hypotheses and verdicts (frozen PRIMARY = one configuration per method per rank)

Values: point estimate [95% CI]. Δ = method − comparator, nRMSE.

| Hypothesis | dual (k=r) | shared (k=r) | dual (k=2r), secondary | shared (k=2r), secondary |
|---|---|---|---|---|
| **G1** non-inferiority to full-quadratic NLMS: pooled Δ CI upper < +0.01 AND ≥58/72 cells non-inferior | **FAIL**: Δ = +0.034 [+0.032, +0.037]; 24/72 cells | **FAIL**: Δ = +0.049 [+0.047, +0.052]; 33/72 cells | **PASS**: Δ = −0.032 [−0.034, −0.029]; 63/72 cells | **PASS**: Δ = −0.032 [−0.034, −0.029]; 64/72 cells |
| **G2** rotation equivalence to truncated RLS: ≥18/24 rotation cells equivalent AND pooled rotation Δ CI inside ±0.01 | **FAIL**: 4/24 equivalent (7 better, 2 inconclusive, 11 worse); pooled Δ = +0.022 [+0.021, +0.022] | **FAIL**: 6/24 equivalent (8 better, 5 inconclusive, 5 worse); pooled Δ = −0.004 [−0.005, −0.003] (inside margin; cell criterion failed) | **FAIL**: 5/24 equivalent (10 better, 4 inconclusive, 5 worse); pooled Δ = −0.008 [−0.009, −0.007] (inside margin) | **FAIL**: 5/24 equivalent (10 better, 4 inconclusive, 5 worse); pooled Δ = −0.008 [−0.008, −0.007] (inside margin) |
| **G3** pooled regret (frozen − per-scenario oracle) ≤ that of full-quadratic NLMS (0.0026 [0.0025, 0.0027]) | **FAIL**: 0.048 [0.046, 0.050]; diff +0.045 [+0.043, +0.047] | **FAIL**: 0.053 [0.050, 0.055]; diff +0.050 [+0.047, +0.053] | **FAIL**: 0.0071 [0.0054, 0.0091]; diff +0.0045 [+0.0028, +0.0065] | **FAIL**: 0.0052 [0.0036, 0.0069]; diff +0.0026 [+0.0010, +0.0043] |

**G4** (secondary, hardware choice: frozen shared (k=r) vs frozen dual (k=r), pooled Δ CI inside ±0.01): **FAIL** with the per-rank (primary) selection, Δ(shared − dual) = +0.015 [+0.012, +0.018]; cell verdicts 12 better, 48 equivalent, 1 inconclusive, 11 worse. With the one-configuration-across-ranks (secondary) selection it **passes (equivalent)**: Δ = −0.0011 [−0.0014, −0.0008]; 1 better, 65 equivalent, 6 inconclusive, 0 worse. At k = 2r (descriptive) the two variants are practically identical: Δ = −0.0001 [−0.0002, −0.00003] (per rank).

Secondary repetition of G1–G3 with one configuration across all ranks gives the same verdicts: k=r dual and shared FAIL G1 (Δ +0.049 and +0.048; 33/72 cells each), G2 (5/24 each, pooled Δ −0.006 inside margin) and G3 (regret 0.063 and 0.052); k=2r dual and shared PASS G1 (Δ −0.031 and −0.032; 63 and 64/72) and FAIL G2 (5/24) and G3 (regret 0.0074 and 0.0053 vs 0.0026).

## Main results (frozen per-rank configurations; pooled = equal-weight mean over the 72 cells)

| Method | ops r2/r4/r8 | pooled nRMSE [CI] | r2 | r4 | r8 | regret vs per-scenario oracle | W/T/L vs FQ |
|---|---|---|---|---|---|---|---|
| persistence | 0/0/0 | 1.021 [1.021, 1.022] | 1.022 | 1.021 | 1.021 | — | 0/0/72 |
| static (warm start only) | 100/168/304 | 1.150 [1.142, 1.158] | 1.235 | 1.123 | 1.092 | — | 0/0/72 |
| linear NLMS | 101/101/101 | 0.902 [0.901, 0.902] | 0.903 | 0.901 | 0.900 | +0.079 | 0/0/72 |
| sq (k=r) | 252/402/702 | 0.220 [0.218, 0.222] | 0.269 | 0.206 | 0.186 | +0.021 | 16/18/38 |
| shared (k=r) | 253/403/703 | 0.212 [0.210, 0.215] | 0.264 | 0.195 | 0.177 | +0.053 | 28/12/32 |
| dual (k=r) | 254/404/704 | 0.197 [0.195, 0.200] | 0.217 | 0.196 | 0.178 | +0.048 | 17/20/35 |
| shared (k=2r) | 403/703/1303 | 0.131 [0.129, 0.134] | 0.128 | 0.123 | 0.143 | +0.005 | 48/24/0 |
| dual (k=2r) | 404/704/1304 | 0.131 [0.129, 0.134] | 0.129 | 0.123 | 0.143 | +0.007 | 48/24/0 |
| full-quadratic NLMS | 1053 | 0.163 [0.162, 0.164] | 0.168 | 0.162 | 0.159 | +0.003 | — |
| truncated RLS | ≈86,700–86,900 | 0.154 [0.153, 0.155] | 0.152 | 0.153 | 0.157 | +0.009 | 39/20/13 |

By regime (pooled nRMSE): dual (k=r) 0.103 / 0.122 / 0.213 / 0.214 / 0.295 / 0.235 and shared (k=r) 0.076 / 0.098 / 0.287 / 0.298 / 0.250 / 0.264 for rotate_slow / rotate_fast / eigdrift / mixed / abrupt / switching, versus full-quadratic NLMS 0.090 / 0.151 / 0.108 / 0.162 / 0.276 / 0.193, truncated RLS 0.071 / 0.111 / 0.094 / 0.129 / 0.292 / 0.225, and dual (k=2r) 0.073 / 0.094 / 0.108 / 0.122 / 0.230 / 0.163.
By input type, correlated and AR(1) inputs did not degrade the squared models: dual (k=2r) 0.137 / 0.139 / 0.125 / 0.124 (iid / corr / ar1 / corr_ar1), full-quadratic NLMS 0.157 / 0.172 / 0.160 / 0.163, truncated RLS 0.133 / 0.147 / 0.154 / 0.181.
No evaluation run diverged for any method (0 of 1,440 per method), so the divergence sensitivity analysis equals the primary analysis. Figure: `exp09_pooled_vs_ops.png`.

## Interpretation (descriptive, not confirmatory)
1. **At width k = r a single frozen configuration does not generalise across drift regimes.** It is competitive or better under rotation, but it loses badly under eigenvalue sign change, mixed drift and abrupt/switching drift (e.g. dual k=r eigdrift iid rank 4: 0.338 vs 0.096 for full-quadratic NLMS). Its regret relative to per-scenario tuning (≈0.05) is about 20× that of full-quadratic NLMS (0.003), so the earlier per-scenario results for k = r overstate what a deployer who does not know the drift type would get.
2. **At width k = 2r the frozen model is the most accurate method tested** (pooled 0.131 vs 0.154 truncated RLS and 0.163 full-quadratic NLMS), non-inferior to full-quadratic NLMS in 63–64 of 72 cells and never worse. G1 passes. Its cost is 404/704/1304 ops vs 1053 for full-quadratic NLMS, so at rank 8 it costs more. It still fails G3 (regret 0.005–0.007 vs 0.003) and G2, where the cell criterion fails mainly because the model is *better* than truncated RLS in 10 of 24 rotation cells (equivalence, not superiority, was the criterion), while being worse in 5.
3. **Selection sensitivity.** The frozen rank-2 dual (k=r) configuration lies on the grid edge (μ_w = 2.5); it raises rank-2 rotation error (≈0.15–0.17 vs ≈0.07–0.09 for shared) and drives the primary G4 failure. With one configuration across ranks the dual and shared variants are equivalent (G4 passes). Rank-4/8 dual k=2r selections are at μ_a = 0.003 (grid minimum).
4. Correlated and temporally dependent inputs did not hurt the squared models relative to iid; they hurt truncated RLS and full-quadratic NLMS slightly more.

## Deviations and notes
- `analyze9.py` writes the tables to `results/report_tables.md` and the verdicts to `results/verdicts.json`; this REPORT.md was written by hand after the analysis, copying numbers from those files (the prereg lists REPORT.md as an analysis deliverable). No number here comes from anywhere else.
- `analyze9.py` printed two NumPy "Mean of empty slice" RuntimeWarnings; they come from grid configurations that diverged on every stream of a cell (all-NaN columns), which the code maps to +inf before selection, so they do not affect selections or verdicts.
- The secondary per-input/per-regime breakdowns and win/tie/loss tables are in `results/report_tables.md`; per-cell values in `results/cell_summary.csv`, paired differences in `results/paired_vs_baselines.csv`, per-seed values in `results/per_seed.csv`, regret in `results/pooled.csv`.
- Raw per-task JSON files (`results/raw/`, 1,728 files) are not included in the shared package.
- No other deviation. Times are IST (Asia/Kolkata).

# Exp08 REPORT — shared-denominator control for dual-normalised squared NLMS

Directory: /workspace/snn_online_v8 (box). PREREGISTRATION.md was written and hash-locked (PREREGISTRATION.sha256) at 2026-12-30 09:16:40 IST, before any tuning or evaluation stream of the main sweep ran. Evaluation seeds 800–823 (24, fresh, paired); tuning seeds 3000–3002 and 4000–4002 (the Exp05 and Exp06 tuning seeds, reused for selection only). Noise 0.1, d = 16, full 16,000-sample prequential streams after a 2,000-sample burn-in. All numbers are stream-average clean nRMSE; Δ is a paired mean difference with a 95% percentile bootstrap CI (10,000 resamples, seed 7); margin 0.01.

## Bottom line (honest reading)
- **The control did not exist before.** The original squared NLMS (sq) uses one step size and one shared denominator for every parameter.
- **Under pure rotation (H2: PASS, 6/6), the separate denominator contributes nothing.** shared_sep and dual are identical to within 0.0001 nRMSE. All of dual's advantage over sq under rotation (0.003–0.013) comes from the extra step-size freedom: both models pick a very small μ_a.
- **Under eigenvalue sign change at k = r, the separate denominator matters, but it is the smaller part of the gain.** dual beats shared_sep beyond the margin in all three k = r sign-change cells, by 0.020–0.039, but shared_sep alone closes 90%, 92% and 50% of the sq→dual gap at ranks 2, 4 and 8.
- **H1 was only PARTIALLY SUPPORTED (4/7).** The preregistered sign-change family includes the k = 2r cells. On mixed drift at k = 2r (ranks 4 and 8), dual and shared_sep are equivalent (Δ ≈ 0.0000). On eigdrift at k = 2r, rank 8, dual is **worse** than shared_sep beyond the margin (+0.042). That reversal comes from dual's tuning-seed selection picking a high-variance setting; see the exploratory check below.
- In the preregistered 80-pair sensitivity grid, shared_sep can raise μ_a to 2.5. There the k = r, rank-8 sign-change cell drops to Δ = −0.008 [−0.011, −0.005], which is non-inferior but not beyond the margin, and shared_sep then closes 89% of the gap. H1 becomes 3/7, with 2/3 at k = r.

## Models (exact formulas)
Prediction (all models): ŷ = c + vᵀx + Σ_j a_j p_j², p_j = w_jᵀx, s_j = 2a_j p_j, e = y − ŷ, ε = 1e-8; updates use pre-update a, W.
G_a = 1 + ‖x‖² + Σ_j p_j⁴ (gradient energy of the c, v, a block); **G = G_a + ‖x‖² Σ_j s_j²** (gradient energy of all parameters c, v, a, W).
- **sq**: c, v, a and W all step μ·e/(ε+G).
- **shared_sep (new control)**: c += μ_a e/(ε+G); v += μ_a e x/(ε+G); a_j += μ_a e p_j²/(ε+G); w_j += μ_w e s_j x/(ε+G). This is the same shared denominator G as sq, with two step sizes. With μ_a = μ_w it reproduces sq: max |ΔE²| 3.8e-12, floating-point order only (check_equivalence.log).
- **dual**: c, v, a step μ_a e/(ε+G_a); W steps μ_w e/(ε+G). The 'dual' branch reproduces the Exp05 run_dual: max |ΔE²| 1.6e-13.
shared_sep and dual differ **only** in the c, v, a denominator (G vs G_a). The W update is identical.
Estimated ops/sample: k = r, ranks 2/4/8: sq 252/402/702, shared_sep 253/403/703, dual 254/404/704. k = 2r, ranks 4/8: 702/1302, 703/1303, 704/1304. fq_nlms 1,053. rls_trunc ≈86,700–86,900.

## Run
Smoke test 3/3 ok (seed 9008, reduced grids). Main sweep: 330/330 tasks ok, **0 errors, 503 s** with 7 workers under nohup (6 tuning + 24 eval seeds × 11 stream cells). Every grid config ran on every seed. Selection used only the tuning seeds: lowest mean observed-label MSE, excluding configs that diverged on any tuning seed. **No selected configuration diverged on any evaluation seed (n = 24 for every pair).** There was no reduction in stream length or seed count. The seed count is double the 12 used in Exp05/06.

## H1 (primary): dual − shared_sep on sign-change cells — PARTIALLY SUPPORTED (4/7; k = r subset 3/3)
| Cell | sq | shared_sep | dual | Δ dual − shared [95% CI] | Verdict |
|---|---|---|---|---|---|
| eigdrift r2, k=r | 0.2736 | 0.0839 | 0.0628 | −0.0211 [−0.0221, −0.0202] | dual better beyond margin |
| eigdrift r4, k=r | 0.3275 | 0.0968 | 0.0768 | −0.0200 [−0.0217, −0.0180] | dual better beyond margin |
| eigdrift r8, k=r | 0.2191 | 0.1803 | 0.1412 | −0.0392 [−0.0472, −0.0308] | dual better beyond margin |
| eigdrift r4, k=2r | 0.1045 | 0.0985 | 0.0786 | −0.0199 [−0.0216, −0.0179] | dual better beyond margin |
| eigdrift r8, k=2r | 0.1104 | 0.1007 | 0.1424 | **+0.0417 [+0.0173, +0.0700]** | **dual worse beyond margin (contrary)** |
| mixed r4, k=2r | 0.1132 | 0.0989 | 0.0988 | −0.0001 [−0.0001, +0.0000] | equivalent |
| mixed r8, k=2r | 0.1259 | 0.1161 | 0.1161 | +0.0000 [−0.0000, +0.0000] | equivalent |

## H2 (primary): dual − shared_sep on rotation — PASS (6/6 equivalent)
rotate_slow r2/r4/r8: −0.0001 [−0.0001, −0.0001], −0.0001 [−0.0001, −0.0000], −0.0001 [−0.0001, −0.0000]. rotate_fast r2/r4/r8: −0.0001 [−0.0001, −0.0001], −0.0000 [−0.0000, +0.0000], −0.0000 [−0.0000, +0.0000]. Both beat sq in every rotation cell (shared − sq −0.003 to −0.013, all CIs < 0; beyond the margin only at rotate_fast r4).

## Fraction of the sq → dual gap closed by shared_sep: F = (sq − shared)/(sq − dual)
F is computed only where sq − dual > 0.01, with a paired bootstrap 95% CI.
| Cell | sq − dual | F primary grid [CI] | F sensitivity grid [CI] |
|---|---|---|---|
| eigdrift r2, k=r | 0.211 | **0.90 [0.88, 0.92]** | 0.90 [0.88, 0.92] |
| eigdrift r4, k=r | 0.251 | **0.92 [0.91, 0.93]** | 0.93 [0.92, 0.94] |
| eigdrift r8, k=r | 0.078 | **0.50 [0.28, 0.61]** | 0.89 [0.87, 0.92] |
| eigdrift r4, k=2r | 0.026 | 0.23 [−0.09, 0.39] | 0.38 [0.14, 0.48] |
| rotate_fast r4, k=r | 0.013 | 1.00 [1.00, 1.00] | 1.00 |
| mixed r4, k=2r | 0.014 | 1.00 [0.99, 1.00] | 1.00 |
| other cells | < 0.01 or negative | no gap | no gap |
At k = r under sign change, the extra step size accounts for most of the improvement over sq (0.19 and 0.23 nRMSE of the 0.21 and 0.25 gaps at ranks 2 and 4). The separate denominator accounts for a residual 0.020–0.039 that stays beyond the margin on the primary grid.

## Selected step sizes and boundary hits (results/selected_hparams.csv)
- Rotation and mixed, k = 2r: both models choose the same μ_w (0.1–0.6) and a tiny μ_a (shared 0.01, dual 0.003). **dual hits the low μ_a edge (0.003) in all 8 of these cells.** The a-block barely adapts in this regime, which is why the denominator is irrelevant there.
- Sign change (eigdrift): both models choose **μ_w = 0.03, the low edge, in every k = r cell and at k = 2r rank 4**. dual chooses μ_a 0.3–0.6 (interior). **shared_sep hits the high μ_a edge (1.0) in all four of these primary-grid cells.** In the sensitivity grid it moves to μ_a = 1.0/1.5/2.5 (r2/r4/r8 at k = r; 2.5 is again the edge at r8) and 1.5 at k = 2r r4.
- sq picks μ 0.1–1.5 (interior).
- Mechanism (S4): the mean G_a/G for the selected configs is 0.16–0.37, falling with rank. At equal μ_a, a shared denominator shrinks the a-step by about 2.7–6×. shared_sep can make up for the mean shrinkage with a larger μ_a, but not for the per-sample variation of G/G_a. That variation is driven by ‖x‖²Σs_j², which changes as units grow, collapse and change sign. This is consistent with the residual gap at sign change, but it was not tested directly.

## Reference rows (primary grid, Δ vs dual)
- rotate: rls_trunc 0.042–0.100, fq_nlms 0.069–0.131 (table above / report_tables.md).
- Sign change, k = r: dual − rls_trunc −0.0097 [−0.0117, −0.0074] (r2), +0.0086 [+0.0017, +0.0177] (r4), **+0.0669 [+0.0424, +0.0949] (r8)**. dual − fq_nlms −0.046 (r2), −0.019 (r4), **+0.046 [+0.022, +0.074] (r8)**.
- k = 2r: eigdrift r4/r8 dual − rls +0.010/+0.068, dual − fq −0.017/+0.047. mixed r4/r8 dual − rls +0.0042 [+0.0018, +0.0068] / +0.0066 [+0.0051, +0.0081] (non-inferior, replicating Exp06 C1 on mixed), dual − fq −0.041/−0.023.
- **Caution for the manuscript:** on these fresh seeds, dual at rank 8 under sign change is clearly worse than both full-quadratic NLMS and truncated RLS. That is worse than in Exp05 (+0.021 vs RLS) and Exp06 (+0.033 vs RLS, k = r). Rank-8 sign change should be described as a weak spot, not as non-inferior.

## Exploratory, not preregistered (exploratory_selection_r8k2x.py / .log)
The contrary eigdrift r8, k = 2r cell is a tuning near-tie. dual's tuning-seed winner (μ_a 0.6, μ_w 0.03; tuning MSE 0.01949) scores 0.142 on eval, with a bimodal spread across seeds of 0.086–0.325. The runner-up (μ_a 0.003, μ_w 0.6; tuning MSE 0.01973, 1.2% worse) scores 0.1007 on eval, the same as shared_sep. So dual's grid contains shared_sep's regime, and the reversal reflects a high-variance "fast a, slow W" regime chosen on 6 tuning seeds, not an intrinsic disadvantage of the separate denominator. The same regime is what dual selects at eigdrift r8, k = r, so the rank-8 sign-change numbers are sensitive to selection noise. Per the preregistration, the preregistered verdict stands: the cell counts as contrary.

## Deviations from the preregistration
None in design, grids, seeds, metrics or decision rules. Notes: (1) analyze8.py was written while the sweep was running, before any result was inspected, and implements the preregistered rules unchanged. (2) The exploratory selection check above is post hoc and labelled as such. (3) The box clock runs in UTC; timestamps here were converted to IST.

## LaTeX-ready summary paragraph (also in exp08_summary.tex)
To separate the effect of the second normaliser from that of the extra step size, we added a preregistered control (Exp08; hash-locked before evaluation) in which the coefficients $(c,\mathbf v,\mathbf a)$ and the projections $W$ have separately tuned step sizes $\mu_a,\mu_w$ but share the single NLMS denominator of the original model, $G=1+\lVert\mathbf x\rVert^2+\sum_j p_j^4+\lVert\mathbf x\rVert^2\sum_j s_j^2$ ($p_j=\mathbf w_j^\top\mathbf x$, $s_j=2a_jp_j$); the dual-normalised model differs only in dividing the coefficient step by $G_a=1+\lVert\mathbf x\rVert^2+\sum_j p_j^4$. Both were tuned on the same 56-point $(\mu_a,\mu_w)$ grid and the same six tuning seeds, and evaluated on 24 fresh seeds at noise 0.1 (Table~\ref{tab:exp08}). Under subspace rotation the two were equivalent in all six conditions ($|\Delta|\le 0.0001$ nRMSE), so the rotation advantage over the original squared NLMS comes from the extra step size alone. Under eigenvalue sign change with $k=r$, the dual normaliser was better beyond the 0.01 margin at ranks 2, 4 and 8 ($\Delta=-0.021$, $-0.020$, $-0.039$), although the shared-denominator control already closed 90\%, 92\% and 50\% of the gap between the original model and the dual-normalised model. With $k=2r$ the two were equivalent on mixed rotation and sign-change drift, and at rank 8 under sign change the dual model was worse ($+0.042$), a result traced to a near-tie in step-size selection on the tuning seeds. The preregistered hypothesis that the separate denominator helps in every sign-change condition was therefore only partially supported (4 of 7 conditions): the second normaliser gives a consistent but modest benefit specifically when coefficient signs reverse at width $k=r$, and most of the improvement over the original model is attributable to decoupling the two step sizes.


## Files
PREREGISTRATION.md / .sha256, config.json (make_config.py), oadapt8.py, oadapt8_base.py (unchanged Exp05/06 base), check_equivalence.py/.log, analyze8.py, exploratory_selection_r8k2x.py/.log, smoke.log, sweep.log, results/{verdicts.json, selected_hparams.csv, cell_summary.csv, paired_diffs.csv, gap_fraction.csv, per_seed.csv, report_tables.md}, exp08_table.tex, exp08_summary.tex, exp08_results_to_share.zip. Raw per-task JSON/NPZ files (results/raw, about 45 MB) are kept on the box but not in the zip.

# Exp06 PREREGISTRATION — dual-normalised squared NLMS with k=2r + stalled-unit re-seeding on the full step-size grid

Written: 2026-12-30 01:06 IST (2026-12-29 19:36 UTC), BEFORE any tuning-seed or evaluation-seed stream of the main sweep was generated or run.
Runs made before writing: (i) one timing benchmark of a tuning-mode task on seed 9003 (used nowhere else; output in a temp dir, only wall time inspected); (ii) a smoke test (smoke.log, results/smoke) on tuning seed 4000 (tune phase, reduced grids) and seed 9002 (eval phase; used nowhere else), ranks 2 and 8, noise 0.1, which only checked that the code runs. No design, grid or criterion below was changed after them.
Frozen files: config.json, oadapt6.py, oadapt6_base.py (byte copy of exp04 oadapt4.py = exp05 oadapt5_base.py, sha256 8b7ccf79…eeda). sha256 sums of these files and of this document are recorded in PREREGISTRATION.sha256 at this time.

## Why
Exp05 (preregistered, eval seeds 300–311) confirmed that dual-normalised squared NLMS (dual_k1x, k=r) preserves rotation tracking and beats full-quadratic NLMS at 1.5–4.1× fewer estimated ops, but under eigenvalue sign change it was +0.001/+0.012/+0.021 nRMSE worse than truncated RLS (ranks 2/4/8, noise 0.1) and under mixed rotation+sign drift far behind (0.118/0.225/0.271 vs 0.084/0.095/0.110). Exploratory exp05 leads to be confirmed here on fresh seeds: (1) dual-norm with k=2r (dual_k2x) scored 0.102 vs 0.095 (mixed r4) and 0.119 vs 0.110 (mixed r8) at 704/1,304 vs ~86,800 ops; (2) the stalled-unit re-seeding fix failed its exp05 safety check mainly because its step-size grid omitted dual-norm's selected values (0.01, 0.6).

## Data (unchanged exp04/05 generator, base_seed 20261230)
d=16, burn-in 2000, prequential stream 16000, ranks 2/4/8, label noise 0 and 0.1 (scored against clean targets, clean sd 1); scenarios rotate_slow (5°/1000), rotate_fast (20°/1000), abrupt (switch every 4000), eigdrift (λ1 sign flip over 8000 samples), mixed (rotate_fast rotation + eigdrift schedule).
- **Evaluation seeds: 400–411 (12, paired across methods; fresh).**
- **Tuning seeds: 4000–4002 (3; fresh).** Smoke seeds 4000 (tune) and 9002 (eval); benchmark seed 9003.
- 5 scenarios × 3 ranks × 2 noise × (3 tuning + 12 eval) = 90 tuning tasks + 360 evaluation tasks.

## Methods (fixed; exact definitions in config.json → methods / fix, code in oadapt6.py)
1. dual_k1x — dual-normalised squared NLMS, k=r (exp05 run_dual unchanged).
2. **dual_k2x — same with k=2r** (warm start: burn-in rank-truncated fit with 2r components).
3. **fix_k1x — dual_k1x + stalled-unit re-seeding from the streaming residual Oja tracker** (exp05 fix_resid rule unchanged).
4. **fix_k2x — dual_k2x + the same re-seeding rule over its 2r units.**
5. squared_k1x — original squared NLMS (reference only).
6. fq_nlms — full-quadratic NLMS (153 features).
7. rls_trunc — full-quadratic RLS + rank-k truncation every 10 samples (rls_full reported, not primary).
8. rt_win — best sliding-window rank-truncated ridge: W ∈ {32,64,128,192,250,500}, alpha ∈ {1e-5,1e-4,1e-3,1e-2}, R ∈ {5,10,25,50,100,250}, R ≤ W (116 configs, tuned jointly).
9. static — burn-in fit, never updated.
Dropped from exp05 (settled there, not needed for any criterion): frozen-projection control and random re-seeding ablation.

## Grids (config.json → grids)
- dual_k1x, dual_k2x: mu_a ∈ {0.003,0.01,0.03,0.1,0.3,0.6,1.0} × mu_w ∈ {0.03,0.1,0.3,0.6,1,1.5,1.9,2.5} (56) — exp05 grid extended one notch at every edge.
- fix_k1x, fix_k2x: the SAME 56 step-size pairs × tau ∈ {0.02,0.05} × Ts ∈ {125,250} × eta ∈ {0.005,0.02} (448). (exp05 selected the lower edges tau 0.05, Ts 250, eta 0.02 in most cells; each grid moved one notch down keeping the exp05 mode.)
- squared_k1x mu {0.03,0.1,0.3,0.6,1,1.5,1.9}; fq_nlms mu {0.01,…,1.9} (8); RLS lambda {0.96,0.97,0.98,0.99,0.995,0.998,0.999} — as exp05.

## Hyperparameter protocol (two phases)
Phase 1 (tune) runs every grid config on tuning seeds 4000–4002. Phase 2 (select) mechanically picks, per (scenario, rank, noise, method), the config with the lowest mean prequential MSE against OBSERVED labels over the 3 tuning seeds; configs that diverge on any tuning seed are excluded; grid-edge selections are flagged (selected_hparams.csv). Phase 3 (eval) then runs ONLY the selected config of each method on evaluation seeds 400–411. Evaluation seeds are never used for selection. (Re-seeding tracker initial vectors are drawn from a per-stream RNG; in eval each method runs with a single config.)

## Endpoints and statistics (as exp05)
Primary endpoint: stream-average prequential clean nRMSE per eval seed. Paired Δ = A − B over the 12 eval seeds; 95% percentile bootstrap CI of the mean (10000 resamples, bootstrap seed 7). **Margin 0.01 nRMSE.** Verdicts: non-inferior if CI upper ≤ +0.01; equivalent if CI ⊂ [−0.01, +0.01]; better beyond margin if CI upper < −0.01; worse beyond margin if CI lower > +0.01. Gap closure G = (squared_k1x − X)/(squared_k1x − rls_trunc) on seed means where the gap > 0.01.
Secondary: noiseless condition; recovery after abrupt switches (first trailing-100-sample clean nRMSE ≤ 0.10 / ≤ 0.20, censored at 4000); principal angles; estimated ops per sample by type (adds, mults, squarings, divs, comparisons) and persistent memory (floats); re-seed counts. Costs are the exp03–05 analytic scalar op-count model, not hardware measurements. No multiplicity correction; all CIs are descriptive 95%. **Noise 0.1 is primary; noiseless is secondary.** A seed on which either method diverged is excluded from that pair and reported.

Estimated ops/sample (state floats) from the frozen cost model, known before any run: dual_k1x 254/404/704 (51/85/153); dual_k2x 404/704/1304 (85/153/289); fix_k1x 411/565/874 at Ts=250; fix_k2x 565/874/1493 at Ts=250; fq_nlms 1053 (153); rls_trunc ≈86,700–86,900 (≈12,000) at ranks 2/4/8. Hence dual_k2x is cheaper than fq_nlms at ranks 2 and 4 (ratio 2.61, 1.50) but MORE expensive at rank 8 (ratio 0.81); C3 at rank 8 therefore cannot pass its cost condition, and this is stated in advance.

## Decision criteria (evaluated mechanically by analyze6.py; all at noise 0.1)
- **C1 (primary) k=2r vs truncated RLS.** Cells: {mixed, eigdrift} × ranks {4, 8} (4 cells). Cell passes if Δ(dual_k2x − rls_trunc) CI upper ≤ +0.01. C1 PASS if 4/4; PARTIAL if both rank-4 cells pass; otherwise FAIL. Rank 2 cells reported descriptively.
- **C2 rotation not harmed by doubling k.** Cells: {rotate_slow, rotate_fast} × ranks {2,4,8} (6). Cell passes if Δ(dual_k2x − dual_k1x) CI upper ≤ +0.01. PASS if 6/6.
- **C3 k=2r vs full-quadratic NLMS at matched error, with op ratio.** Cells: {rotate_slow, rotate_fast, eigdrift, mixed} × ranks {2,4,8} (12). Cell passes if Δ(dual_k2x − fq_nlms) CI upper ≤ +0.01 AND ops(fq_nlms)/ops(dual_k2x) > 1. PASS if 12/12; the error part (non-inferiority count) and the op ratio are reported separately for every cell (abrupt reported descriptively).
- **C4 re-seeding fix on the full grid (for each of k=r and k=2r separately; fix_kX vs dual_kX).** Efficacy: mixed × ranks {2,4,8}; cell passes if Δ(fix − counterpart) CI upper < −0.01 (better beyond margin). Safety: {rotate_slow, rotate_fast, abrupt, eigdrift} × ranks {2,4,8} (12); cell passes if CI upper ≤ +0.01. C4(k) CONFIRMED if efficacy 3/3 and safety 12/12; PARTIAL if efficacy ≥1/3 and safety 12/12; FAIL otherwise. Descriptively also reported: efficacy with CI upper < 0, and fix vs rls_trunc on mixed.
- Descriptive: exp05 replication of dual_k1x vs rls_trunc on eigdrift and mixed; gap closure G for all squared variants; paper table (all methods, noise 0.1 primary and noiseless secondary); Pareto plots of nRMSE vs ops.
Any failed run is reported; no criterion, grid or method is changed after evaluation-seed results are seen. Deviations will be listed in REPORT.md.

# Squared-input neuron compression experiment (v2) — report

Run on the Linux box, 20:19–22:12 IST, 29 Dec 2026. All numbers below are copied from the CSV/JSON files in this archive; full auto-generated tables are in `report_tables.md`.

## What ran
- Model: y_hat = c + v^T x + sum_j a_j (w_j^T x)^2 (a_j free sign), widths k in {1,2,4,8,16}; deployed params = 17k + 17.
- Targets: y = x^T Q x, d = 16, true ranks 1,2,4,8,16; eigenvectors randomly rotated per seed; eigenvalue magnitudes in [0.5,1.5]; rank r>1 has ceil(r/2) positive and floor(r/2) negative eigenvalues; clean variance normalised on the training distribution.
- 12 paired seeds (0–11); 2048 train / 1024 validation / 4096 test / 4096 shifted test (iid Uniform(-sqrt3, sqrt3), unit variance) per seed; same splits for every method.
- Label noise 0 and 0.1 x clean target sd (train + validation labels); test and shifted test always scored on clean targets.
- Baselines: linear ridge; full quadratic ridge (153 params); rank-truncated quadratic ridge (fit symmetric Q by ridge, keep k largest-|eigenvalue| components, refit component coefficients + linear + intercept; deployed factorised = same 17k+17 params as the squared net); one-hidden-layer ReLU MLP, widths 1,2,3,5,8,16,32,64,128,256 (19–4609 params).
- Neural training: full-batch Adam, 3000 steps, cosine LR to 5%, LRs {0.003,0.01,0.03} x 3 inits = 9 candidates per (model,width,seed); checkpoint and candidate chosen on validation (noise-corrected validation nRMSE for noisy labels). Ridge alphas 1e-8..100 (11 values) chosen on validation.
- Sanity checks: exact identity x1x2 = 1/4(x1+x2)^2 - 1/4(x1-x2)^2, and learned 2-unit product fit.
- Smoke test: 8 tasks (ranks 1, 8; seeds 0, 1) in 59 s, OK. Full sweep: 120/120 tasks (5 ranks x 12 seeds x 2 noise levels), 2640 model fits, 6775.6 s wall (~1 h 53 min), 45,989 task CPU-seconds.

## Runs completed / failed
- 120/120 tasks completed; nothing re-run. 2635 fits "ok", 5 "failed" by the predeclared rule (selected val nRMSE >= 1): all are ReLU width 1 at rank 16 (noiseless seeds 6, 8; noisy seeds 3, 6, 8). Kept in per_seed.csv and failed_fits.csv. No non-finite candidates.
- Not a formal failure but notable: squared k=8 at rank 8, noiseless, seed 7 converged to a local minimum (test nRMSE 0.195); the other 11 seeds reach ~1e-7.

## Sanity checks
- Exact identity: 100,007 inputs (Uniform(-10,10)^2 plus sign edge cases and (1e3,-1e3); 50,072 mixed-sign), max abs error 2.84e-14, max rel error 3.44e-15 — passed.
- Learned 2-unit product (12 seeds): d=2, k=2 test nRMSE 1.48e-8 to 6.21e-8; d=16 (14 distractor inputs), k=2: 7.77e-8 to 1.11e-7. Negative control d=2, k=1: 0.675–0.777 (one squared unit cannot represent an indefinite product).

## Smallest validation-chosen model reaching test nRMSE <= 0.10 (mean test nRMSE)
| noise | rank | squared | rank-trunc ridge | full quad ridge | ReLU MLP | linear |
|---|---|---|---|---|---|---|
| 0 | 2 | k=2: 51 p, 100 ops (50 mul/48 add/2 sq), 6.37e-8 | k=2: 51 p, 100 ops, 6.19e-9 | 153 p, 440 ops, 1.15e-8 | h=16: 289 p, 560 ops (272 mul/272 add/16 ReLU), 0.0473 | unreachable (best 1.00) |
| 0 | 8 | k=8: 153 p, 304 ops (152/144/8), 0.0163 (11/12 seeds <= 0.10) | k=8: 153 p, 304 ops, 7.07e-9 | 153 p, 440 ops, 1.17e-8 | unreachable (best 0.166 at h=256, 4609 p) | unreachable (best 1.01) |
| 0.1 | 2 | k=2: 51 p, 100 ops, 0.0153 | k=2: 51 p, 100 ops, 0.0152 | 153 p, 440 ops, 0.0276 | h=16: 289 p, 560 ops, 0.0845 | unreachable |
| 0.1 | 8 | k=8: 153 p, 304 ops, 0.0254 | k=8: 153 p, 304 ops, 0.0253 | 153 p, 440 ops, 0.0293 | unreachable (best 0.186 at h=256) | unreachable |

General pattern: squared and rank-truncated ridge both need exactly k = true rank. ReLU reaches 0.10 only at ranks 1–2 and never at ranks 4–16, even with 4609 params.

## Decisive comparison: squared net vs rank-truncated quadratic ridge at equal deployed params (k = true rank, paired diff squared − ranktrunc, 95% bootstrap CI over 12 seeds, test nRMSE)
| noise | rank | squared | rank-trunc | diff [CI] | verdict |
|---|---|---|---|---|---|
| 0 | 1 | 6.61e-8 | 5.44e-9 | +6.06e-8 [5.58e-8, 6.56e-8] | within tie margin (both ~exact) |
| 0 | 2 | 6.37e-8 | 6.19e-9 | +5.75e-8 [5.21e-8, 6.32e-8] | within tie margin |
| 0 | 4 | 6.36e-8 | 6.67e-9 | +5.69e-8 [5.25e-8, 6.19e-8] | within tie margin |
| 0 | 8 | 0.0163 | 7.07e-9 | +0.0163 [5.50e-8, 0.0488] | ranktrunc better (one stuck seed) |
| 0 | 16 | 6.83e-8 | 7.01e-9 | +6.13e-8 [5.85e-8, 6.42e-8] | within tie margin |
| 0.1 | 1 | 0.01245 | 0.01279 | −3.3e-4 [−1.38e-3, 1.16e-3] | tie |
| 0.1 | 2 | 0.01533 | 0.01518 | +1.5e-4 [−4.0e-4, 7.1e-4] | tie |
| 0.1 | 4 | 0.02039 | 0.02082 | −4.3e-4 [−1.02e-3, 1.8e-4] | tie |
| 0.1 | 8 | 0.02540 | 0.02530 | +1.1e-4 [−2.1e-4, 4.9e-4] | tie |
| 0.1 | 16 | 0.03709 | 0.02850 | +8.6e-3 [4.1e-5, 0.0254] | within tie margin (ranktrunc lower) |

Over all 25 (rank, k) pairs: squared never beats rank-truncated ridge noiselessly (6 ranktrunc-better, 19 within the 0.01 tie margin); with noise 1 squared-better (k=8 at rank 1, where rank-truncated ridge with excess components fits noise), 5 ranktrunc-better (k < true rank), rest ties. When k < rank, rank-truncated ridge is slightly better (e.g. rank 16, k=4: diff +0.0337 [0.0258, 0.0421]).

## Squared net vs ReLU MLP at matched params
Squared net better in 23/25 (noiseless) and 24/25 (noisy) width-matched pairs; e.g. rank 2, squared k=2 (51 p) 6.37e-8 vs ReLU h=3 (55 p) 0.343, diff CI [−0.358, −0.326].

## Subspace recovery (noiseless, squared net)
Fraction of the true interaction subspace in span(w_j): = k/r for k < r, 1.000 for k >= r at every rank (rank 8, k=8: mean 0.990, due to the stuck seed). Largest principal angle (top-r eigvecs of learned Q vs true, k >= r): ~2e-6 to 4e-6 deg at k = r for ranks 1–4; rank 16 k=16: 5.7e-14 deg; rank 8 k=8: mean 7.3 deg, max 87.5 deg (seed 7). Relative Q Frobenius error ~5e-8 to 1e-7 at k = r except rank 8 k=8 (mean 0.0156, max 0.188).

## Noise and shift
- Label noise 0.1: squared and rank-truncated ridge tie at k = rank for ranks 1–8 (table above); both beat full quadratic ridge at low rank (e.g. rank 2: 0.0153 vs 0.0276) because fewer parameters absorb less noise. At rank 16, squared k=16 (0.0371) is worse than rank-trunc (0.0285) and full quad (0.0286).
- Shifted bounded-uniform inputs: same picture. At k = rank: noiseless ties within margin except rank 8 (one stuck seed); noisy all CIs include 0 except rank 16 (within margin). No method gains or loses relative standing under shift.

## Decision
Branch 1 applies: the squared network beats the ReLU MLP but ties rank-truncated quadratic ridge at the same deployed parameter count. The compression comes from low-rank quadratic structure, not from the neuron architecture itself. A follow-up paper needs a further result (e.g. simpler online adaptation, or lower measured hardware cost).
Compression breakdown: the squared/low-rank model needs 17r+17 params versus 153 for full quadratic ridge, so it is smaller for ranks 1, 2 and 4 (34, 51, 85 params), equal at rank 8 (153 params, but 304 vs 440 ops), and larger at rank 16 (289 params / 576 ops vs 153 / 440). The advantage over the direct quadratic baseline therefore breaks down at true rank 8 and reverses at rank 16. The fresh-seed repeat (seeds 100–111 in config) was not run because the squared net did not beat rank-truncated ridge.

## Deviations
- Ran on the Linux box (Python 3.13.5) rather than on the user's PC; nothing re-run; script unchanged after the smoke test.
- Operation counts are analytic floating-point estimates; no FPGA power, resource or latency measurement.
- For noisy labels, selection uses a noise-corrected validation nRMSE (clipped at 0), since validation labels are noisy.
- Neural search budget fixed at 9 candidates per width (same for squared and ReLU).

## Package versions
numpy 2.6.0, scipy 1.18.1, pandas 3.1.2, matplotlib 3.11.2, torch 2.16.0+cpu (full list in package_versions.txt).

## Files
per_seed.csv, summary.csv, targets_smallest_model.csv, paired_comparisons.csv, matched_error_comparison.csv, subspace_recovery_noiseless.csv, failed_fits.csv, neural_candidates_all.csv, decision_inputs.json, identity_and_product.json, report_tables.md, plots/*.png.

# PREREGISTRATION — SENA reverse learning gate test (sena_gate_v1)

Written 2026-12-30 00:17 IST, **before** the full sweep (seeds 0–19). Only the smoke test (seeds 1000–1001, shortened epochs) had been run; its outputs are kept in results/raw_smoke and are excluded from all analysis. The criterion thresholds below were chosen with knowledge of the repo's published convergence curves (sena2026/results/digital.json) and the smoke run; this is disclosed.

## Question
Does SENA's peaked reverse characteristic R(x) = [|x| ≤ r], r ~ U[0, N), used as the *learning gate*, improve learning relative to
(a) **open**: gate always 1 (every eligible update applied),
(b) **random**: input-independent Bernoulli gate whose per-epoch open probability among eligible events equals the peaked arm's realised rate on the same seed and same layer (rate-matched, seed-paired),
(c) **det**: deterministic window |x| ≤ θ, θ reset each epoch to the quantile of |x| over the previous epoch's eligible events so its open rate tracks the same matched rate (θ₀ = N/2).

Forward rule (random-threshold neuron), calibration, back-signal threshold gate b, ±1 integer update arithmetic, clipping, weight widths and schedules are the repo's, unchanged (bit-exact fidelity test for the peaked arm). Gates replaced: p (output-layer reverse gate on the back-propagated signal; eligible = output error d≠0) and a (hidden-layer learning gate; eligible = back-signal gate b=1). The output-layer weight update itself is ungated in the repo and stays ungated.

## Tasks (all from the repo)
logic663 (AiOiXi golden twin, Papilio on-chip learning task, 200 epochs, eval every 5), symmetry (1995 task), xor2d, cancer, digits (exp_digital.py SPECS), mnist16 (784‑16‑10 = Papilio C1 calibration‑slice shape, repo MNIST file, 30 epochs).
Seeds 0–19 (20 paired seeds), identical data/init/RNG streams per seed across arms.

## Primary endpoint
Final held-out accuracy at the fixed final epoch (T_final stochastic votes; logic663: joint accuracy on all 64 patterns, T=32 with early exit), paired difference **peaked − random(matched)** per task, mean with 95% percentile bootstrap CI over seeds (10,000 resamples).
Decision: peaked improves learning on a task if the CI lower bound > 0; worse if the upper bound < 0; equivalent if the CI lies within ±2 percentage points; otherwise inconclusive.

## Co-primary
Applied weight writes (hidden-layer, and total) until the held-out curve first reaches the criterion: logic663 0.95, symmetry 0.90, xor2d 0.85, digits 0.85, mnist16 0.70, cancer 0.90. Reported as reach rate per arm and paired difference over seeds where both arms reach.

## Secondary
peaked − open, peaked − det (same statistics); total applied writes; accuracy vs applied writes; stability = SD of the held-out curve over the last 10 evaluation points and oscillation index = 1 − |net weight change|₁ / gross ±1 writes; failure = final accuracy below criterion; rate-matching quality (random vs peaked realised hidden/output gate rates).
Six tasks are tested; no multiplicity correction is applied, and this is stated in the report.

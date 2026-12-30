# SENA reverse learning gate — does the peaked gate improve which updates are made?

Run on the Linux box, 30 Dec 2026 (sweep 00:16–00:53 IST). All numbers below are taken from results/summary.csv, results/contrasts.csv and results/rate_matching.csv, which analyze.py produced from results/raw/*.json.

## What ran
- **Source code.** hsmazumdar/SENA-stochastic-FPGA-learning at commit **dae893375621d92294f11b033bf8128899e03460**, cloned with git. The experiment imports `StochasticNet`/`StochasticConfig` from `sena2026/sim/stochastic_core.py`, `get_dataset` from `sena2026/sim/datasets.py`, and `Net663` from `papilio_logic_learn_AiOiXi/host/golden_logic663_skip.py` (the AiOiXi golden twin).
- **Gate hook (src/gated_core.py).** `train_epoch` (StochasticNet) and `train_sample` (Net663) are copied line for line. The only change routes the two reverse-characteristic tests through a Gate object: **p = [|x_k| ≤ r1]**, the output-layer gate on the back-propagated signal, and **a = [|x_j| ≤ r2]**, the hidden-layer learning gate. The forward random-threshold rule, calibration, the back-signal gate b, the ±1 integer updates, clipping and the schedules are all unchanged. Non-peaked arms still draw r1/r2 from the network RNG and discard them, so the RNG streams stay aligned across arms.
- **Fidelity.** tests/test_fidelity.py checks that gate="peaked" gives weights **bit-identical** to the unmodified repo classes on logic663, symmetry, xor2d, digits and mnist16. All checks passed.
- **Arms.** *peaked* (the repo rule). *open* (gate = 1). *random*: Bernoulli gate among eligible events, with a per-epoch, per-layer open probability equal to the peaked arm's realised rate on the same seed. Eligible means d≠0 for p and b=1 for a. *det*: deterministic window |x| ≤ θ, where θ is reset each epoch to the quantile of the previous epoch's eligible |x| at the matched rate (θ₀ = N/2).
- **Tasks**, all taken from the repo:
  - logic663: the AiOiXi 6‑6‑3 net with skip connections, lr_passes=2, N=12, 200 epochs, joint accuracy on all 64 patterns.
  - symmetry, xor2d, cancer and digits, using the exp_digital.py SPECS (hidden units, epochs, T votes).
  - mnist16: a 784‑16‑10 net, the shape of the Papilio C1 calibration slice, trained for 30 epochs on the repo file mnist_bin_t0.3_tr1200_te400_s2026.npz.
- **Seeds.** 20 paired seeds (0–19) per task × 4 arms = **480 training runs. All 480 completed with 0 errors.** The smoke test (seeds 1000–1001, shortened epochs) is kept separately and excluded.
- **Runtime.** Full sweep 2,182 s (36 min) on 3 worker processes, sharing the CPU with another job. Smoke test 39 s.
- PREREGISTRATION.md was written before the full sweep. The primary endpoint is final held-out accuracy at the fixed final epoch, as peaked − random(matched), with a 95% paired bootstrap CI (10,000 resamples).

## Primary result: final held-out accuracy (mean [95% CI], n = 20 seeds per arm)

| Task | peaked | random (rate-matched) | open | det window | peaked − random | peaked − open | peaked − det |
|---|---|---|---|---|---|---|---|
| logic663 (AiOiXi) | 0.999 [0.998, 1.000] | 0.556 [0.520, 0.593] | 0.509 [0.487, 0.531] | 1.000 [1.000, 1.000] | **+44.3 pp [+40.6, +48.0]** better | +49.0 [+46.7, +51.3] | −0.08 [−0.23, 0.00] equiv. |
| digits | 0.915 [0.910, 0.920] | 0.752 [0.745, 0.758] | 0.632 [0.623, 0.640] | 0.930 [0.924, 0.936] | **+16.3 pp [+15.4, +17.3]** better | +28.3 [+27.3, +29.4] | −1.5 [−2.0, −0.9] worse |
| xor2d | 0.675 [0.650, 0.700] | 0.503 [0.487, 0.519] | 0.500 [0.491, 0.509] | 0.674 [0.645, 0.701] | **+17.2 pp [+14.6, +19.8]** better | +17.5 [+14.7, +20.2] | +0.1 [−3.2, +3.6] inconcl. |
| cancer | 0.943 [0.934, 0.951] | 0.940 [0.929, 0.950] | 0.941 [0.933, 0.949] | 0.951 [0.942, 0.959] | +0.35 pp [−0.35, +1.08] equivalent | +0.17 [−0.49, +0.80] equiv. | −0.8 [−1.6, −0.07] worse |
| symmetry (1995) | 0.788 [0.772, 0.800] | 0.789 [0.773, 0.801] | 0.789 [0.777, 0.800] | 0.801 [0.789, 0.814] | −0.11 pp [−2.0, +1.7] inconclusive | −0.10 [−1.9, +1.5] equiv. | −1.3 [−3.1, +0.15] inconcl. |
| mnist16 (784‑16‑10) | 0.390 [0.377, 0.402] | 0.633 [0.625, 0.642] | 0.641 [0.633, 0.650] | 0.285 [0.273, 0.297] | **−24.3 pp [−25.9, −22.9]** worse | −25.1 [−26.3, −23.8] | +10.6 [+9.0, +12.0] |

Verdicts follow the preregistered rule. Six tasks were tested and no multiplicity correction was applied. The large effects would survive one.

## Updates-to-criterion, efficiency and stability
- **logic663.** Peaked reached 0.95 joint accuracy on 20/20 seeds, with a median of 3.07×10³ hidden writes and 1.46×10⁴ total writes to criterion. Random and open reached it on 0/20 seeds. Det reached it on 20/20 with about the same write count (log10 ratio peaked − det −0.03 [−0.09, +0.02]). Over 200 epochs the total writes were 2.3×10⁴ for peaked, 1.6×10⁵ for random and 5.9×10⁵ for open. Peaked learned while applying 7× and 26× fewer writes.
- **digits** (criterion 0.85). Peaked reached it on 20/20, random 0/20, open 0/20, det 20/20. Det got there with fewer writes: hidden writes to criterion were 10^0.55 ≈ 3.6× higher for peaked than det, CI [3.0×, 4.2×]. Total writes were 5.2×10⁸ (peaked), 5.9×10⁸ (random), 3.0×10⁹ (open) and 4.1×10⁸ (det).
- **cancer.** All arms reached 0.90. Peaked needed about 1.5 orders of magnitude fewer writes than open to reach it (log10 diff −1.54 [−1.69, −1.40]), about the same as random (−0.07 [−0.15, +0.02]), and slightly more than det (+0.07 [+0.02, +0.11]).
- **xor2d.** Under the repo's schedule, every arm peaks early and then degrades (see plots/learning_curves.png). The mean peak curve accuracy was 0.929 for peaked, 0.923 for det, 0.813 for random and 0.637 for open, against final values of 0.675, 0.674, 0.503 and 0.500. Peaked crossed 0.85 on 20/20 seeds and random on 4/20. Where both crossed, peaked needed fewer total writes (log10 −0.36 [−0.51, −0.13], n=4). No arm stays above 0.85, so the preregistered failure rate (final accuracy below criterion) is 100% in every arm.
- **symmetry.** This is a degenerate split: about 80 samples with roughly 20% positives. All arms finish near the majority rate (~0.79), and the criterion of 0.90 was reached transiently by peaked on only 3/20 seeds, by det and open on 1/20 each, and by random on none.
- **Stability.** SD of the last 10 curve points, peaked − random: logic663 −0.042 [−0.046, −0.037] and digits −0.018 [−0.021, −0.015], so peaked was more stable on both. On xor2d it was +0.021 [+0.014, +0.028], less stable, because peaked keeps oscillating while random sits at chance. The oscillation index (share of gross writes cancelled) is in summary.csv. It is 0.70–0.96 in every arm, so most ±1 writes are undone.
- **Failures** (final accuracy below criterion): logic663 peaked 0/20, random 20/20, open 20/20, det 0/20. digits peaked 0/20, random 20/20, open 20/20, det 0/20. cancer peaked 0/20, random 2/20, open 0/20, det 1/20. xor2d, symmetry and mnist16: 20/20 in every arm.

## Rate-matching quality (results/rate_matching.csv, plots/rate_matching.png)
- **Random gate.** The mean absolute per-epoch error between the realised open rate and the peaked target, among eligible events, was 0.001–0.009 for the hidden gate and 0.009–0.048 for the output gate on digits, xor2d, mnist16 and cancer. It was larger on the small tasks: symmetry 0.033/0.091, logic663 0.014/0.022.
- **Run-total open rate, random/peaked.** 0.97–1.03 on digits, xor2d, mnist16, cancer and symmetry. On **logic663 it is 0.57 (hidden) and 0.61 (output)** even though the per-epoch error is small. Once the peaked arm has learned, it has few eligible events, while the random arm keeps many eligible events during epochs whose matched rate is low. The match is exact per epoch but not in run totals. The random arm still applied *more* writes in total (1.6×10⁵ vs 2.3×10⁴), so peaked's advantage there does not come from applying fewer updates.
- **Det window.** This match is coarser because |x| is an integer and θ lags one epoch. The run-total hidden rate ratio was 0.73 on mnist16, 0.85 on digits and 0.91–1.08 elsewhere, so det-vs-peaked comparisons are only approximately rate-matched.

## Interpretation
- On the tasks where SENA learns well with the repo settings (AiOiXi logic and digits), and on xor2d's early peak, the peaked gate clearly beats an input-independent gate with the same per-epoch update rate, and beats always-open, by 16–49 pp. Choosing *which* updates to make, based on |pre-activation| near threshold, matters, not only how many.
- The deterministic |x| ≤ θ window matched or slightly beat the peaked gate: equivalent on logic663, +1.5 pp on digits with about 3.6× fewer hidden writes to criterion, and +0.8 pp on cancer. On these tasks the benefit comes from **near-threshold selectivity, not from the randomness of r**. A hard window is cheaper in hardware than an RNG comparison. This echoes our earlier coincidence result, where the hard window won.
- On cancer and symmetry the gate makes no measurable accuracy difference. On cancer it does cut the writes to criterion by about 30× against always-open.
- On mnist16 (784‑16‑10) the peaked gate is clearly harmful (−24 pp against random) and det is worse still. This configuration is not one the repo trains with StochasticNet (its MNIST results use other scripts and settings), so treat it as a regime where near-threshold gating fails, not as evidence about the repo's MNIST results.

## Deviations and caveats
1. **papilio_calibration_C1 has no training task.** It is an inference timing slice. I used its 784‑16‑10 shape with StochasticNet on the repo's MNIST file instead. That training configuration is my choice and is not validated by the repo.
2. logic663 uses the Python golden twin, not the RTL. The epoch ordering default_rng(ep) is the repo's, so it is the same for all seeds. Seeds vary the initialisation and stochastic draws. The repo stops at joint ≥ 0.95, but I ran a fixed 200 epochs and evaluated every 5 epochs with T=16 early exit (the repo evaluates every 10). Final evaluation used T=32 with early exit.
3. Learning curves use T=32 votes. Final accuracy uses the SPECS T (128/256/128/128, mnist16 64). The curve is on the held-out split, which also defines updates-to-criterion. No hyperparameters were tuned, so no selection used the test data. The thresholds were set after looking at the repo's published curves and the smoke run, which is disclosed in PREREGISTRATION.md.
4. Repo behaviour that appears in all arms: the N recalibration every 4 epochs (fit's recal_every=4) causes the sawtooth in the curves, and xor2d and mnist16 accuracy decays over training.
5. "Applied writes" counts ±1 weight-element writes before clipping. It is a proxy for energy, not a measurement.
6. Additional sklearn installed in venv (not in system Python). See package_versions.txt (Python 3.13.5, numpy 2.5.5, scikit-learn 1.10.0, matplotlib 3.11.2).

## Files
- src/: gated_core.py, tasks.py, run_sweep.py, analyze.py, peek.py, peak_check.py, make_zip.py
- tests/test_fidelity.py
- config.json, PREREGISTRATION.md, package_versions.txt, sweep.log
- results/per_seed.csv, summary.csv, contrasts.csv, rate_matching.csv, raw/*.json
- plots/learning_curves.png, accuracy_vs_applied_updates.png, paired_final_accuracy_forest.png, rate_matching.png

# Squared-input neuron: resource-efficient online tracking of drifting low-rank quadratic interactions

Reproducibility artifact for the manuscript *"Resource-Efficient Online Tracking of Drifting Low-Rank Quadratic Interactions with Dual-Normalised Squared-Input Neurons"* by Himanshu S. Mazumdar (R&D Centre, Dharmsinh Desai University, Nadiad, Gujarat, India; ORCID 0000-0001-7561-8348).

The work revisits a squared-input neuron that the author sketched in 1995 presentation slides (unpublished), written here as
`y = c + v·x + Σ_j a_j (w_j·x)^2`, and studies cheap per-sample (NLMS) adaptation when the target's low-rank quadratic interaction drifts. The published 1995 paper ([Mazumdar, *Microprocessors and Microsystems* 19(4):231–234, 1995](https://doi.org/10.1016/0141-9331(95)91862-X)) is cited for the hardware lineage only; its documented learning mechanism is simplified back-propagation with random-threshold logic.

Main finding: when low-rank quadratic interactions rotate, squared NLMS with decoupled coefficient and projection step sizes (the dual-normalised update) matches truncated RLS's error on the tested streams at two orders of magnitude less arithmetic. The shared-denominator control (Exp08) shows that this rotation gain comes from decoupling the two step sizes; the separate denominator adds a modest 0.02–0.04 nRMSE improvement under eigenvalue sign reversal. Rank-8 sign change is a weak spot.

## Contents

| Folder | What it holds |
|---|---|
| `experiments/01_stochastic_coincidence` | Peaked stochastic firing rule as a coincidence detector (negative result; hard window wins) |
| `experiments/02_offline_squared_neuron` | Offline rank sweep vs linear/full/rank-truncated quadratic ridge and ReLU MLP |
| `experiments/03_online_adaptation` | First online drift study (rotation, abrupt, eigenvalue drift) |
| `experiments/04_fresh_seeds_two_rate` | Fresh-seed confirmation, full-quadratic NLMS, small windows, two-rate and frozen-projection models, rank-8 outlier diagnosis |
| `experiments/05_dualnorm_preregistered` | Preregistered (hash-locked) confirmation of dual-normalised squared NLMS |
| `experiments/06_dualnorm_2k_preregistered` | Preregistered confirmation of the 2k-wide dual-normalised model and a re-seeding fix (negative) |
| `experiments/07_sena_learning_gate` | Ablation of the SENA peaked reverse learning gate vs open, rate-matched random and window gates |
| `experiments/08_shared_denominator_control` | Preregistered (hash-locked) control: separate step sizes with one shared denominator vs dual normalisation; rotation equivalent 6/6, separate denominator helps under sign change 4/7 |
| `experiments/09_frozen_config_generalisation` | Preregistered (hash-locked) frozen-configuration test on synthetic streams: one configuration per method and rank, 6 drift regimes incl. unannounced switching × 4 input types (iid, correlated, AR(1), both) × ranks 2/4/8; width r fails G1–G3, width 2r passes G1 (non-inferior to full-quadratic NLMS in 63–64/72 cells) |
| `experiments/10_real_stream_pilot` | Real chronological stream pilot (author-supplied, reproduced): next-hour PM2.5 at 12 Beijing stations, causal features, chronological fit/development/test years, step sizes frozen after the development year; script, outputs and re-run (no raw data) |
| `hardware/papilio_squared_nlms` | Bit-exact fixed-point Python model, Verilog cores, Icarus testbenches, ISE 14.7 build scripts and implementation reports (`ise_results/`) for Papilio Pro (Spartan-6 LX9), UART host script |
| `manuscript` | LaTeX source, bibliography, figures, compiled PDF and DOCX |

Each experiment folder has its own `REPORT.md`, source, `config.json`, `package_versions.txt`, summary/per-seed CSVs, plots and a `*_results_to_share.zip`. Large raw per-run outputs and virtual environments are omitted; every experiment regenerates them from its scripts and seeds.

## Status

- Exp02–Exp09 use synthetic data. Exp10 is a real-data pilot (next-hour PM2.5 forecasting, UCI Beijing Multi-Site Air Quality, 12 stations; not preregistered): width-4 dual NLMS 0.7% lower RMSE than linear NLMS with step sizes frozen after a development year. It does not identify interaction rank or drift mechanism; the raw data are not redistributed.
- Exp09 verdict counts: see `experiments/09_frozen_config_generalisation/ADDENDUM_v4_verdict_counts.md` (the W/T/L "tied" column lumps equivalent and inconclusive cells).
- FPGA cores: **ISE-implemented and board-verified bit-exact (four cores: sq, dual, fq, shared_sep).** Xilinx ISE 14.7 on the XC6SLX9; all four cores meet 32 MHz (reports in `hardware/papilio_squared_nlms/ise_results/`). On-board UART replay on a Papilio Pro (30 Dec 2026): 24/24 runs BIT-EXACT PASS (4 cores × 2 streams × 3 repeats), board cycle counts 1,014 / 1,053 / 4,190 / 1,030 per update, equal to simulation (`hardware/papilio_squared_nlms/board_results/`).
- Power: no calibrated measurement. An uncalibrated inline USB meter with 10 mA display resolution showed 0.00 A idle and during full-duty loops; this is an observation only, not a calibrated bound. Per-core power and energy figures are vectorless XPower estimates.
- Operation counts are analytic estimates, not hardware measurements.

## Related

Hardware lineage (unpublished work): [SENA-stochastic-FPGA-learning](https://github.com/hsmazumdar/SENA-stochastic-FPGA-learning) (UART modules and Papilio constraints reused under its MIT licence; see `hardware/papilio_squared_nlms/LICENSE_NOTICE.md`).

## Licence

MIT, see `LICENSE`.

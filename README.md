# Squared-input neuron: resource-efficient online tracking of drifting low-rank quadratic interactions

Reproducibility artifact for the manuscript *"Resource-Efficient Online Tracking of Drifting Low-Rank Quadratic Interactions with Dual-Normalised Squared-Input Neurons"* by Himanshu S. Mazumdar (R&D Centre, Dharmsinh Desai University, Nadiad, Gujarat, India; ORCID 0000-0001-7561-8348).

The work revisits the author's 1995 squared-input neuron ([Mazumdar, *Microprocessors and Microsystems* 19(4):231–234, 1995](https://doi.org/10.1016/0141-9331(95)91862-X)) as
`y = c + v·x + Σ_j a_j (w_j·x)^2` and studies cheap per-sample (NLMS) adaptation when the target's low-rank quadratic interaction drifts.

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
| `hardware/papilio_squared_nlms` | Bit-exact fixed-point Python model, Verilog cores, Icarus testbenches, ISE 14.7 build scripts for Papilio Pro (Spartan-6 LX9), UART host script |
| `manuscript` | LaTeX source, bibliography, figures, compiled PDF and DOCX |

Each experiment folder has its own `REPORT.md`, source, `config.json`, `package_versions.txt`, summary/per-seed CSVs, plots and a `*_results_to_share.zip`. Large raw per-run outputs and virtual environments are omitted; every experiment regenerates them from its scripts and seeds.

## Status

- All results are on synthetic data.
- FPGA cores are verified bit-exact in simulation only (1,014 / 1,053 / 4,190 cycles per update). Resource figures are Yosys estimates; ISE 14.7 place-and-route, timing and board power measurements are pending.
- Operation counts are analytic estimates, not hardware measurements.

## Related

Hardware lineage: [SENA-stochastic-FPGA-learning](https://github.com/hsmazumdar/SENA-stochastic-FPGA-learning) (UART modules and Papilio constraints reused under its MIT licence; see `hardware/papilio_squared_nlms/LICENSE_NOTICE.md`).

## Licence

MIT, see `LICENSE`.

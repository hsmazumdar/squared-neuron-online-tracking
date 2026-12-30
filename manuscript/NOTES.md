# Manuscript Notes & Open Items

## Title Options
1. **Selected in `main.tex`:** *Resource-Efficient Online Tracking of Drifting Low-Rank Quadratic Interactions with Dual-Normalised Squared-Input Neurons*
2. **Alternative A (shorter, hardware-forward):** *Dual-Normalised Squared-Input Neurons for Low-Cost Online Tracking of Drifting Quadratic Interactions*
3. **Alternative B (signal-processing angle):** *Factorised Squared-Input Adaptive Filters: Online Tracking of Rotating Low-Rank Quadratic Forms*

## Candidate Target Journals
1. **Neurocomputing** (Elsevier) — Strong fit for pragmatic neural architectures, controlled negative/positive ablation studies, and embedded/FPGA-oriented online learning.
2. **Neural Computing and Applications** (Springer) — Welcomes compact neural architectures paired with fixed-point/FPGA hardware evaluation and transparent limitations.
3. **IEEE Transactions on Neural Networks and Learning Systems (TNNLS)** — High-impact target if real-world streaming benchmarks and full on-board FPGA synthesis/power measurements are completed prior to submission.
4. **Neural Networks** (Elsevier) — Suitable if expanded with theoretical convergence/stability analysis of dual-normalised squared NLMS around $a_j = 0$.

## Remaining Open `\todo{}` Items in `main.tex` (3)
1. **Section 1 (Introduction):** Add archival citation, date, or venue details for the author's 1995 squared-input neuron presentation (slide 1).
2. **Section 5.6 (FPGA Simulation, Table 4):** Replace Yosys 0.52 pre-route estimates with Xilinx ISE 14.7 post-map/par resource utilisation (Slice LUTs, Slice Registers, DSP48A1, RAMB16/RAMB8), post-route $f_{\max}$ and $31.25\,$ns timing closure on XC6SLX9, on-board bit-exact UART verification results, and measured idle vs.\ active loop power/energy per update on Papilio Pro.
3. **Data and Code Availability:** Insert the public GitHub / Zenodo repository URL and archival DOI once the experiment packages (Exp01–Exp06, SENA gate, Papilio Pro) are published.

*(Resolved since Draft 1: Exp06 preregistered confirmation of `dual_k2x` and full-grid negative result for stalled-unit re-seeding are now integrated in Section 5.5, Table 3, Figure 7, Abstract, Contributions, Discussion, and Conclusion.)*

## Bibliographic / Verification Notes
- All 13 entries in `refs.bib` were verified via web search (titles, authors, venues, years, DOIs/pages) or directly from the author's repository (`mazumdar2026sena`, commit `dae8933`).
- `fan2018new` (*Int. J. Numer. Meth. Biomed. Eng.*, 2018, DOI `10.1002/cnm.2920`): volume/issue/article number omitted because only year and DOI were confirmed in search excerpts; add `volume={34}, number={2}, pages={e2920}` after checking the publisher PDF if required by the target journal style.
- **Author's Exp01 follow-up (not in archive files):** Per author notes, a separate fresh-seed follow-up of Exp01 at matched $5\%$ false-alarm rate also favoured `hard_window` over the peaked stochastic rule. Because that follow-up run is not present in `/workspace/snn_exp`, it is deliberately excluded from the manuscript's Results/Appendix and noted only here.

## Suggested Pre-Submission Enhancements
- Add at least one non-synthetic or correlated-input streaming benchmark (e.g., sensor-array calibration or nonlinear channel equalisation) to address the synthetic isotropic-Gaussian limitation in Section 6.
- When targeting a specific journal's LaTeX class (`elsarticle`, `IEEEtran`, or `sn-jnl`), adapt table widths and bibliography style accordingly.

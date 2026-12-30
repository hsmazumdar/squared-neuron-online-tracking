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

## Open items after v2 (30 Dec 2026)
1. **Board results:** integrated (18/18 bit-exact, board cycles = model). **Measured power is still pending.** When the USB-meter readings are in, replace the bracketed "[… power: measurement pending]" note in Table 5 and the last sentence of the Section 5.7 "On-board verification" paragraph, and update the abstract's "power figures are vendor estimates".
2. **Exp08:** integrated in Section 5.6 (Table 4). Rank-8 sign change is now stated as a weak spot.
2a. The abstract is about 350 words; trim it if the target journal caps abstracts at 250 words.
3. The real-data streaming benchmark (review point 6) is not done; it is listed as a limitation.
4. The 1995 presentation slides are cited as unpublished; add an archival reference if one exists.

Build: run `pdflatex/bibtex` (see `/workspace/snn_rev2/build_pdf.sh`), then `python3 build_docx.py && python3 postfix_docx.py main.docx && python3 verify_docx.py`. The DOCX takes all numbers from `main.aux`, so always build the PDF first.

## Bibliographic / Verification Notes
- All 13 entries in `refs.bib` were verified via web search (titles, authors, venues, years, DOIs/pages) or directly from the author's repository (`mazumdar2026sena`, commit `dae8933`).
- `fan2018new` (*Int. J. Numer. Meth. Biomed. Eng.*, 2018, DOI `10.1002/cnm.2920`): volume/issue/article number omitted because only year and DOI were confirmed in search excerpts; add `volume={34}, number={2}, pages={e2920}` after checking the publisher PDF if required by the target journal style.
- **Author's Exp01 follow-up (not in archive files):** Per author notes, a separate fresh-seed follow-up of Exp01 at matched $5\%$ false-alarm rate also favoured `hard_window` over the peaked stochastic rule. Because that follow-up run is not present in `/workspace/snn_exp`, it is deliberately excluded from the manuscript's Results/Appendix and noted only here.

## Suggested Pre-Submission Enhancements
- Add at least one non-synthetic or correlated-input streaming benchmark (e.g., sensor-array calibration or nonlinear channel equalisation) to address the synthetic isotropic-Gaussian limitation in Section 6.
- When targeting a specific journal's LaTeX class (`elsarticle`, `IEEEtran`, or `sn-jnl`), adapt table widths and bibliography style accordingly.

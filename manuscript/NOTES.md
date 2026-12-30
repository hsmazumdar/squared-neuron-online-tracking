# Manuscript Notes & Open Items

## Title
**Selected in `main.tex` (v3, 30 Dec 2026):** *Resource-Efficient Online Tracking of Low-Rank Quadratic Interactions with Blockwise Squared NLMS* (second review's suggestion). Earlier v2 title: *Resource-Efficient Online Tracking of Drifting Low-Rank Quadratic Interactions with Dual-Normalised Squared-Input Neurons*.

Naming: "blockwise squared NLMS" = family (separate step sizes for (c, v, a) and W); "dual-normalised" = separate step sizes and separate denominators; "shared-denominator" (`shared_sep`) = separate step sizes, joint denominator.

## Candidate Target Journals
1. **Neurocomputing** (Elsevier) — Strong fit for pragmatic neural architectures, controlled negative/positive ablation studies, and embedded/FPGA-oriented online learning.
2. **Neural Computing and Applications** (Springer) — Welcomes compact neural architectures paired with fixed-point/FPGA hardware evaluation and transparent limitations.
3. **IEEE Transactions on Neural Networks and Learning Systems (TNNLS)** — High-impact target if real-world streaming benchmarks and full on-board FPGA synthesis/power measurements are completed prior to submission.
4. **Neural Networks** (Elsevier) — Suitable if expanded with theoretical convergence/stability analysis of dual-normalised squared NLMS around $a_j = 0$.

## Open items after v3 final (30 Dec 2026, IST)
1. **Placeholders:** none. The shared_sep row (Table 5) and Exp09 (Section 5.7, Table 4) are filled from the board results and the locked Exp09 analysis.
2. **Power:** no calibrated measurement. The manuscript and READMEs report the USB-meter 0.00 A reading as an observation only; per-core power and energy are vectorless XPower estimates. The loop log is `hardware/papilio_squared_nlms/board_results/power_bound/loop.txt` (GitHub and SSD repo copy).
3. Abstract is 247 words (limit 250; `python3 abs_wc.py`).
4. Real-data chronological benchmark not done; Exp09 is a synthetic robustness test and is labelled so. Width r does not generalise with a frozen configuration; width 2r does on G1.
5. The 1995 presentation slides are cited as unpublished; add an archival reference if one exists.
6. In LibreOffice's PDF export of the DOCX, a few pre-existing inline relation symbols (6 places, unchanged since the first v3 build) show as "¿"; check in Word before submission.

Build: run `pdflatex/bibtex` (see `/workspace/snn_rev2/build_pdf.sh`), then `python3 build_docx.py && python3 postfix_docx.py main.docx && python3 verify_docx.py`. The DOCX takes all numbers from `main.aux`, so always build the PDF first. v3 additions in `build_docx.py` (Word only, no content change): supplement headings numbered S1, S2; the cost-table group header row is folded into each column header; `align` alignment marks are dropped so LibreOffice renders `=` correctly. Rendered pages for inspection: `render_v3/`.

## Bibliographic / Verification Notes
- All 13 entries in `refs.bib` were verified via web search (titles, authors, venues, years, DOIs/pages) or directly from the author's repository (`mazumdar2026sena`, commit `dae8933`).
- `fan2018new` (*Int. J. Numer. Meth. Biomed. Eng.*, 2018, DOI `10.1002/cnm.2920`): volume/issue/article number omitted because only year and DOI were confirmed in search excerpts; add `volume={34}, number={2}, pages={e2920}` after checking the publisher PDF if required by the target journal style.
- **Author's Exp01 follow-up (not in archive files):** a separate fresh-seed follow-up of Exp01 at matched 5% false-alarm rate also favoured `hard_window`. From v3 the supplement mentions it in one sentence, says it is not archived, and reports no numbers; the comparative claim itself is limited to the archived operating points.

## Suggested Pre-Submission Enhancements
- Add at least one non-synthetic or correlated-input streaming benchmark (e.g., sensor-array calibration or nonlinear channel equalisation) to address the synthetic isotropic-Gaussian limitation in Section 6.
- When targeting a specific journal's LaTeX class (`elsarticle`, `IEEEtran`, or `sn-jnl`), adapt table widths and bibliography style accordingly.

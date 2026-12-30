# Manuscript Notes & Open Items

## Title
**Selected in `main.tex` (v3 and v4, 30 Dec 2026):** *Resource-Efficient Online Tracking of Low-Rank Quadratic Interactions with Blockwise Squared NLMS* (second review's suggestion). Earlier v2 title: *Resource-Efficient Online Tracking of Drifting Low-Rank Quadratic Interactions with Dual-Normalised Squared-Input Neurons*.

Naming: "blockwise squared NLMS" = family (separate step sizes for (c, v, a) and W); "dual-normalised" = separate step sizes and separate denominators; "shared-denominator" (`shared_sep`) = separate step sizes, joint denominator.

## Candidate Target Journals
1. **Neurocomputing** (Elsevier) — Strong fit for pragmatic neural architectures, controlled negative/positive ablation studies, and embedded/FPGA-oriented online learning.
2. **Neural Computing and Applications** (Springer) — Welcomes compact neural architectures paired with fixed-point/FPGA hardware evaluation and transparent limitations.
3. **IEEE Transactions on Neural Networks and Learning Systems (TNNLS)** — High-impact target if real-world streaming benchmarks and full on-board FPGA synthesis/power measurements are completed prior to submission.
4. **Neural Networks** (Elsevier) — Suitable if expanded with theoretical convergence/stability analysis of dual-normalised squared NLMS around $a_j = 0$.

## v5 (30 Dec 2026, IST)
Final review of v4 (8.5/10 research, 9/10 readiness): width claim qualified to the tested synthetic streams; 6/6 and 9/9 attributed to Exp05; abstract 249 words; no new experiments (reviewer: stop adding experiments to this version). See CHANGES_v5.md. Items below still apply.

## Open items after v4 (30 Dec 2026, IST)
1. **Third review applied** (see CHANGES_v4.md): Table 4 shows better / equivalent / inconclusive / worse plus the preregistered non-inferiority count; Exp10 real-stream pilot (Section 5.8) added and reproduced from the official UCI data; Exp06 abstract sentence fixed; FPGA scope and LUT caveat stated.
2. **Power:** no calibrated measurement (unchanged). USB-meter 0.00 A is an observation only; power and energy are vectorless XPower estimates.
3. Abstract is 249 words in v5 (limit 250; python3 abs_wc.py).
4. **Real data:** only the Exp10 PM2.5 pilot (one public dataset, 12 correlated stations, no CIs, not preregistered). Gain is modest (0.7% vs linear NLMS); it does not identify interaction rank or drift. A preregistered real sensor stream (for example the overhead-conductor data) would be the next step.
5. The 1995 presentation slides are cited as unpublished; add an archival reference if one exists.
6. LibreOffice "¿" fixed (7 formulas starting with a bare relation); check the Word rendering of equations once more in Word before submission.
7. Exp01 matched-5% follow-up numbers still not archived (supplement mentions it without numbers).
8. Target journal still to be chosen (abstract limit and LaTeX class).

Build: run `pdflatex/bibtex` (see `/workspace/snn_rev2/build_pdf.sh`), then `python3 build_docx.py && python3 postfix_docx.py main.docx && python3 verify_docx.py`. The DOCX takes all numbers from `main.aux`, so always build the PDF first. v3 additions in `build_docx.py` (Word only, no content change): supplement headings numbered S1, S2; the cost-table group header row is folded into each column header; `align` alignment marks are dropped so LibreOffice renders `=` correctly. Rendered pages for inspection: `render_v3/`; v4 LibreOffice render of the DOCX: `render_v4/`. v4 adds one Word-only rule in build_docx.py: a leading relation sign in an inline formula is moved out of the formula.

## Bibliographic / Verification Notes
- All 13 entries in `refs.bib` were verified via web search (titles, authors, venues, years, DOIs/pages) or directly from the author's repository (`mazumdar2026sena`, commit `dae8933`).
- `fan2018new` (*Int. J. Numer. Meth. Biomed. Eng.*, 2018, DOI `10.1002/cnm.2920`): volume/issue/article number omitted because only year and DOI were confirmed in search excerpts; add `volume={34}, number={2}, pages={e2920}` after checking the publisher PDF if required by the target journal style.
- **Author's Exp01 follow-up (not in archive files):** a separate fresh-seed follow-up of Exp01 at matched 5% false-alarm rate also favoured `hard_window`. From v3 the supplement mentions it in one sentence, says it is not archived, and reports no numbers; the comparative claim itself is limited to the archived operating points.

## Suggested Pre-Submission Enhancements
- (Partly done in v4: Exp09 correlated inputs, Exp10 PM2.5 pilot.) Add a preregistered real sensor benchmark (e.g., sensor-array calibration or nonlinear channel equalisation) to address the synthetic isotropic-Gaussian limitation in Section 6.
- When targeting a specific journal's LaTeX class (`elsarticle`, `IEEEtran`, or `sn-jnl`), adapt table widths and bibliography style accordingly.

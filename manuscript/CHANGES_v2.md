# Changes in manuscript v2 (30 Dec 2026): point-by-point response to the review

Files: `main.tex` (source; the starting file is kept as `main_v1_pre_review.tex`), `main.pdf` (pdflatex + BibTeX), `main.docx` (pandoc from the same `main.tex`, using the label numbers in `main.aux`), `CLAIMS_EVIDENCE.md/.docx`.

## 1. Reconcile the FPGA evidence
* The ISE 14.7 reports exist (GitHub commit 1aa9d62, `hardware/papilio_squared_nlms/ise_results/{sq,dual,fq}_wd24/`). Every utilisation, timing and XPower number in the paper was re-read from the `.mrp`, `.twr`, `.pwr` files and matches: ISE 14.7 P.20131013, XC6SLX9-2TQG144, 31.25 ns met by all three cores, timing score 0. sq 1,485/660/465/6/2, 21.742 ns, slack 9.508 ns, 30.25 mW; dual 1,564/660/481/6/2, 21.274 ns, 9.976 ns, 30.98 mW; fq 1,733/664/562/6/2, 21.291 ns, 9.959 ns, 32.81 mW.
* The paper now links the report folder. The hardware README is rewritten: status is "ISE-implemented, simulation-verified, board replay pending", with an ISE table linked to `ise_results/` and a `board_results/` section. The Yosys numbers are kept only as superseded pre-ISE estimates.
* No SENA Papilio numbers are attributed to these cores. All SENA material is now in the supplementary appendix only (see "SENA" below).
* The verified cycle claim is carried forward: 1,053 vs 4,190 simulated cycles per predict-and-update (about one quarter) for the tested 16-input, rank-2 design.

## 2. Repair the Word export
* The DOCX is built from the final `main.tex` by `build_docx.py`. It takes every figure, table, equation, section and appendix number from `main.aux`, so the numbers match the PDF. `\ref`/`\eqref` are resolved, `\resizebox` wrappers are dropped for pandoc only, citations are rendered with IEEE numeric CSL, and a post-pass makes the tables full-width.
* The source tables no longer use `multirow`, `multicolumn` or `addlinespace`; table notes are ordinary paragraphs.
* Verification (python-docx): 4 native Word tables (Tables 1–4), 892 OMML math objects (16 display equations, numbered (1)–(9)), 9 figures, and 0 occurrences of `[tab:`, `[eq:`, `[fig:`, `[sec:`, `[app:`, `\`, `TODO`, `??`. Both the DOCX (via LibreOffice) and the PDF were rendered to images and inspected.
* The two red TODOs are gone. The only placeholders left are two plain bracketed notes: board results (Section 5.7) and Exp08 (Section 5.6).

## 3. Abstract and conclusion match the statistical decisions
* The abstract and conclusion open with the one-sentence result: when low-rank quadratic interactions rotate, dual-normalised squared NLMS can match a stronger tracker's error on the tested streams while using substantially less arithmetic.
* Exp05: non-inferior to full-quadratic NLMS in 9/9 noisy rotation and sign-change conditions, with lower error in 8/9. **Data note:** the CI is entirely below zero in 8/9 but beyond the 0.01 margin in only 7/9 (eigdrift rank 4: −0.0151 [−0.0237, −0.0055]). Section 5.3 states both.
* Stated separately: equivalent to truncated RLS in all 6 noisy rotation conditions (123–341× fewer ops).
* Exp06: width 2r met non-inferiority on noisy mixed drift at ranks 4 and 8, while the overall C1 criterion failed (2/4). The rank-8 cost reversal is in the abstract, contributions and conclusion (1,304 vs 1,053 ops).
* "Stalls permanently" is replaced by "did not recover within the observed stream" (text and Figure 4 caption).
* Section 4.4 describes both experiments as "hash-locked before evaluation" and links both `PREREGISTRATION.md` files.

## 4. Novelty against adaptive Volterra filtering
* A new related-work paragraph covers parallel-cascade and decomposable Volterra LMS [Panicker et al. 1998; Liu et al. 2024], the Mathews–Sicuranza book, tensor and PARAFAC Volterra models [Favier et al. 2012; Batselier et al. 2017; Auer et al. 2021], and block or separately normalised adaptation [Paleologu et al. 2017, 2018 (NLMS for bilinear forms); Duttweiler 2000 (PNLMS); Azpicueta-Ruiz et al. 2011]. All DOIs were checked on Crossref.
* It states precisely what differs: the signed, symmetric rank-one factorisation; one denominator for (c, v, a) and another for W; and testing under rotation and sign reversal.
* A shared-denominator, separate-step-size control (Exp08) is defined in a new Section 5.6, with a bracketed placeholder for its results.
* Historical attribution: the squared-input formulation is attributed to the author's 1995 presentation slides (unpublished). The published 1995 paper (Microprocessors and Microsystems 19(4):231–234, doi 10.1016/0141-9331(95)91862-X) is cited only for the hardware lineage, and its documented mechanism is described as simplified back-propagation with random-threshold logic.

## 5. Sign-change explanation and cost accounting
* The mechanism is now presented as "consistent with the observed trajectories", with the note that a_j is not in general an eigenvalue because the w_j need not stay orthogonal.
* New Figure 7 and text: one Exp05 stream (eigdrift, rank 4, noise 0.1, seed 300) is re-run with the Exp05 code and tuning-selected step sizes. Joint normalisation: coefficient step 0.006; a_j barely moves (0.94→0.93); effective strength a_j‖w_j‖² decays through ‖w_j‖²; alignment is lost (|cos| 0.13, largest principal angle 82° at t = 6,000); and the w_j become non-orthogonal (pairwise |cos| up to 0.92). Dual normalisation: coefficient step 0.019; a_j crosses zero between t = 5,000 and 6,000; w_j stays aligned (|cos| ≥ 0.999, angle ≤ 3.1°). Scripts and data are in `mechanism/`.
* "Gradients of the squared loss" is corrected to "derivatives of the prediction", and the loss gradient is stated as −e_t times these.
* The cost table (Table 4) now has separate columns for analytic ops, simulated cycles, ISE vendor estimates (utilisation, fmax/slack, XPower), and board measurement (pending).
* Warm start: a new paragraph in Section 3.4 and the limitations account for the shared 2,000-sample warm start: about 1.2–1.3×10⁸ ops once, about 1,400 RLS samples, or 7.5–7.9k ops/sample amortised over 16,000 samples. It must run off-device or be budgeted for, and it does not change the relative comparisons.

## 6. Additional results (outside this revision's scope)
* Board UART replay: done in the integration pass below (18/18 bit-exact). The width-2r result is labelled software-only.
* Real-stream benchmark: not done. It is still listed as a limitation.

## SENA (author instruction, 30 Dec 2026)
SENA is unpublished. All SENA material (the gate ablation, its numbers and the repository) is now only in Supplementary Appendix A, which also contains Exp01. The main text has one neutral pointer to the supplement. The SENA repository is cited only there, as unpublished work. The bibliography entry is marked "Unpublished work" and the data-availability statement no longer mentions SENA.


## Integration pass (30 Dec 2026): board results and Exp08
The source before this pass is kept as `main_v2_pre_integration.tex`, with `.pdf` and `.docx` beside it. The PDF and DOCX were rebuilt from the same final `main.tex`. Inserting the Exp08 table renumbers the tables: Exp08 is now **Table 4** and the FPGA cost table is now **Table 5**.

### Board results (Section 5.7, Table 5)
* The Section 5.7 placeholder is replaced by an "On-board verification" paragraph. Papilio Pro, 30 Dec 2026, bitstreams loaded to SRAM with `papilio-prog`, UART over FT2232 channel B. 3 cores × 2 streams (rotate_fast and eigdrift, seed 200, 2,048 samples) × 3 repeats gave **18/18 BIT-EXACT PASS**: 0 prediction mismatches and 0 final-state mismatches (51 state words for sq and dual, 153 for fq). Board cycles per update were 1,014 / 1,053 / 4,190, equal to the model (31.69 / 32.91 / 130.94 µs at 32 MHz). Board nRMSE was sq 0.0649 / 0.1376, dual 0.0627 / 0.0546 and fq 0.1079 / 0.0797, identical to simulation and across repeats. Host UART time was ≈16 ms per sample (≈62 samples/s), which is link overhead. All of this was re-read from `board_results/SUMMARY.md` and the 18 JSON files (commit 7904870).
* The board column of Table 5 now reads "1,014 / 1,053 / 4,190 cycles; 6/6 bit-exact". The table note ends with "[cycles and bit-exactness measured; power: measurement pending]". Power and energy remain XPower estimates.
* The contributions bullet, Discussion item 8, conclusion, abstract and data-availability statement now say the cores are board-verified, and that physical power has not been measured.

### Exp08 shared-denominator control (Section 5.6, new Table 4)
* The placeholder is replaced by the full section. It defines `shared_sep` (separate μ_a and μ_w, one shared denominator G, the same as sq's; it differs from dual only in the c, v, a denominator) and covers the design (56-point grid, the 6 Exp05/06 tuning seeds, 24 fresh eval seeds 800–823, hash-locked) and the results:
  * H2 PASS 6/6 (|Δ| ≤ 0.0001).
  * H1 PARTIALLY SUPPORTED 4/7: dual better by 0.020–0.039 at eigdrift k=r r2/r4/r8 and k=2r r4; equivalent on mixed k=2r r4/r8; worse by +0.042 at eigdrift k=2r r8, traced post hoc (labelled as such) to an unstable tuning winner. The sensitivity grid gives 3/7.
  * Gap fraction closed by shared_sep: 0.90 / 0.92 / 0.50 (0.89 at r8 on the sensitivity grid).
  * Reference rows on the fresh seeds.
* Table 4 is `exp08_table.tex`, made pandoc-friendly (no multicolumn or multirow), with a full-quadratic NLMS reference column added from `results/cell_summary.csv`. For Word, `build_docx.py` writes each Δ [CI] cell as plain text, because one equation object per cell was clipped in the narrow column.
* Exp08 is added to the hash-locked list in Section 4.4, with a link to `experiments/08_shared_denominator_control/PREREGISTRATION.md`. Its seeds are added to Section 4.3.

### Reframing
* **Abstract and conclusion:** the headline is now "squared NLMS with decoupled coefficient and projection step sizes matched truncated RLS's error under rotation at 123–341× fewer operations". The Exp08 attribution follows: decoupling accounts for all of the rotation gain, and the separate denominator adds a modest 0.020–0.039 under sign reversal at k=r (4/7). The fresh-seed rotation replication (6/6 vs RLS) is added, and rank-8 sign change is stated as a weak spot (+0.046 vs full-quadratic NLMS, +0.067 vs RLS). The Exp05 9/9 statement is kept and attributed to its own seeds.
* **Introduction:** the description of dual normalisation now includes both the separate step size and the separate denominator. There is a new Exp08 contribution bullet, the hardware bullet is now "ISE-implemented, board-verified", and the one-sentence result is updated.
* **Related work:** the closing sentence reports the Exp08 attribution.
* **Section 3.3:** a sentence notes that dual normalisation changes two things at once.
* **Section 5.2 (Exp04):** "Decoupled normalisation drives the sign-change fix" becomes "Decoupled coefficient updates drive…", with a pointer to Exp08.
* **Section 5.4 (mechanism):** the explanation now credits a larger, decoupled coefficient step and says that most of it is reachable with a separate μ_a under the shared denominator.
* **Discussion:** there is a new item, "What the second normaliser contributes", which says the name *dual-normalised* describes the update and is not a claim about the source of the gain. The rank-8 item is rewritten to reconcile Exp05 (+0.0031 vs fq, equivalent), Exp06 (0.108 vs 0.095) and Exp08 (+0.046).
* The title is unchanged; "dual-normalised" still describes the update accurately.
* SENA: unchanged. It appears only in Supplementary Appendix A, and the main text has one neutral pointer, which does not name SENA.

### Verification
* pdflatex + BibTeX: 25 pages, no undefined references and no overfull boxes.
* `verify_docx.py`: 5 native Word tables (Tables 1–5), 16 display equations numbered (1)–(9), 9 figures, and 0 occurrences of `[tab:`, `[eq:`, `[fig:`, `[sec:`, `[app:`, `\`, `TODO`, `??` and `[?]`. No placeholders remain.
* PDF pages and the LibreOffice rendering of the DOCX were inspected as images (abstract, Table 4, Section 5.6, Table 5, the board paragraph, Discussion and Conclusion).
* LibreOffice shows "¿" in place of some relation symbols inside a few equation objects, for example aligned "=" in (6)–(7) and "<" or ">" in some inline math. The character is not in `document.xml`, the pre-integration DOCX shows the same, and Word is expected to render these normally.

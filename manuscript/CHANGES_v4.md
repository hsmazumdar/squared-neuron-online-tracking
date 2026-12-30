# Changes in manuscript v4 (30 Dec 2026, IST): response to the third review

Files: `main.tex` (v3 kept as `main_v3_final.tex/.pdf/.docx`), `main.pdf` (pdflatex + BibTeX, 30 pages), `main.docx` (pandoc; 6 native tables; LibreOffice render 36 pages), `CLAIMS_EVIDENCE.md/.docx` (new "Abstract v4" section, rows T4, T4a, R1–R6, H13, H13a, Note 7). Review saved as `REVIEW3_2026-12-30.md`. New section 5.8 (Exp10); the FPGA section is now 5.9. Table numbers are unchanged (Table 4 = Exp09, Table 5 = cost evidence).

## 1. Table 4 verdict counts
- **Cause.** The v3 column "better / tied / worse" came from `analyze9.py` (line 160): `wtl = (better, equivalent + inconclusive, worse)`, i.e. "tied" lumped equivalent and inconclusive cells. The preregistered G1 non-inferiority count uses a different rule (cell CI upper < +0.01), which includes better, equivalent and those inconclusive cells whose CI stays below +0.01. Hence better + tied ≠ non-inferior (dual_k2x: 48 + 24 = 72 vs 63; dual_k1x: 17 + 20 = 37 vs 24; shared_k1x: 28 + 12 = 40 vs 33).
- **New Table 4** (from the locked `paired_vs_baselines.csv`; NI equals `verdicts.json` G1 for all four focal methods), vs full-quadratic NLMS, better / equivalent / inconclusive / worse and NI:
  - persistence, static, linear NLMS: 0/0/0/72, NI 0
  - sq_k1x 16/9/9/38, NI 33
  - shared_k1x 28/4/8/32, NI 33
  - dual_k1x 17/3/17/35, NI 24
  - shared_k2x 48/6/18/0, NI 64
  - dual_k2x 48/6/18/0, NI 63
  - rls_trunc 39/2/18/13, NI 48
- Caption defines each category and the G1 rule. Text: width r now gives the breakdown; width 2r says 48/6/18/0 and that the 9 (dual) / 8 (shared) cells that missed NI were inconclusive, so "none worse" must not be read as "all 72 passed".
- Exp09 folder: new `ADDENDUM_v4_verdict_counts.md`, `verdict_breakdown.py` and `results/verdict_breakdown.csv` (all baselines). The locked prereg, analysis script, verdicts and REPORT are unchanged; the addendum corrects REPORT.md's "never worse" phrasing.

## 2. Real-stream pilot (Exp10)
- Found as `/workspace/uploads/real_stream_nlms_pilot.zip` (attached by the author). Audited the script: inputs are available at hour t (causal); scaling uses the first year only; splits are chronological (fit to 2014-03-01, development to 2015-03-01, test to 2017-02-28); one configuration per method and width is selected on pooled development RMSE and frozen; scoring is prequential and paired (same 189,711 pairs for all methods).
- **Reproduced** from the official UCI archive (SHA-256 b04da438…c4, identical to the manifest): summary, per-station and development-grid CSVs match to 4.6e-7 absolute (on SSE).
- Review numbers confirmed: 189,711 forecasts, 12 stations, dual k=4 18.047, full-quadratic 18.364, linear 18.179, shared k=4 18.095 µg/m³; gain over linear 0.73%.
- Added: Section 5.8 (design, results incl. MAE, station counts 10/12 and 12/12, no CIs, stations not independent, shared = joint here because every method selected μ = 0.03, no rank/drift identification, FPGA not run on it), contribution bullet, discussion item 5, limitation item rewritten, conclusion and abstract. Data cited as Chen (2017) UCI dataset DOI 10.24432/C5RK5G (verified via DataCite; CC BY 4.0 on the UCI page) and Zhang et al. (2017) Proc. R. Soc. A 473:20170457 (verified via Crossref). Data and Code Availability says the raw data are not redistributed.
- Repo: `experiments/10_real_stream_pilot/` (script, archived outputs, original README, the pilot zip of 15 KB, `reproduction/` re-run outputs; no raw data).

## 3. Exp06 abstract sentence
- Verified in Exp06 REPORT C1 table: passes were mixed r4 (+0.0039 [+0.0018, +0.0060]) and mixed r8 (+0.0069 [+0.0041, +0.0096]) vs truncated RLS; eigdrift r4/r8 failed. Abstract now: "Width 2r met non-inferiority to truncated RLS on noisy mixed drift at ranks 4 and 8, but the broader four-condition criterion passed only two conditions." (reviewer's wording plus "to truncated RLS", the comparator). Conclusion uses the same wording.

## 4. FPGA scope and deployment trade-off
- Contributions, Section 5.9, discussion item 2 and conclusion state the board scope (d = 16, k = 2, r = 2) and that the width-2r results of Exp06 and Exp09 are software-only.
- Shared vs dual: 1,030 vs 1,053 cycles (23 fewer; five fewer instructions, one of them the 7-cycle reciprocal), 1,486 vs 1,564 LUTs (78 fewer), six DSP48A1 each. New caveat: all four cores share one RTL datapath; only the program ROM contents (held in block RAM; "Number used as ROM: 0" in every map report) and an algorithm-ID constant differ, so LUT differences of this size most likely reflect synthesis optimisation and packing, not a smaller datapath. The "79 LUTs dual vs sq" sentence now attributes the number to the ISE map report.
- Dual-for-sign-reversal recommendation qualified: holds at ranks 2 and 4; at rank 8 dual still beat shared but was worse than full-quadratic NLMS and truncated RLS on the fresh seeds, so the recommendation does not extend there.

## 5. Framing and abstract
- Abstract leads with: "Blockwise squared NLMS offers a favourable error–cost trade-off for tracking rotating low-rank quadratic interactions, and the model width it needs grows when the drift regime is unknown." 249 words (`python3 abs_wc.py`). The introduction's main-result paragraph and the conclusion use the same framing.

## Other fixes
- **"¿" in LibreOffice:** caused by inline formulas that start with a bare relation (`$>0.30$`, `$< -0.01$`, `$= 17k+17$`; 7 places incl. the new Table 4 caption), which have no left operand in OMML. `build_docx.py` (Word only) now moves the leading relation out of the formula; the LibreOffice render has 0 "¿". PDF unchanged by this.
- **PM2.5 subscripts in Word:** written with `\textsubscript` so Word shows PM₂.₅, NO₂ and µg/m³ without empty boxes.
- **Early float of Table 4:** placement changed to `[!htb]`; Table 4 now appears on page 18, after Section 5.7 starts (page 17), not before it.

## Abstract v4 (249 words)
Blockwise squared NLMS offers a favourable error--cost trade-off for tracking rotating low-rank quadratic interactions, and the model width it needs grows when the drift regime is unknown. The model $\hat{y} = c + v^\top x + \sum_{j} a_j (w_j^\top x)^2$ sums signed rank-one units; blockwise updates give output coefficients and projection weights separate step sizes. In hash-locked 12-seed experiments (label noise $0.1$, $d=16$), the dual-normalised variant at width $r$ was equivalent to truncated recursive least squares (RLS) within a predeclared $\pm 0.01$ nRMSE margin in $6/6$ rotation conditions at $123\text{--}341\times$ fewer estimated operations, and non-inferior to full-quadratic NLMS in $9/9$ rotation and sign-change conditions at $1.5\text{--}4.1\times$ fewer operations. On 24 fresh seeds, the shared-denominator control reproduced the rotation benefit within the predeclared equivalence margin ($6/6$); the second denominator improved nRMSE by $0.020\text{--}0.039$ in four sign-reversal conditions (hypothesis held in $4/7$). Rank-8 sign change remains a weak spot. Width $2r$ met non-inferiority to truncated RLS on noisy mixed drift at ranks $4$ and $8$, but the broader four-condition criterion passed only two conditions. With one configuration per rank frozen across six synthetic drift regimes, width $r$ was non-inferior to full-quadratic NLMS in only $24/72$ cells and width $2r$ in $63/72$. On $189{,}711$ next-hour PM\textsubscript{2.5} forecasts at 12 Beijing stations, with step sizes frozen after a development year, width-4 dual NLMS gave a modest $0.7\%$ lower RMSE than linear NLMS. On a Papilio Pro FPGA ($d=16$, $k=2$), bit-exact 24-bit cores took a board-verified $32.19$ (shared-denominator), $32.91$ (dual) and $130.94\,$µs (full-quadratic) per update at $32\,$MHz; power figures are vendor estimates.

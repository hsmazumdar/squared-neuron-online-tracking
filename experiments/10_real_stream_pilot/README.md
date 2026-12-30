# Exp10: real chronological stream pilot (next-hour PM2.5, Beijing, 12 stations)

Author-supplied pilot (`real_stream_nlms_pilot.zip`, received 30 Dec 2026). The original package README is kept as `README_original.md`; `real_stream_nlms.py`, `summary.csv`, `per_station.csv`, `development_grid.csv` and `manifest.json` are the archived outputs. This experiment was **not** preregistered or hash-locked.

## Data
Beijing Multi-Site Air Quality, UCI Machine Learning Repository (Song Chen, 2017), DOI [10.24432/C5RK5G](https://doi.org/10.24432/C5RK5G), licence CC BY 4.0. Introductory paper: S. Zhang, B. Guo, A. Dong, J. He, Z. Xu, S. X. Chen, "Cautionary tales on air-quality improvement in Beijing", *Proc. R. Soc. A* 473(2205):20170457, 2017, DOI [10.1098/rspa.2017.0457](https://doi.org/10.1098/rspa.2017.0457). The raw data are not redistributed here; download the official ZIP from https://archive.ics.uci.edu/dataset/501/beijing+multi+site+air+quality+data (SHA-256 `b04da438b2f331ac0ffd45aebdfec0d20d2367feb5f6948c4b1f7ce1191e33c4`).

## Run
    python real_stream_nlms.py beijing+multi+site+air+quality+data.zip out_dir

## Design (audited from the script)
- Target: PM2.5(t+1) − PM2.5(t) (persistence skip), scaled by the first-year standard deviation; errors are reported back in µg/m³.
- Inputs (d = 16), all available at hour t: PM2.5 lags 0, 1, 2, 3, 6, 12, 24 h; TEMP, PRES, DEWP, RAIN, WSPM, PM10, NO2 at t; sin/cos of hour. Standardised with first-year statistics only, clipped to ±6. Causal.
- Chronological splits: warm/fit year to 2014-03-01, development year to 2015-03-01, test 2015-03-01 to 2017-02-28. Boundary-crossing targets are excluded.
- Warm start: per-station ridge on the first year (squared models: top-|eigenvalue| factors of the ridge quadratic, then coefficient refit).
- Step sizes: grid {0.003, 0.03, 0.1, 0.3, 0.6} (μ_a × μ_w for shared_sep and dual); one configuration per method and width chosen by pooled development RMSE over all 12 stations, then frozen for the test years. All methods selected 0.03 (interior), so shared_sep equals the joint-normalised update here.
- Online prequential scoring: each forecast is scored before its target updates the model. All methods are scored on the same 189,711 complete test pairs.

## Results (test years, 189,711 paired forecasts)
| Method | k | RMSE (µg/m³) | MAE (µg/m³) |
|---|---|---|---|
| dual | 4 | 18.047 | 9.744 |
| dual | 2 | 18.066 | 9.795 |
| shared_sep (= joint) | 2 | 18.091 | 9.795 |
| shared_sep (= joint) | 4 | 18.095 | 9.742 |
| linear NLMS | – | 18.179 | 9.858 |
| full-quadratic NLMS | – | 18.364 | 10.025 |
| persistence | – | 19.189 | 9.914 |

Dual k=4 vs linear NLMS: −0.73% RMSE (better at 10 of 12 stations; station changes −1.7% to +2.3%); vs full-quadratic NLMS −1.73% (12 of 12 stations). Stations share regional weather, so they are not independent replications; no confidence intervals were computed. The forecast does not identify the physical interaction rank or drift mechanism, and the FPGA cores were not run on this stream.

## Independent reproduction (30 Dec 2026, IST)
Re-run on the box from the official UCI download (SHA-256 above, identical to `manifest.json`) with Python 3.13.5, NumPy 2.5.5, pandas 3.0.6 (the archive used 3.12.16 / 2.3.5 / 2.2.3). `summary.csv`, `per_station.csv` and `development_grid.csv` matched the archived files in shape and labels; the largest absolute difference in any numeric column was 4.6e-7 (on SSE values of order 10^6–10^7), i.e. identical RMSE/MAE to all printed digits. Output of the re-run: `reproduction/`.

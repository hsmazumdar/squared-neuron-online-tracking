# Real-stream squared-NLMS pilot

This experiment uses the UCI Beijing Multi-Site Air Quality dataset (Song Chen,
2017, DOI 10.24432/C5RK5G, CC BY 4.0). It predicts next-hour PM2.5 at each of
the 12 stations. The hourly PM2.5 observation is used as a persistence forecast
and the adaptive methods predict a correction to it.

## Run

Install NumPy and pandas. Download the official ZIP from the dataset page
at https://archive.ics.uci.edu/dataset/501/beijingmultisiteairqualitydata .
Use the original download or the nested PRSA ZIP.

    python real_stream_nlms.py <dataset.zip> <new-output-directory>

The first year fits each station's scaling and initial model. The second
year chooses one step-size configuration per method and width, pooled over
all stations. The last two years are scored chronologically with the same
selected configuration across all stations and seasons, with online
predict-then-update. Complete-case scoring is paired across all models.
The script computes all candidate trajectories in one pass for efficiency.
Only development scores are used by the selector, and only the chosen
configuration's test results are exported. Inputs are clipped uniformly
after standardization. The ZIP includes the selected configurations, all
development scores, dataset hash and package versions.

The benchmark tests operational forecasting and does not identify the true
rank or drift mechanism of the physical process. The stations share regional
weather, so station-level results are descriptive and should not be treated
as 12 independent environmental replications. FPGA replay uses separate
synthetic test vectors and does not validate this particular forecast on board.

Hardware evidence for the completed separate Papilio Pro experiment:
https://github.com/hsmazumdar/squared-neuron-online-tracking/blob/main/hardware/papilio_squared_nlms/board_results/SUMMARY.md

The archived board log contains six shared-denominator passes across two
2,048-sample streams and three repeats. At 32 MHz, shared-denominator,
dual-normalized and full-quadratic cores took 1,030, 1,053 and 4,190
cycles per update. Corresponding post-route LUT counts were 1,486, 1,564
and 1,733. These are the existing board results, verified from the
project's archived evidence rather than rerun as part of this package.

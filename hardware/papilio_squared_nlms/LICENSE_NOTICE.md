# Provenance and credits

- `rtl/uart_rx.v`, `rtl/uart_tx.v`: copied unchanged from Himanshu S. Mazumdar, *SENA-stochastic-FPGA-learning*,
  commit dae893375621d92294f11b033bf8128899e03460, `papilio_calibration_C1/rtl_snapshot/` (MIT License, (c) 2026 Himanshu S. Mazumdar).
- `ise/*/papilio_pro.ucf`: pin locations (clk P94 with 31.25 ns PERIOD, rx P101, tx P105, led P134) copied from the same repository,
  `sena2026/fpga_papilio_logic_learn/ise/papilio_pro.ucf`.
- `ise/*/build_ise.tcl` follows the structure of `sena2026/fpga_papilio_logic_learn/ise/build_ise.tcl`; the power-on-reset idiom in
  `rtl/papilio_sqnlms_top.v` and the host workflow (version query, on-chip cycle counter, software-vs-board comparison) follow
  `papilio_calibration_C1` (`papilio_calib_top.v`, `host/papilio_calibrate.py`) and `papilio_logic_learn_AiOiXi`.
- Everything else (core, ISA, fixed-point model, testbenches, host script) is new for this package.
  Algorithms follow the exp04 float definitions (`oadapt4.py`: run_squared, run_tworate with P=1, run_fq).

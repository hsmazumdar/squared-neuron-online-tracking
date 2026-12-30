# Papilio Pro squared-input NLMS cores (ISE-implemented and board-verified bit-exact; whole-board current <10 mA at full duty)

**Status (30 Dec 2026, IST):**
* **RTL simulation (Icarus Verilog 12.0):** bit-exact against the Python integer model for all three cores (sq, dual, fq) at WD 24, with cycle counts of 1,014 / 1,053 / 4,190 per predict-and-update.
* **Xilinx ISE 14.7 implementation (P.20131013, XC6SLX9-2TQG144): done.** All three cores meet the 31.25 ns (32 MHz) constraint with timing score 0. The reports are in [`ise_results/`](ise_results/) (see the table below).
* **On-board UART replay (Papilio Pro, 30 Dec 2026): done, 18/18 BIT-EXACT PASS.** 3 cores × 2 streams × 3 repeats; 0 prediction and 0 final-state mismatches; board cycle counts 1,014 / 1,053 / 4,190 per update, equal to the model. See [`board_results/SUMMARY.md`](board_results/SUMMARY.md).
* **Measured power (bound only).** During 60-s full-duty compute loops (wrapper 'L' command, about 1.92e9 core cycles per core) an inline USB meter with 10 mA resolution read 0.00 A for all three cores, so whole-board supply current was <10 mA (<50 mW at 5 V). Per-core power and energy figures remain XPower estimates.

Every number below is labelled by its source: analytic count, simulation, ISE vendor estimate, or board measurement. The Yosys figures further down are pre-ISE estimates kept for reference only; the ISE results supersede them.

## ISE 14.7 implementation results (vendor reports, not board measurements)
| Core | Slice LUTs | Slice registers | Occupied slices | DSP48A1 | RAMB16 | Min period (fmax) | Worst setup slack | XPower total (dynamic / static) | Energy per update at 32 MHz (estimate) | Reports |
|---|---|---|---|---|---|---|---|---|---|---|
| sq | 1,485 (25%) | 660 | 465 (32%) | 6 | 2 | 21.742 ns (46.0 MHz) | 9.508 ns | 30.25 mW (15.60 / 14.65) | 0.96 µJ | [sq_wd24](ise_results/sq_wd24/) |
| dual | 1,564 (27%) | 660 | 481 (33%) | 6 | 2 | 21.274 ns (47.0 MHz) | 9.976 ns | 30.98 mW (16.33 / 14.65) | 1.02 µJ | [dual_wd24](ise_results/dual_wd24/) |
| fq | 1,733 (30%) | 664 | 562 (39%) | 6 | 2 | 21.291 ns (47.0 MHz) | 9.959 ns | 32.81 mW (18.14 / 14.67) | 4.30 µJ | [fq_wd24](ise_results/fq_wd24/) |

* Sources: `*_map.mrp` (utilisation), `*.twr` (timing; "Timing errors: 0  Score: 0"), `*.pwr` (XPower Analyzer, vectorless, default activity), `*.par`, `*.syr` and the `xtclsh` build log, plus the `.bit` bitstreams.
* The critical path in all three runs goes from the register-file block RAM through the DSP48A1 multiplier to the product register.
* Energy per update = XPower total × simulated cycles / 32 MHz. It is an estimate, not a measurement.
* These cores implement k = 2, d = 16 (rank 2) only. The k = 2r (width-doubled) results in the paper are software-only.

## Board results (Papilio Pro, 30 Dec 2026)
Bitstreams from `ise_results/{sq,dual,fq}_wd24/` were loaded to FPGA SRAM only with `papilio-prog` (SPI flash not written). The unchanged host script replayed seed-200, 2,048-sample vector sets over the board UART (FT2232 channel B, opened through the FTDI D2XX driver by `board_results/d2xx_host_launcher.py`, because on the test PC only channel A had a COM port). Each core ran 3 times on each stream.

| Core | Stream | Runs | Verdict | Prediction mismatches | Final-state mismatches | Cycles/update (board = model) | Core time at 32 MHz | Board nRMSE vs clean |
|---|---|---|---|---|---|---|---|---|
| sq | rotate_fast | 3 | BIT-EXACT PASS ×3 | 0 | 0 of 51 | 1,014 | 31.69 µs | 0.0649 |
| sq | eigdrift | 3 | BIT-EXACT PASS ×3 | 0 | 0 of 51 | 1,014 | 31.69 µs | 0.1376 |
| dual | rotate_fast | 3 | BIT-EXACT PASS ×3 | 0 | 0 of 51 | 1,053 | 32.91 µs | 0.0627 |
| dual | eigdrift | 3 | BIT-EXACT PASS ×3 | 0 | 0 of 51 | 1,053 | 32.91 µs | 0.0546 |
| fq | rotate_fast | 3 | BIT-EXACT PASS ×3 | 0 | 0 of 153 | 4,190 | 130.94 µs | 0.1079 |
| fq | eigdrift | 3 | BIT-EXACT PASS ×3 | 0 | 0 of 153 | 4,190 | 130.94 µs | 0.0797 |

Board nRMSE values equal the simulation values and are identical across repeats. Host UART time was about 16 ms per sample (about 62 samples/s); that is link overhead, not core compute. Power was not measured; see step 5 below for the procedure. Logs, per-run JSON and details: [`board_results/`](board_results/).

## What is inside
| Folder | Contents |
|---|---|
| `rtl/` | `sqnlms_core.v` (micro-sequenced fixed-point MAC core), `papilio_sqnlms_top.v` (UART replay wrapper), `papilio_{sq,dual,fq}_top.v` (WD=24 tops), `uart_rx.v/uart_tx.v` (from SENA), `mem/prog_*_wd{24,32}.mem` (program ROMs) |
| `model/` | `fxp_nlms.py` (bit-exact fixed-point reference: ISA interpreter + direct integer model), `gen_vectors.py`, `wordlength_study.py`, `summarise_wordlength.py` |
| `tb/` | `tb_core.v` (2,048-sample bit-exact replay), `tb_top.v` (end-to-end UART test), run scripts |
| `vectors/<scenario>_<algo>_wd24/` | test vectors (`vec.mem`, `init.mem`, `prog.mem`, `params.vh`), host-side `vectors.json`, simulation logs |
| `host/papilio_sqnlms_host.py` | pyserial replay on the board, bit-exact comparison, cycle readout, board nRMSE, optional power |
| `ise/{sq,dual,fq}_wd24/` | `build_ise.tcl` (ISE 14.7, xc6slx9-2-tqg144), `papilio_pro.ucf`, `build_and_program.bat`; `make_ise.py WD` regenerates them for another word length |
| `yosys/` | yosys 0.52 `synth_xilinx -family xc6s` scripts and `stat` outputs (estimates) |
| `results/` | word-length study (per seed + summary), vector summaries |

Credits: UART modules, UCF pins, ISE TCL structure and the host verification workflow are adapted from the author's
unpublished *SENA-stochastic-FPGA-learning* code @ dae8933 (MIT). See `LICENSE_NOTICE.md`.

## Algorithms (float definitions: exp04 `oadapt4.py`)
Rank k = 2, d = 16 inputs, prequential (predict, then update):
* **sq**: original squared NLMS (`run_squared`): ŷ = c + v·x + Σ a_j (w_j·x)², one normaliser g = 1 + ‖x‖² + Σ p_j⁴ + ‖x‖² Σ s_j², s_j = 2 a_j p_j.
* **dual**: dual-normalised squared NLMS = exp04 two-rate model with P = 1 (`run_tworate`): c, v, a use g_c = 1 + ‖x‖² + Σ p_j⁴ and μ_a; W uses g_w = g_c + ‖x‖² Σ s_j² and μ_w.
* **fq**: full-quadratic NLMS on φ = [1, x, x_i x_j (i ≤ j)] (153 weights) (`run_fq`).
* Two-rate with P > 1 is not built. It failed in exp04, and the build skips it.
* μ values are registers that the host writes. The vectors use the exp04 tuning-seed selections for rank 2 with 0.1 label noise:
  rotate_fast uses sq μ = 0.3, dual μ_a = 0.1 and μ_w = 0.3, and fq μ = 0.6. eigdrift uses sq μ = 1, dual μ_a = 0.3 and μ_w = 0.1, and fq μ = 0.6.
* The float code's ε = 1e-8 is dropped because every normaliser is ≥ 1, so ε is below one LSB.

## Fixed-point scheme
* All registers are signed WD-bit with F = WD − 8 fraction bits, giving a range of ±128. **The chosen build is WD = 24, F = 16.**
  The accumulator is AW = 2·WD + 8 = 56 bits with fraction 2F. Products and sums are exact.
  Each stored value is sat_WD(round-half-up(acc >> sh)).
* **Normalisation and division:** the core uses a reciprocal unit and no divider. From the accumulated normaliser G (≥ 1.0) it finds:
  - the leading-one index L (priority encoder)
  - the mantissa M in Q1.16 (barrel shift, floor)
  - r0 = LUT64[(M >> 10) & 63] = ⌊2²³/(129 + 2·idx)⌋ (64 × 17-bit ROM)
  - one Newton step: t = (M·r0) >> 16, r1 = (r0·(2¹⁷ − t)) >> 16 (two 17×18 multiplies)
  - E = L − 2F, and r = r1 << (FR − 16) with FR = WD − 2

  The step is then μ·e·r with a final right shift of FR + E. **Cost per reciprocal:** 1 priority encoder, 1 barrel shifter, a 64-entry LUT, 2 small multiplies, and 7 core cycles. The sq and fq programs use one reciprocal per update and dual uses two.
* **Word-length study** (`results/wordlength_summary.csv`): this used rank 2, label noise 0.1, the full 16,000-sample streams and eval seeds 200–201.
  The float column reproduces exp04's per-seed nRMSE to all printed digits. Mean penalty is fixed nRMSE minus float nRMSE:

| WD (F) | sq rotate_fast | dual rotate_fast | fq rotate_fast | dual eigdrift | fq eigdrift | sq eigdrift* |
|---|---|---|---|---|---|---|
| float nRMSE | 0.0735 | 0.0706 | 0.1245 | 0.0721 | 0.1323 | 0.616 |
| 18 (10) | +0.0155 | +0.0154 | +0.0170 | +0.0143 | +0.0138 | −0.178 |
| 20 (12) | +0.0008 | +0.0010 | +0.0009 | +0.0009 | +0.0011 | −0.181 |
| **24 (16)** | **+0.00001** | **+0.00001** | **−0.00000** | **−0.00001** | **−0.00000** | **+0.019** |
| 28 (20) | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | +0.0002 |
| 32 (24) | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |

\* The original sq model fails under eigdrift (float nRMSE 0.42–0.82). Its trajectory is chaotic, so the change from rounding is erratic in sign.
At WD 24 it ranged up to +0.039 on one seed, and at WD 18–20 rounding happened to land on a better trajectory. This should not be read as a precision effect.
No saturation events and no divergence occurred in any fixed-point run.

## Simulation results (iverilog 12.0)
The interpreter and the direct integer model agree bit for bit on every vector sample. The RTL was then compared with them:

| Algorithm | Program (MAC/LDA/ST/RECIP) | Cycles per predict+update | Core time at 32 MHz† | 2,048-sample bit-exact runs (WD 24) |
|---|---|---|---|---|
| sq | 129/57/65/1 (253 instr.) | **1,014** | 31.7 µs | rotate_fast and eigdrift: 0 yhat and 0 of 104,448 state-word mismatches, PASS |
| dual | 133/59/67/2 (262 instr.) | **1,053** | 32.9 µs | rotate_fast and eigdrift: 0 and 0 of 104,448, PASS |
| fq | 594/158/293/1 (1,047 instr.) | **4,190** | 130.9 µs | rotate_fast and eigdrift: 0 and 0 of 313,344, PASS |

† This is cycles divided by 32 MHz. ISE 14.7 confirms that all three cores meet 32 MHz (see the ISE table above).

* Cycle counts do not depend on the data. Every sample in every run equalled the closed-form model 4·(MAC+LDA+ST) + 7·RECIP + 3.
  The architecture is deliberately simple: 4 cycles per instruction with no overlap.
  A pipelined issue of one MAC per cycle would cut this by about 3–4× and is the obvious next optimisation.
* **UART end-to-end** (`tb_top.v`, CLKS_PER_BIT = 8): this test writes 512 registers, runs 4 samples over 'S' (prediction and cycle count both match), reads back every state register, and runs the 'L' loop. It passes for sq, dual and fq at WD 24, and also passed at WD 32.
* UART time is separate from compute. An 'S' transaction is 69 bytes in and 9 bytes out, so at 115,200 baud 8N1 it needs at least 6.8 ms per sample before USB latency.
* nRMSE of the WD-24 model over the 2,048 vector samples (seed 200, the first 2,048 stream samples):

| Scenario | sq | dual | fq |
|---|---|---|---|
| rotate_fast | 0.065 | 0.063 | 0.108 |
| eigdrift | 0.138 | 0.055 | 0.080 |

  The board must reproduce these exactly.

## Yosys estimates (yosys 0.52, `synth_xilinx -family xc6s`; pre-ISE, superseded by the ISE results above)
| Full top, WD 24 | LUTs | FFs | DSP48A1 | Block RAM |
|---|---|---|---|---|
| sq | 1,502 | 646 | 7 | 2 RAMB16 + 7 RAMB8 |
| dual | 1,564 | 646 | 7 | 2 RAMB16 + 7 RAMB8 |
| fq | 1,475 | 647 | 7 | 6 RAMB16 |

The XC6SLX9 has 5,720 LUTs, 11,440 FFs, 16 DSP48A1 and 32 RAMB16. These designs share one datapath and differ only in ROM contents and register-file use. A bare core at WD 32 is estimated at 1,450 LUTs, 295 FFs, 7 DSP48A1, 2 RAMB16 and 7 RAMB8.
Yosys gives no timing for Spartan-6; the ISE timing reports above resolve this (all three cores meet 31.25 ns).
The ST path (56-bit round, variable barrel shift and saturation in one cycle) and the 24×24 multiply both sit between registers.
Had ISE failed 31.25 ns, splitting ST into two cycles would have added 65 cycles for sq, 67 for dual and 293 for fq. This was not needed.

## How the ISE results were produced, and how to run the board test (Windows PC)
1. **Build.** Copy the folder, open an *ISE 14.7 Command Prompt* (or run `settings64.bat`), then run:
   `cd ise\sq_wd24` and `xtclsh build_ise.tcl`. Repeat for `dual_wd24` and `fq_wd24`.
   The TCL copies the ROM file into the project folder, because XST resolves `$readmemh` relative to the project. You can also open the generated `.xise` in Project Navigator.
2. **Check the reports:**
   * `*_map.mrp` gives Slice LUTs, Slice Registers, DSP48A1s and RAMB16/RAMB8.
   * `*.twr` gives the minimum period and fmax, and whether the constraint was met.
   * `*.syr` should show that `rom` and `rfa/rfb` were inferred as block RAM.
3. **Program.** Run `papilio-prog -v -f papilio_sq_top.bit` (from Papilio Loader) or use the Papilio Loader GUI.
   This loads SRAM only, so it is lost at power-off.
4. **Run:** `pip install pyserial numpy`, then
   `python host\papilio_sqnlms_host.py --port COM10 --vectors vectors\rotate_fast_sq_wd24\vectors.json --out board_sq_rotate.json`
   Use the board's UART channel (FTDI channel B). On some PCs only the JTAG channel gets a COM port; the UART channel can then be opened through the FTDI D2XX driver. Do this for each algorithm and both scenarios using the matching bitstream; the host refuses a WD/F mismatch.
   A run passes when it prints `BIT-EXACT PASS`: every prediction equals the model, the final 51 or 153 state words match, and cycles equal the model.
5. **Power, optional.** With a USB power meter, read the idle board. Then send the 'L' command to make the core loop with no UART traffic (for example `ser.write(b'L'+struct.pack('<I', 600000))` is about 19 s for sq) and read the active power.
   Energy per update = (P_loop − P_idle) × cycles / 32 MHz. Report both raw powers and how you measured them. Note that a USB meter includes the FTDI chip and regulators.

## What the board results report
For each of sq, dual and fq (power still to be added):
* Slice LUTs, slice registers, DSP48A1 and RAMB16/RAMB8 from MAP
* post-route minimum period and fmax from TWR, and whether 31.25 ns was met
* measured cycles per update, which should be 1,014, 1,053 and 4,190
* bit-exact PASS/FAIL and the board nRMSE from the host JSON (which should equal the simulation values above)
* UART milliseconds per sample, kept separate from core time
* idle and loop power, if measured

The ISE reports are archived in `ise_results/`; the host JSON outputs and logs are in `board_results/`.

## Reproduce on Linux
```
python3 model/wordlength_study.py && python3 model/summarise_wordlength.py   # needs /workspace/snn_online_v4 (exp04)
python3 model/gen_vectors.py 24 2048 rotate_fast && python3 model/gen_vectors.py 24 2048 eigdrift 200
tb/run_core.sh sim/rotate_fast_sq_wd24 ; tb/run_top.sh sim/rotate_fast_sq_wd24   # etc.
python3 ise/make_ise.py 24 ; (cd yosys && yosys top_sq_wd24.ys)
```
In this package the simulation folders are named `vectors/` (copies of `sim/*_wd24`).
Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1, Icarus Verilog 12.0, Yosys 0.52.

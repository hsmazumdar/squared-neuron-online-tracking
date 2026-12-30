# Papilio Pro on-board bit-exact test results

- Date: 30 Dec 2026, 08:48-09:20 IST (sq, dual, fq); 10:30-10:35 IST (shared_sep)
- PC: HsmPc1 (office), Windows
- Board: Papilio Pro, Spartan-6 XC6SLX9 (JTAG IDCODE 0x24001093), FTDI FT2232H (VID_0403, PID_6010)
- Bitstreams: ISE 14.7 builds in `ise_results/{sq,dual,fq,shared}_wd24/`, loaded to FPGA **SRAM only** with `papilio-prog -v -f <file>.bit`. The SPI flash was not written.
- papilio-prog: GadgetFactory/Papilio-Loader, master branch commit c756769 (Papilio Loader 2.7 era), `Java-GUI/programmer/win32/papilio-prog.exe`, MD5 5ad9317b4bff976ca8bdfd7986e952c4. It uses the FTDI D2XX library installed on this PC (ftd2xx.dll 3.2.21.1, CDM 2.12.36.20). The older i386 ftd2xx.dll bundled in the Papilio-Loader repo failed to load (exit 0xC0000138, STATUS_ORDINAL_NOT_FOUND), so it was not used.
- Host: `host/papilio_sqnlms_host.py`, unchanged, 115200 baud, 2,048 samples per run, seed 200.

## UART port note
On HsmPc1 the only FTDI COM port, COM9, belongs to FT2232 **channel A** (JTAG): its parent is `USB\VID_0403&PID_6010&MI_00`. Channel B, the Papilio Pro UART, has no VCP COM port on this PC. Running the host on COM9 returned `no/invalid version reply: b'\xfaV'` (see the start of sq.log). The host script was therefore run unchanged through `d2xx_host_launcher.py` (copied here), which replaces pyserial with the FTDI D2XX API on the device "Dual RS232 B" (channel B). No driver setting on HsmPc1 was changed.

## Results
Every run: 2,048 samples, 0 prediction (yhat) mismatches, 0 final-state mismatches (51 state words for sq and dual, 153 for fq), and cycles per update constant and equal to the model. Each design was run on both vector sets, 3 times each: 24 of 24 runs (4 cores × 2 streams × 3 repeats) printed **BIT-EXACT PASS**. Results were identical across the 3 repeats.

| Design | Vector set | Runs | Verdict | yhat mismatches | Final-state mismatches | Cycles/update (board = model) | Core time/update at 32 MHz | Board nRMSE vs clean | UART ms/sample (host) | UART samples/s |
|---|---|---|---|---|---|---|---|---|---|---|
| sq (algo_id 1) | rotate_fast | 3 | BIT-EXACT PASS x3 | 0 | 0 of 51 | 1014 | 31.69 us | 0.064933 | 16.00-16.02 | 62.4-62.5 |
| sq (algo_id 1) | eigdrift | 3 | BIT-EXACT PASS x3 | 0 | 0 of 51 | 1014 | 31.69 us | 0.137577 | 16.00-16.02 | 62.4-62.5 |
| dual (algo_id 2) | rotate_fast | 3 | BIT-EXACT PASS x3 | 0 | 0 of 51 | 1053 | 32.91 us | 0.062654 | 16.02-16.02 | 62.4 |
| dual (algo_id 2) | eigdrift | 3 | BIT-EXACT PASS x3 | 0 | 0 of 51 | 1053 | 32.91 us | 0.054581 | 16.03-16.04 | 62.3-62.4 |
| fq (algo_id 3) | rotate_fast | 3 | BIT-EXACT PASS x3 | 0 | 0 of 153 | 4190 | 130.94 us | 0.107864 | 15.99 | 62.5 |
| fq (algo_id 3) | eigdrift | 3 | BIT-EXACT PASS x3 | 0 | 0 of 153 | 4190 | 130.94 us | 0.079682 | 15.99-16.03 | 62.4-62.5 |
| shared_sep (algo_id 4) | rotate_fast | 3 | BIT-EXACT PASS x3 | 0 | 0 of 51 | 1030 | 32.19 us | 0.057638 | 15.99-16.02 | 62.4-62.5 |
| shared_sep (algo_id 4) | eigdrift | 3 | BIT-EXACT PASS x3 | 0 | 0 of 51 | 1030 | 32.19 us | 0.068402 | 15.99 | 62.5 |

shared_sep (added later the same day): built with ISE 14.7 on HsmPc1 (`ise_results/shared_wd24/`), loaded to SRAM at 10:30 IST (Done, 591.8 ms; papilio-prog's exit code was not captured, so the runs used the image loaded then, confirmed by the board reply algo_id=4, WD=24, F=16). Its board nRMSE equals simulation (0.05764 / 0.06840). Log: `shared.log`.

The board nRMSE values match the iverilog simulation values in README.md (rotate_fast 0.065 / 0.063 / 0.108, eigdrift 0.138 / 0.055 / 0.080).

The UART time per sample (about 16 ms, about 62 samples/s) is host and serial-link overhead: each 'S' transaction sends 69 bytes and receives 9. It is not the core compute time, which is 31.7-130.9 us. Register initialisation (512 writes) took about 8.2 s per run.

Programming: sq was loaded to SRAM at 08:48 IST (Done, 599.9 ms). A second sq programming attempt at 08:51 IST hung in papilio-prog for about 14 minutes and was stopped; the cause was not determined. The sq runs then used the image loaded at 08:48, confirmed by the board reply algo_id=1, WD=24, F=16. dual (605.3 ms) and fq (595.0 ms) programmed normally, and their algo_id replies were 2 and 3.

## Power
No calibrated measurement. During 60-s full-duty 'L' loops for sq, dual and fq (`power_bound/loop.txt`), an uncalibrated inline USB meter with 10 mA display resolution showed 0.00 A, idle and active. This is an observation only; it does not establish a calibrated current bound. The power figures in the manuscript remain ISE XPower (vectorless) estimates.

## Files
- `sq.log`, `dual.log`, `fq.log`, `shared.log`: full programming and host output
- `<design>_<scenario>_rep<n>_board.json`: host JSON result for each run
- `d2xx_host_launcher.py`: D2XX launcher used on HsmPc1

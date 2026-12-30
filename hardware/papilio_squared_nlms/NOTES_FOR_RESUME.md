# Papilio squared NLMS — STATUS: COMPLETE (30 Dec 2026, ~01:45 IST)
Package: /workspace/papilio_squared_nlms/papilio_squared_nlms_package.zip (4,399,984 bytes, 102 files, testzip OK, sha256 verified). README.md has all results.
- WD=24/F=16 chosen (penalty <=2e-5 nRMSE). 2048-sample core sims bit-exact PASS for sq/dual/fq on rotate_fast and eigdrift; UART top TB PASS.
- Cycles: sq 1014, dual 1053, fq 4190 (data-independent, = 4*(MAC+LDA+ST)+7*RECIP+3).
- yosys est. (WD24 tops): sq 1502 LUT/646 FF/7 DSP/2 RAMB16+7 RAMB8; dual 1564/646/7/same; fq 1475/647/7/6 RAMB16.
- Remaining (user, Windows): ISE 14.7 build, timing at 32 MHz, board replay via host script, optional power.

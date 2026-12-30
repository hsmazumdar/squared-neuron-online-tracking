# Papilio squared NLMS — STATUS: COMPLETE (30 Dec 2026, ~01:45 IST)
Package: /workspace/papilio_squared_nlms/papilio_squared_nlms_package.zip (4,399,984 bytes, 102 files, testzip OK, sha256 verified). README.md has all results.
- WD=24/F=16 chosen (penalty <=2e-5 nRMSE). 2048-sample core sims bit-exact PASS for sq/dual/fq on rotate_fast and eigdrift; UART top TB PASS.
- Cycles: sq 1014, dual 1053, fq 4190 (data-independent, = 4*(MAC+LDA+ST)+7*RECIP+3).
- yosys est. (WD24 tops): sq 1502 LUT/646 FF/7 DSP/2 RAMB16+7 RAMB8; dual 1564/646/7/same; fq 1475/647/7/6 RAMB16.
- Remaining (user, Windows): ISE 14.7 build, timing at 32 MHz, board replay via host script, optional power.

# shared_sep (ALGO_ID 4) added 30 Dec 2026, ~10:10 IST: simulation-verified; ISE build and board replay pending
- Update: exp08 shared-denominator control; G = sq's normaliser; c,v,a step mu_a e/G, W step mu_w e/G; 1 RECIP; core and wrapper RTL unchanged (E stays latched).
- Program 131 MAC/57 LDA/67 ST/1 RECIP = 257 instr; 1,030 cycles/update (sq 1014, dual 1053, fq 4190).
- Steps (exp04 rule on the exp08 grid, model/tune_shared_exp04.py): rotate_fast mu_a 0.003, mu_w 0.3; eigdrift mu_a 1.0, mu_w 0.03.
- Icarus 2048-sample core replay PASS on both streams; top TB PASS; sq/dual/fq vectors byte-identical after regeneration and re-run PASS.
- WD24 nRMSE (2048 window) rotate_fast 0.05764, eigdrift 0.06840; yosys 1564 LUT/646 FF/7 DSP (same as dual).
- Files: model/{fxp_nlms,gen_vectors,tune_shared_exp04,shared_float_penalty}.py, rtl/mem/prog_shared_wd24.mem, rtl/papilio_shared_top.v, ise/shared_wd24/, ise/make_ise.py, vectors/*_shared_wd24/, yosys/top_shared_wd24.*, results/shared_sep_*.json, run_shared_wd24.sh.
- Pending (user): ISE 14.7 build in the VM, board replay on HsmPc1.

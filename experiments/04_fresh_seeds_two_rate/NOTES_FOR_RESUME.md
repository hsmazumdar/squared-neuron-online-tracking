# Notes (exp04, /workspace/snn_online_v4)
- Status: COMPLETE (29-30 Dec 2026 IST). Main sweep 450/450 (sweep.log), block-sum pass 450/450 (sweep_accsum.log), rank-8 outlier done, analysed, REPORT.md written, ZIP built.
- Re-run: python3 oadapt4.py sweep; python3 oadapt4.py sweep --accsum --outdir results/raw_accsum (both resumable); /workspace/venv_r1/bin/python outlier_rank8.py; python3 outlier_summary.py; python3 analyze4.py; python3 report_extra.py; python3 make_zip.py (REPORT.md narrative is hand-written; tables appended from results/report_tables.md + report_extra.md).

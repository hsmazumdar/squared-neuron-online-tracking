# Notes (exp05, /workspace/snn_online_v5)
- PREREGISTRATION.md written 2026-12-30 00:17:07 IST (hashes in PREREGISTRATION.sha256). Do NOT change config/grids/criteria.
- Smoke: 20/20 ok (smoke.log, results/smoke; seeds 3000 & 9001, reduced grids).
- Main sweep launched 2026-12-30 00:17:07 IST with nohup: `cd /workspace/snn_online_v5 && nohup python3 oadapt5.py sweep > sweep.log 2>&1 &` (5 workers; resumable: finished tasks = results/raw/task_*.json are skipped). If it died, relaunch the same command (append >> sweep.log).
- Next: python3 analyze5.py (selection on tuning seeds, CSVs, criteria, plots, report_tables.md), then write REPORT.md, then python3 make_zip.py.
- Earlier dirs (snn_online_v4, snn_online_adaptation_v3) are read-only for this experiment.
- 00:37 IST: tuning seeds + all rank-8 eval tasks done (219/450, 0 errors). analyze5.py validated in partial mode (A_RANKS=8; output deleted); only a plotting tick bug fixed, no method/grid/criterion change. Remaining: wait for sweep, run full analysis, REPORT.md, zip.
- COMPLETE (about 01:10 IST 30 Dec): sweep 450/450 ok, 0 errors (2324 s). Analysis, exploratory matched-steps check, curve consolidation, REPORT.md and ZIP done.

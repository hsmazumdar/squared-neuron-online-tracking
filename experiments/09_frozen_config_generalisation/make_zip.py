#!/usr/bin/env python3
"""Package exp09 results without raw per-task files."""
import os, zipfile, glob
HERE = os.path.dirname(os.path.abspath(__file__))
files = ["PREREGISTRATION.md", "PREREGISTRATION.sha256", "ANALYSIS_LOCK.sha256", "REPORT.md", "config.json", "make_config.py", "oadapt9.py",
         "oadapt9_base.py", "analyze9.py", "make_zip.py", "package_versions.txt", "run_start.txt", "smoke.log", "sweep.log",
         "exp09_table.tex", "exp09_summary.tex", "exp09_pooled_vs_ops.png"]
files += [os.path.relpath(p, HERE) for p in sorted(glob.glob(os.path.join(HERE, "results", "*.csv")) + glob.glob(os.path.join(HERE, "results", "*.json")) + glob.glob(os.path.join(HERE, "results", "*.md")))]
with zipfile.ZipFile(os.path.join(HERE, "exp09_results_to_share.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        if os.path.exists(os.path.join(HERE, f)): z.write(os.path.join(HERE, f), os.path.join("exp09_frozen_config_generalisation", f))
        else: print("missing", f)
print("zip written:", os.path.getsize(os.path.join(HERE, "exp09_results_to_share.zip")), "bytes")

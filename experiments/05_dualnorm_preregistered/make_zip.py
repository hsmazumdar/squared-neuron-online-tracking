#!/usr/bin/env python3
"""Build exp05_results_to_share.zip (Python zipfile) and verify it."""
import os, zipfile, glob
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
files = ["oadapt5.py", "oadapt5_base.py", "analyze5.py", "make_zip.py", "exploratory_matched_steps.py", "consolidate_curves.py", "config.json", "PREREGISTRATION.md", "PREREGISTRATION.sha256", "package_versions.txt",
         "REPORT.md", "NOTES_FOR_RESUME.md", "smoke.log", "sweep.log", "run_start.txt"]
files += sorted(glob.glob("results/*.csv")) + sorted(glob.glob("results/*.json")) + sorted(glob.glob("results/*.md")) + sorted(glob.glob("results/*.npz")) + sorted(glob.glob("results/plots/*.png"))
zp = "exp05_results_to_share.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        if os.path.exists(f): z.write(f, os.path.join("exp05", f))
with zipfile.ZipFile(zp) as z:
    bad = z.testzip(); names = z.namelist()
print(f"{zp}: {os.path.getsize(zp)} bytes, {len(names)} files, testzip={'OK' if bad is None else bad}")

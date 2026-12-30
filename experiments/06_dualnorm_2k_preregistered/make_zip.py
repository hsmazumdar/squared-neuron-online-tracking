#!/usr/bin/env python3
"""Build exp06_results_to_share.zip with Python zipfile and verify it (testzip + file count + hash of the preregistration)."""
import os, zipfile, hashlib, glob
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
Z = "exp06_results_to_share.zip"
files = ["REPORT.md", "PREREGISTRATION.md", "PREREGISTRATION.sha256", "NOTES_FOR_RESUME.md", "config.json", "config_v5_reference.json", "make_config.py",
         "oadapt6.py", "oadapt6_base.py", "analyze6.py", "make_zip.py", "package_versions.txt", "run_start.txt", "smoke.log", "sweep.log"]
files += sorted(glob.glob("results/*.csv") + glob.glob("results/*.json") + glob.glob("results/*.md") + glob.glob("results/*.npz") + glob.glob("results/plots/*.png"))
files += sorted(glob.glob("results/raw_eval/*") + glob.glob("results/raw_tune/*"))
files = [f for f in files if os.path.exists(f)]
with zipfile.ZipFile(Z + ".tmp", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in files: z.write(f, "exp06/" + f)
os.replace(Z + ".tmp", Z)
with zipfile.ZipFile(Z) as z:
    bad = z.testzip(); names = z.namelist()
    pr = z.read("exp06/PREREGISTRATION.md")
want = open("PREREGISTRATION.sha256").read().split()[0]
print(f"{Z}: {os.path.getsize(Z)/1e6:.2f} MB, {len(names)} files, testzip={'OK' if bad is None else bad}, prereg sha256 match={hashlib.sha256(pr).hexdigest()==want}")

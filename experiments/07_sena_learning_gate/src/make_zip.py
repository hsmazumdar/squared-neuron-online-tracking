import os, zipfile, glob, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
Z = os.path.join(ROOT, "sena_gate_results_to_share.zip")
inc = ["config.json", "PREREGISTRATION.md", "REPORT.md", "package_versions.txt", "sweep.log", "sweep_smoke.log", "NOTES_FOR_RESUME.md"]
inc += glob.glob(os.path.join(ROOT, "src", "*.py"), recursive=False) + glob.glob(os.path.join(ROOT, "tests", "*.py"))
inc += glob.glob(os.path.join(ROOT, "results", "*.csv")) + glob.glob(os.path.join(ROOT, "plots", "*.png"))
if "--raw" in sys.argv: inc += glob.glob(os.path.join(ROOT, "results", "raw", "*.json"))
with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in inc:
        p = p if os.path.isabs(p) else os.path.join(ROOT, p)
        if os.path.exists(p): z.write(p, os.path.relpath(p, ROOT))
with zipfile.ZipFile(Z) as z:
    bad = z.testzip(); n = len(z.namelist())
print(Z, os.path.getsize(Z), "bytes,", n, "files, testzip:", "OK" if bad is None else bad)

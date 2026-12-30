import zipfile, glob, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
Z = "exp04_results_to_share.zip"
files = ["oadapt4.py", "analyze4.py", "outlier_rank8.py", "verify_window.py", "report_extra.py", "outlier_summary.py", "make_zip.py", "config.json", "package_versions.txt", "REPORT.md",
         "sweep.log", "sweep_accsum.log", "smoke.log", "verify_window.log", "run_start.txt", "NOTES_FOR_RESUME.md"] + \
        ["results/" + f for f in ["per_seed.csv", "summary.csv", "paired_comparisons.csv", "recovery_abrupt.csv", "selected_hparams.csv", "diverged_configs.csv",
                                  "tworate_tradeoff.csv", "gap_closure.csv", "matched_error_vs_fq_nlms.csv", "decision_inputs.json", "report_tables.md", "report_extra.md", "outlier_rank8.log"]] + \
        sorted(glob.glob("results/plots/*.png")) + sorted(glob.glob("results/rank8_outlier/*"))
files = [f for f in files if os.path.exists(f)]
with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files: z.write(f, "exp04_results/" + f)
with zipfile.ZipFile(Z) as z:
    assert z.testzip() is None
    for i in z.infolist(): print(i.file_size, i.filename)
print("entries", len(files), "bytes", os.path.getsize(Z))

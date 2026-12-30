import zipfile, glob, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
Z = "online_adaptation_results_to_share.zip"
files = ["oadapt.py","analyze.py","make_zip.py","config.json","package_versions.txt","REPORT.md","sweep.log","sweep_ext.log","smoke.log","run_start.txt","NOTES_FOR_RESUME.md"] + \
 ["results/"+f for f in ["per_seed.csv","summary.csv","paired_comparisons.csv","recovery_abrupt.csv","selected_hparams.csv","diverged_configs.csv","decision_inputs.json","report_tables.md"]] + sorted(glob.glob("results/plots/*.png"))
with zipfile.ZipFile(Z,"w",zipfile.ZIP_DEFLATED) as z:
    for f in files: z.write(f, "online_adaptation_results/"+f)
with zipfile.ZipFile(Z) as z:
    assert z.testzip() is None
    for i in z.infolist(): print(i.file_size, i.filename)
print("entries", len(files), "bytes", os.path.getsize(Z))

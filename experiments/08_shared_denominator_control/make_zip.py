import zipfile, os, glob
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
files = ["PREREGISTRATION.md","PREREGISTRATION.sha256","config.json","make_config.py","oadapt8.py","oadapt8_base.py","check_equivalence.py","check_equivalence.log",
         "analyze8.py","exploratory_selection_r8k2x.py","exploratory_selection_r8k2x.log","make_zip.py","smoke.log","sweep.log","run_start.txt","package_versions.txt",
         "REPORT.md","exp08_table.tex","exp08_summary.tex"] + sorted(glob.glob("results/*.csv")) + ["results/verdicts.json","results/report_tables.md"]
with zipfile.ZipFile("exp08_results_to_share.zip","w",zipfile.ZIP_DEFLATED) as z:
    for f in files: z.write(f)
print(len(files), os.path.getsize("exp08_results_to_share.zip"))

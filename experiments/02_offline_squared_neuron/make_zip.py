import zipfile, glob, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
files = ["sqexp.py","analyze.py","report_tables.py","make_zip.py","config.json","package_versions.txt","REPORT.md","sweep.log","smoke.log","identity.log","run_start.txt"] + \
 ["results/"+f for f in ["per_seed.csv","summary.csv","targets_smallest_model.csv","paired_comparisons.csv","matched_error_comparison.csv","subspace_recovery_noiseless.csv","failed_fits.csv","neural_candidates_all.csv","decision_inputs.json","identity_and_product.json","report_tables.md"]] + sorted(glob.glob("results/plots/*.png"))
with zipfile.ZipFile("squared_neuron_results_to_share.zip","w",zipfile.ZIP_DEFLATED) as z:
    for f in files: z.write(f, "squared_neuron_results/"+f)
with zipfile.ZipFile("squared_neuron_results_to_share.zip") as z:
    assert z.testzip() is None
    for i in z.infolist(): print(i.file_size, i.filename)
print("entries", len(files), "bytes", os.path.getsize("squared_neuron_results_to_share.zip"))

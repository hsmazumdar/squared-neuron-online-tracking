#!/usr/bin/env python3
"""EXPLORATORY (not preregistered, run after the evaluation results were seen): is the fix's effect due to re-seeding or to its different step sizes?
For each cell, compare the selected fix_resid config with dual_k1x run at the SAME (mu_a, mu_w) (present in the dual grid), same streams, eval seeds 300-311."""
import os, json, csv
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import oadapt5 as O
CFG = O.CFG; rng = np.random.default_rng(7)
sel = {(r["scenario"], int(r["rank"]), float(r["noise"]), r["method"]): int(r["cfg_index"]) for r in csv.DictReader(open("results/selected_hparams.csv"))}
rows = []
for sc in CFG["scenarios"]:
    for rk in CFG["ranks"]:
        for nz in CFG["noise_levels"]:
            dfix, dsame, dsel = [], [], []
            for s in CFG["eval_seeds"]:
                o = json.load(open(f"results/raw/task_{O.task_tag(sc, rk, s, nz)}.json"))
                f = o["methods"]["fix_resid"][sel[(sc, rk, nz, "fix_resid")]]; cf = f["cfg"]
                dl = o["methods"]["dual_k1x"]; j = [i for i, x in enumerate(dl) if x["cfg"]["mu_a"] == cf["mu_a"] and x["cfg"]["mu_w"] == cf["mu_w"]][0]
                dfix.append(f["avg_nrmse"]); dsame.append(dl[j]["avg_nrmse"]); dsel.append(dl[sel[(sc, rk, nz, "dual_k1x")]]["avg_nrmse"])
            dd = np.array(dfix) - np.array(dsame); bm = dd[rng.integers(0, len(dd), (10000, len(dd)))].mean(1)
            rows.append(dict(scenario=sc, rank=rk, noise=nz, fix_cfg=json.dumps(cf), fix_resid=np.mean(dfix), dual_same_steps=np.mean(dsame), dual_selected=np.mean(dsel),
                             diff_fix_minus_same=dd.mean(), ci_lo=np.percentile(bm, 2.5), ci_hi=np.percentile(bm, 97.5)))
with open("results/exploratory_matched_steps.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, rows[0].keys()); w.writeheader(); [w.writerow(r) for r in rows]
for r in rows:
    if r["noise"] == 0.1 or r["scenario"] == "mixed":
        print(f"{r['scenario']:11s} r{r['rank']} n{r['noise']}: fix {r['fix_resid']:.3f} | dual same steps {r['dual_same_steps']:.3f} | dual selected {r['dual_selected']:.3f} | fix-same {r['diff_fix_minus_same']:+.4f} [{r['ci_lo']:+.4f},{r['ci_hi']:+.4f}]")

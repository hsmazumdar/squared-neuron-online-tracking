import json, csv, os, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = "results/rank8_outlier"; o = json.load(open(f"{D}/outlier_raw.json")); runs = o["runs"]
with open(f"{D}/outlier_candidates.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(runs[0].keys())); w.writeheader(); [w.writerow(r) for r in runs]
OK = 0.01
out = dict(true_eig_signs=o["seed7_true_eig_signs"], exp02_recorded={k: o["exp02_recorded_row"][k] for k in ("test_nrmse", "val_nrmse_clean", "max_principal_angle_deg", "n_pos_a", "n_neg_a", "sel_lr", "sel_init")}, groups={})
groups = {}
for r in runs: groups.setdefault(r["run"], []).append(r)
for g, rs in groups.items():
    te = np.array([r["test_nrmse"] for r in rs]); succ = te < OK
    calls = {}
    for r in rs: calls.setdefault(r["gen_seed"], []).append(r)
    # selected candidate per 9-candidate call (exp02 rule: lowest val MSE)
    sel = [min(c, key=lambda r: r["val_mse"]) for c in calls.values()]
    split_ok = [r for r in rs if r["final_npos"] == o["seed7_true_eig_signs"]["npos"]] if g.startswith("seed7") else None
    out["groups"][g] = dict(n_candidates=len(rs), n_calls=len(calls), frac_candidates_success=float(succ.mean()),
                            frac_calls_selected_success=float(np.mean([r["test_nrmse"] < OK for r in sel])),
                            selected_test_nrmse=[round(r["test_nrmse"], 4) for r in sel],
                            distinct_stuck_levels=sorted(set(round(x, 3) for x in te[~succ])),
                            success_by_final_npos={str(k): f"{sum((r['final_npos']==k) and r['test_nrmse']<OK for r in rs)}/{sum(r['final_npos']==k for r in rs)}" for k in sorted(set(r['final_npos'] for r in rs))},
                            success_by_init_npos={str(k): f"{sum((r['init_npos']==k) and r['test_nrmse']<OK for r in rs)}/{sum(r['init_npos']==k for r in rs)}" for k in sorted(set(r['init_npos'] for r in rs))})
s7 = out["groups"].get("seed7_random")
if s7:
    p = s7["frac_candidates_success"]; out["seed7_prob_all9_fail_if_independent"] = (1 - p) ** 9
    out["seed7_restarts_needed_for_99pct"] = int(np.ceil(np.log(0.01) / np.log(1 - p))) if 0 < p < 1 else None
oth = [g for g in out["groups"] if not g.startswith("seed7")]
if oth:
    out["other_seeds_frac_candidates_success"] = {g: out["groups"][g]["frac_candidates_success"] for g in oth}
json.dump(out, open(f"{D}/outlier_summary.json", "w"), indent=1); print(json.dumps(out, indent=1))

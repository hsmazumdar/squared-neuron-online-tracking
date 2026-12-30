#!/usr/bin/env python3
"""Analysis for exp03: hyperparameter selection on tuning seeds, per-seed/summary CSVs, paired bootstrap, plots."""
import os, json, glob, csv, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import oadapt as OA

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
CFG = OA.CFG; RAW = "results/raw"; OUT = "results"; PL = "results/plots"; os.makedirs(PL, exist_ok=True)
T = CFG["stream_len"]; BLK = CFG["block"]; AE = CFG["angle_every"]; SW = CFG["switch_every"]; MARGIN = CFG["tie_margin_nrmse"]
METHODS = ["static", "squared_k1x", "squared_k2x", "relu", "rt_win_R100", "rt_win_R1000", "rls_trunc", "rls_full"]
LABEL = dict(static="static (burn-in fit)", squared_k1x="squared k=r (NLMS)", squared_k2x="squared k=2r (NLMS)", relu="ReLU MLP (NLMS, matched params)",
             rt_win_R100="rank-trunc ridge, window, refit/100", rt_win_R1000="rank-trunc ridge, window, refit/1000", rls_trunc="RLS full-quad + rank-k truncation", rls_full="RLS full quadratic (untruncated)")
COL = dict(static="0.5", squared_k1x="C3", squared_k2x="C1", relu="C4", rt_win_R100="C0", rt_win_R1000="C9", rls_trunc="C2", rls_full="C8")
SCENS = CFG["scenarios"]; RANKS = CFG["ranks"]; NOISES = CFG["noise_levels"]

tasks = {}
for f in glob.glob(f"{RAW}/task_*.json"):
    o = json.load(open(f)); tasks[(o["scenario"], o["rank"], o["seed"], o["noise"])] = o
expected = len(SCENS) * len(RANKS) * len(NOISES) * (len(CFG["eval_seeds"]) + len(CFG["tuning_seeds"]))
n_ext = 0
for f in glob.glob("results/raw_ext/task_*.json"):
    o = json.load(open(f)); key = (o["scenario"], o["rank"], o["seed"], o["noise"])
    if key in tasks:
        for m, lst in o["methods"].items(): tasks[key]["methods"][m] = tasks[key]["methods"][m] + lst
        n_ext += 1
print(f"tasks loaded {len(tasks)}/{expected}; grid-extension tasks merged {n_ext}")

# ---------------------------------------------------------------- selection on tuning seeds (observed-label prequential MSE)
sel = {}; sel_rows = []
def edge(lst, i):
    if len(lst) < 2: return False
    key = [k for k in lst[i]["cfg"] if k != "alpha"][0]; vals = [c["cfg"][key] for c in lst]
    return lst[i]["cfg"][key] in (min(vals), max(vals))
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            tt = [tasks.get((sc, r, s, nz)) for s in CFG["tuning_seeds"]]
            if any(t is None for t in tt): continue
            for m in METHODS:
                ncfg = len(tt[0]["methods"][m]); scores = []
                for i in range(ncfg):
                    v = [t["methods"][m][i]["obs_mse"] for t in tt]
                    scores.append(np.mean(v) if all(x is not None for x in v) else np.inf)
                i = int(np.argmin(scores)); sel[(sc, r, nz, m)] = i
                cf = tt[0]["methods"][m][i]["cfg"]
                sel_rows.append(dict(scenario=sc, rank=r, noise=nz, method=m, cfg=json.dumps(cf), cfg_index=i, n_configs=ncfg,
                                     tuning_obs_mse=scores[i], n_configs_diverged_on_tuning=int(np.sum(~np.isfinite(scores))),
                                     selected_at_grid_edge=edge(tt[0]["methods"][m], i)))
def wcsv(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, keys); w.writeheader(); [w.writerow(r) for r in rows]
wcsv(f"{OUT}/selected_hparams.csv", sel_rows)

# ---------------------------------------------------------------- per-seed table (eval seeds only, selected configs)
def rec_stats(rec, thr):
    v = rec[str(thr)]; never = sum(x is None for x in v)
    return float(np.mean([SW if x is None else x for x in v])), never
per = []; div_all = []
for (sc, r, s, nz), o in sorted(tasks.items()):
    if s not in CFG["eval_seeds"]: continue
    for m in METHODS:
        if (sc, r, nz, m) not in sel: continue
        i = sel[(sc, r, nz, m)]; res = o["methods"][m][i]
        cost = OA.method_cost(m, r, res["cfg"])
        row = dict(scenario=sc, rank=r, noise=nz, seed=s, method=m, cfg=json.dumps(res["cfg"]), status="diverged" if res["diverged"] else "ok",
                   avg_nrmse=res["avg_nrmse"], q1_nrmse=res["quarter_nrmse"][0], q2_nrmse=res["quarter_nrmse"][1], q3_nrmse=res["quarter_nrmse"][2], q4_nrmse=res["quarter_nrmse"][3],
                   mean_angle_deg=res.get("mean_angle_deg"), final_quarter_angle_deg=res.get("final_quarter_angle_deg"),
                   deployed_params=OA.deployed_params(m, r), **{k: cost[k] for k in ("adds", "mults", "squarings", "divs", "relu_cmp", "ops_total", "state_floats", "cost_strategy")})
        if sc == "abrupt" and not res["diverged"]:
            for th in CFG["recovery_thresholds"]:
                mrec, nev = rec_stats(res["recovery"], th)
                row[f"recovery_{th}_mean_censored"] = mrec; row[f"recovery_{th}_never"] = nev
                row[f"recovery_{th}_per_switch"] = json.dumps(res["recovery"][str(th)])
            row["seg_final1000_nrmse"] = json.dumps([round(x, 6) for x in res["seg_final1000_nrmse"]])
        per.append(row)
        for j, rr in enumerate(o["methods"][m]):
            if rr["diverged"]: div_all.append(dict(scenario=sc, rank=r, noise=nz, seed=s, method=m, cfg=json.dumps(rr["cfg"]), selected=(j == i)))
for (sc, r, s, nz), o in sorted(tasks.items()):
    if s in CFG["tuning_seeds"]:
        for m in METHODS:
            for j, rr in enumerate(o["methods"][m]):
                if rr["diverged"]: div_all.append(dict(scenario=sc, rank=r, noise=nz, seed=s, method=m, cfg=json.dumps(rr["cfg"]), selected="tuning-seed"))
wcsv(f"{OUT}/per_seed.csv", per); wcsv(f"{OUT}/diverged_configs.csv", div_all if div_all else [dict(note="no diverged configs")])

# ---------------------------------------------------------------- summary
def grp(sc, r, nz, m): return [p for p in per if p["scenario"] == sc and p["rank"] == r and p["noise"] == nz and p["method"] == m]
summ = []
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            for m in METHODS:
                g = grp(sc, r, nz, m)
                if not g: continue
                ok = [p for p in g if p["status"] == "ok"]; a = np.array([p["avg_nrmse"] for p in ok])
                row = dict(scenario=sc, rank=r, noise=nz, method=m, n_seeds=len(g), n_ok=len(ok), cfg_selected=g[0]["cfg"],
                           avg_nrmse_mean=float(a.mean()) if len(a) else None, avg_nrmse_sd=float(a.std(ddof=1)) if len(a) > 1 else None,
                           avg_nrmse_median=float(np.median(a)) if len(a) else None,
                           q4_nrmse_mean=float(np.mean([p["q4_nrmse"] for p in ok])) if ok else None,
                           mean_angle_deg=float(np.mean([p["mean_angle_deg"] for p in ok])) if ok and ok[0]["mean_angle_deg"] is not None else None,
                           deployed_params=g[0]["deployed_params"], **{k: g[0][k] for k in ("adds", "mults", "squarings", "divs", "relu_cmp", "ops_total", "state_floats", "cost_strategy")})
                if sc == "abrupt" and ok:
                    for th in CFG["recovery_thresholds"]:
                        row[f"recovery_{th}_mean_censored"] = float(np.mean([p[f"recovery_{th}_mean_censored"] for p in ok]))
                        row[f"recovery_{th}_never_total"] = int(np.sum([p[f"recovery_{th}_never"] for p in ok]))
                summ.append(row)
wcsv(f"{OUT}/summary.csv", summ)

# ---------------------------------------------------------------- paired bootstrap
rng = np.random.default_rng(CFG["bootstrap_seed"]); NB = CFG["bootstrap_resamples"]
def boot(diff):
    diff = np.asarray(diff, float); n = len(diff)
    idx = rng.integers(0, n, (NB, n)); bm = diff[idx].mean(1)
    return float(diff.mean()), float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))
def verdict(lo, hi, m=MARGIN):
    if hi < -m: return "squared better (beyond margin)"
    if lo > m: return "squared worse (beyond margin)"
    if lo >= -m and hi <= m: return "equivalent within margin"
    if hi < 0: return "squared better (within/overlapping margin)"
    if lo > 0: return "squared worse (within/overlapping margin)"
    return "inconclusive"
pairs = []
for sq in ("squared_k1x", "squared_k2x"):
    for other in ("rt_win_R100", "rt_win_R1000", "rls_trunc", "rls_full", "relu", "static", "squared_k1x"):
        if other == sq: continue
        for sc in SCENS:
            for r in RANKS:
                for nz in NOISES:
                    A = {p["seed"]: p for p in grp(sc, r, nz, sq)}; Bm = {p["seed"]: p for p in grp(sc, r, nz, other)}
                    seeds = [s for s in A if s in Bm and A[s]["status"] == "ok" and Bm[s]["status"] == "ok"]
                    if len(seeds) < 2: continue
                    d = [A[s]["avg_nrmse"] - Bm[s]["avg_nrmse"] for s in seeds]; mn, lo, hi = boot(d)
                    row = dict(squared=sq, other=other, scenario=sc, rank=r, noise=nz, n_pairs=len(seeds), metric="avg_nrmse",
                               squared_mean=float(np.mean([A[s]["avg_nrmse"] for s in seeds])), other_mean=float(np.mean([Bm[s]["avg_nrmse"] for s in seeds])),
                               diff_mean=mn, ci_lo=lo, ci_hi=hi, verdict=verdict(lo, hi),
                               ops_ratio_other_over_squared=Bm[seeds[0]]["ops_total"] / A[seeds[0]]["ops_total"],
                               mem_ratio_other_over_squared=Bm[seeds[0]]["state_floats"] / A[seeds[0]]["state_floats"])
                    pairs.append(row)
                    if sc == "abrupt":
                        for th in CFG["recovery_thresholds"]:
                            k = f"recovery_{th}_mean_censored"
                            d = [A[s][k] - Bm[s][k] for s in seeds]; mn, lo, hi = boot(d)
                            pairs.append(dict(squared=sq, other=other, scenario=sc, rank=r, noise=nz, n_pairs=len(seeds), metric=f"recovery_{th}_samples",
                                              squared_mean=float(np.mean([A[s][k] for s in seeds])), other_mean=float(np.mean([Bm[s][k] for s in seeds])),
                                              diff_mean=mn, ci_lo=lo, ci_hi=hi,
                                              squared_never=int(sum(A[s][f"recovery_{th}_never"] for s in seeds)), other_never=int(sum(Bm[s][f"recovery_{th}_never"] for s in seeds)),
                                              verdict="squared faster" if hi < 0 else ("squared slower" if lo > 0 else "no clear difference")))
wcsv(f"{OUT}/paired_comparisons.csv", pairs)

# recovery CI per method (absolute)
recrows = []
for r in RANKS:
    for nz in NOISES:
        for m in METHODS:
            ok = [p for p in grp("abrupt", r, nz, m) if p["status"] == "ok"]
            for th in CFG["recovery_thresholds"]:
                v = [p[f"recovery_{th}_mean_censored"] for p in ok]
                if not v: continue
                mn, lo, hi = boot(v)
                recrows.append(dict(rank=r, noise=nz, method=m, threshold=th, mean_recovery_censored=mn, ci_lo=lo, ci_hi=hi,
                                    never_switches=int(sum(p[f"recovery_{th}_never"] for p in ok)), total_switches=3 * len(ok)))
wcsv(f"{OUT}/recovery_abrupt.csv", recrows)

# ---------------------------------------------------------------- curves
def load_curve(sc, r, nz, m, kind="E"):
    arr = []
    for s in CFG["eval_seeds"]:
        f = f"{RAW}/curves_{sc}_r{r}_s{s}_n{nz:.2f}.npz"
        if not os.path.exists(f) or (sc, r, nz, m) not in sel: continue
        key = f"{kind}|{m}|{sel[(sc, r, nz, m)]}"; z = np.load(f)
        if key in z: arr.append(z[key]); continue
        fe = f.replace(RAW, "results/raw_ext")
        if os.path.exists(fe):
            ze = np.load(fe)
            if key in ze: arr.append(ze[key])
    return np.array(arr) if arr else None

# 1) rolling nRMSE around switches (abrupt)
for nz in NOISES:
    fig, axs = plt.subplots(1, 3, figsize=(16, 4.6), sharey=True)
    for ax, r in zip(axs, RANKS):
        for m in METHODS:
            E = load_curve("abrupt", r, nz, m)
            if E is None: continue
            segs = []
            for s0 in range(SW, T, SW):
                b0 = (s0 - 1000) // BLK; b1 = (s0 + SW) // BLK
                segs.append(E[:, b0:b1])
            Mb = np.mean(np.concatenate(segs, 0), 0)
            ax.plot((np.arange(len(Mb)) * BLK - 1000 + BLK / 2), np.sqrt(Mb), color=COL[m], label=LABEL[m], lw=1.3)
        ax.axvline(0, color="k", lw=0.6, ls=":"); [ax.axhline(h, color="k", lw=0.4, ls="--") for h in CFG["recovery_thresholds"]]
        ax.set_yscale("log"); ax.set_ylim(1e-3, 3); ax.set_title(f"abrupt switch, true rank {r}, noise {nz}"); ax.set_xlabel("samples relative to switch")
    axs[0].set_ylabel("nRMSE (50-sample blocks, mean over 12 seeds x 3 switches)"); axs[-1].legend(fontsize=7, loc="upper right")
    fig.tight_layout(); fig.savefig(f"{PL}/rolling_nrmse_around_switches_noise{nz}.png", dpi=130); plt.close(fig)

# 2) rolling nRMSE over whole stream, drift scenarios
for nz in NOISES:
    fig, axs = plt.subplots(len(SCENS), 3, figsize=(16, 13), sharex=True)
    for i, sc in enumerate(SCENS):
        for j, r in enumerate(RANKS):
            ax = axs[i, j]
            for m in METHODS:
                E = load_curve(sc, r, nz, m)
                if E is None: continue
                k = 4; Mb = np.mean(E, 0); Mb = np.convolve(Mb, np.ones(k) / k, mode="valid")
                ax.plot((np.arange(len(Mb)) + k / 2) * BLK, np.sqrt(Mb), color=COL[m], label=LABEL[m], lw=1.1)
            ax.set_yscale("log"); ax.set_ylim(1e-3, 3); ax.set_title(f"{sc}, rank {r}, noise {nz}", fontsize=9)
    axs[-1, 0].set_xlabel("stream sample (after burn-in)"); axs[0, -1].legend(fontsize=6)
    fig.tight_layout(); fig.savefig(f"{PL}/rolling_nrmse_all_scenarios_noise{nz}.png", dpi=110); plt.close(fig)

# 3) Pareto: error vs per-update ops
for nz in NOISES:
    fig, axs = plt.subplots(len(SCENS), 3, figsize=(15, 14))
    for i, sc in enumerate(SCENS):
        for j, r in enumerate(RANKS):
            ax = axs[i, j]; pts = []
            for row in summ:
                if row["scenario"] == sc and row["rank"] == r and row["noise"] == nz and row["avg_nrmse_mean"] is not None:
                    ax.scatter(row["ops_total"], row["avg_nrmse_mean"], color=COL[row["method"]], s=40, label=LABEL[row["method"]], zorder=3)
                    pts.append((row["ops_total"], row["avg_nrmse_mean"]))
            pts.sort(); front = []; best = np.inf
            for x, y in pts:
                if y < best: front.append((x, y)); best = y
            if front: ax.step([p[0] for p in front], [p[1] for p in front], where="post", color="k", lw=0.8, ls="--")
            ax.set_xscale("log"); ax.set_yscale("log"); ax.set_title(f"{sc}, rank {r}, noise {nz}", fontsize=9)
            ax.set_xlabel("ops per sample (predict+update, amortised)", fontsize=8); ax.set_ylabel("avg prequential nRMSE", fontsize=8)
    h, l = axs[0, 0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=4, fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(f"{PL}/pareto_error_vs_ops_noise{nz}.png", dpi=110); plt.close(fig)

# 4) recovery bars
fig, axs = plt.subplots(2, 2, figsize=(15, 8.5))
for a_i, th in enumerate(CFG["recovery_thresholds"]):
    for b_i, nz in enumerate(NOISES):
        ax = axs[a_i, b_i]; w = 0.1
        for mi, m in enumerate(METHODS):
            xs, ys, lo, hi, nev = [], [], [], [], []
            for ri, r in enumerate(RANKS):
                rr = [x for x in recrows if x["rank"] == r and x["noise"] == nz and x["method"] == m and x["threshold"] == th]
                if not rr: continue
                rr = rr[0]; xs.append(ri + (mi - 3.5) * w); ys.append(rr["mean_recovery_censored"]); lo.append(rr["mean_recovery_censored"] - rr["ci_lo"]); hi.append(rr["ci_hi"] - rr["mean_recovery_censored"]); nev.append(rr["never_switches"])
            ax.bar(xs, ys, w, yerr=[lo, hi], color=COL[m], label=LABEL[m], capsize=2)
            for x, y, n in zip(xs, ys, nev):
                if n: ax.text(x, y + 60, f"{n}", ha="center", fontsize=6, rotation=90)
        ax.set_xticks(range(len(RANKS))); ax.set_xticklabels([f"rank {r}" for r in RANKS]); ax.axhline(SW, color="k", ls=":", lw=0.6)
        ax.set_title(f"recovery to nRMSE <= {th} after abrupt switch, noise {nz} (numbers = switches never recovered /36; censored at {SW})", fontsize=8)
        ax.set_ylabel("samples (mean, 95% bootstrap CI)")
axs[0, 0].legend(fontsize=7); fig.tight_layout(); fig.savefig(f"{PL}/recovery_time_bars.png", dpi=120); plt.close(fig)

# 5) subspace angle over time
for nz in NOISES:
    fig, axs = plt.subplots(len(SCENS), 3, figsize=(16, 12), sharex=True, sharey=True)
    for i, sc in enumerate(SCENS):
        for j, r in enumerate(RANKS):
            ax = axs[i, j]
            for m in METHODS:
                if m in ("relu", "rls_full"): continue   # relu: no subspace; rls_full shares rls_trunc's top-r subspace
                A = load_curve(sc, r, nz, m, "A")
                if A is None: continue
                ax.plot(np.arange(A.shape[1]) * AE, np.nanmean(A, 0), color=COL[m], label=LABEL[m], lw=1.1)
            ax.set_title(f"{sc}, rank {r}, noise {nz}", fontsize=9)
    axs[0, 0].set_ylabel("max principal angle (deg), mean over seeds"); axs[-1, 0].set_xlabel("stream sample"); axs[0, -1].legend(fontsize=6)
    fig.tight_layout(); fig.savefig(f"{PL}/subspace_angle_over_time_noise{nz}.png", dpi=110); plt.close(fig)

# ---------------------------------------------------------------- tables md
L = []
def f3(x): return "-" if x is None else f"{x:.3f}"
L.append("## Average prequential nRMSE (mean over 12 eval seeds; n_ok/12 if <12) | ops/sample | state floats\n")
for nz in NOISES:
    L.append(f"\n### noise {nz}\n")
    L.append("| scenario | rank | " + " | ".join(METHODS) + " |"); L.append("|" + "---|" * (len(METHODS) + 2))
    for sc in SCENS:
        for r in RANKS:
            cells = []
            for m in METHODS:
                rw = [x for x in summ if x["scenario"] == sc and x["rank"] == r and x["noise"] == nz and x["method"] == m]
                if not rw: cells.append("-"); continue
                rw = rw[0]; cells.append(f3(rw["avg_nrmse_mean"]) + ("" if rw["n_ok"] == rw["n_seeds"] else f" ({rw['n_ok']}/{rw['n_seeds']})"))
            L.append(f"| {sc} | {r} | " + " | ".join(cells) + " |")
L.append("\n### per-sample cost (ops = adds+mults+squarings+divs+ReLU cmps; amortised refit/truncation) and state memory (floats)\n")
L.append("| rank | method | adds | mults | squarings | divs | relu | ops_total | state_floats | strategy | deployed params |"); L.append("|" + "---|" * 11)
for r in RANKS:
    for m in METHODS:
        rws = [x for x in summ if x["rank"] == r and x["method"] == m and x["scenario"] == "abrupt" and x["noise"] == 0]
        if not rws: continue
        x = rws[0]
        L.append(f"| {r} | {m} | {x['adds']:.0f} | {x['mults']:.0f} | {x['squarings']:.0f} | {x['divs']:.1f} | {x['relu_cmp']} | {x['ops_total']:.0f} | {x['state_floats']} | {x['cost_strategy']} | {x['deployed_params']} |")
L.append("\n(window methods: cost depends on selected W; row shows abrupt/noise 0 selection; all selections in summary.csv)\n")
L.append("\n## Recovery after abrupt switches (mean over seeds of per-seed mean over 3 switches, never censored at 4000; 95% bootstrap CI; never = switches not recovered /36)\n")
L.append("| rank | noise | threshold | " + " | ".join(METHODS) + " |"); L.append("|" + "---|" * (len(METHODS) + 3))
for r in RANKS:
    for nz in NOISES:
        for th in CFG["recovery_thresholds"]:
            cells = []
            for m in METHODS:
                rr = [x for x in recrows if x["rank"] == r and x["noise"] == nz and x["method"] == m and x["threshold"] == th]
                cells.append("-" if not rr else f"{rr[0]['mean_recovery_censored']:.0f} [{rr[0]['ci_lo']:.0f},{rr[0]['ci_hi']:.0f}] n{rr[0]['never_switches']}")
            L.append(f"| {r} | {nz} | {th} | " + " | ".join(cells) + " |")
L.append("\n## Paired comparisons, squared k=r minus other, avg nRMSE (95% bootstrap CI), margin 0.01\n")
L.append("| other | scenario | rank | noise | squared | other | diff [CI] | verdict | ops ratio other/sq | mem ratio |"); L.append("|" + "---|" * 10)
for p in pairs:
    if p["squared"] == "squared_k1x" and p["metric"] == "avg_nrmse" and p["other"] in ("rt_win_R100", "rt_win_R1000", "rls_trunc", "rls_full"):
        L.append(f"| {p['other']} | {p['scenario']} | {p['rank']} | {p['noise']} | {p['squared_mean']:.3f} | {p['other_mean']:.3f} | {p['diff_mean']:+.3f} [{p['ci_lo']:+.3f},{p['ci_hi']:+.3f}] | {p['verdict']} | {p['ops_ratio_other_over_squared']:.0f} | {p['mem_ratio_other_over_squared']:.0f} |")
L.append("\n## Selected hyperparameters (tuning seeds 1000, 1001)\n")
L.append("| scenario | rank | noise | " + " | ".join(METHODS[1:]) + " |"); L.append("|" + "---|" * (len(METHODS) + 2))
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            cells = []
            for m in METHODS[1:]:
                rr = [x for x in sel_rows if x["scenario"] == sc and x["rank"] == r and x["noise"] == nz and x["method"] == m]
                cells.append("-" if not rr else rr[0]["cfg"].replace('"', '') + (" (edge)" if rr[0]["selected_at_grid_edge"] else ""))
            L.append(f"| {sc} | {r} | {nz} | " + " | ".join(cells) + " |")
open(f"{OUT}/report_tables.md", "w").write("\n".join(L) + "\n")

# counts
n_div_sel = sum(p["status"] == "diverged" for p in per)
dec = dict(ext_tasks_merged=n_ext, tasks_loaded=len(tasks), tasks_expected=expected, per_seed_rows=len(per), selected_diverged=n_div_sel,
           diverged_configs_any=len(div_all), total_task_seconds_main=float(sum(o["seconds"] for o in tasks.values())))
counts = {}
for p in pairs:
    if p["metric"] == "avg_nrmse" and p["squared"] == "squared_k1x":
        counts.setdefault(p["other"], {}).setdefault(p["verdict"], 0); counts[p["other"]][p["verdict"]] += 1
dec["verdict_counts_squared_k1x"] = counts
counts2 = {}
for p in pairs:
    if p["metric"] == "avg_nrmse" and p["squared"] == "squared_k2x":
        counts2.setdefault(p["other"], {}).setdefault(p["verdict"], 0); counts2[p["other"]][p["verdict"]] += 1
dec["verdict_counts_squared_k2x"] = counts2
json.dump(dec, open(f"{OUT}/decision_inputs.json", "w"), indent=1)
print(json.dumps(dec, indent=1))

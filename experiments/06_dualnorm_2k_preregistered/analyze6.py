#!/usr/bin/env python3
"""Exp06 analysis: selection was frozen by oadapt6.py (results/selected_hparams.*) from tuning seeds 4000-4002.
Here: per-seed, summary, paired, recovery, gap closure, preregistered criteria C1-C4, paper table, plots (eval seeds 400-411 only)."""
import os, json, glob, csv, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import oadapt6 as O
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
CFG = O.CFG; T = CFG["stream_len"]; BLK = CFG["block"]; SW = CFG["switch_every"]; MARGIN = CFG["tie_margin_nrmse"]
SCENS = CFG["scenarios"]; RANKS = CFG["ranks"]; NOISES = CFG["noise_levels"]; EVAL = CFG["eval_seeds"]
RAW = "results/raw_eval"; OUT = "results"; PL = "results/plots"
if os.environ.get("A_TEST"):   # code test on smoke output only (results/smoke/analysis_test), never on eval data
    RAW = "results/smoke/raw_eval"; OUT = "results/smoke/analysis_test"; PL = OUT + "/plots"; EVAL = [CFG["smoke_seeds"][1]]; RANKS = [2, 8]; NOISES = [0.1]
os.makedirs(PL, exist_ok=True)
UNITS = ["static", "squared_k1x", "dual_k1x", "dual_k2x", "fix_k1x", "fix_k2x", "fq_nlms", "rls_trunc", "rls_full", "rt_win"]
LABEL = dict(static="static (never updated)", squared_k1x="squared NLMS (orig, k=r)", dual_k1x="dual-norm squared k=r", dual_k2x="dual-norm squared k=2r",
             fix_k1x="dual-norm k=r + reseed", fix_k2x="dual-norm k=2r + reseed", fq_nlms="full-quadratic NLMS",
             rls_trunc="RLS + rank-k trunc", rls_full="RLS full quadratic", rt_win="best sliding window")
COL = dict(static="0.5", squared_k1x="C3", dual_k1x="C5", dual_k2x="C1", fix_k1x="C9", fix_k2x="C6", fq_nlms="k", rls_trunc="C2", rls_full="C8", rt_win="C0")
MARK = {2: "o", 4: "s", 8: "^"}

def wcsv(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, keys); w.writeheader(); [w.writerow(r) for r in rows]

tasks = {}
for f in glob.glob(f"{RAW}/task_*.json"):
    o = json.load(open(f)); tasks[(o["scenario"], o["rank"], o["seed"], o["noise"])] = o
expected = len(SCENS) * len(RANKS) * len(NOISES) * len(EVAL)
missing = [(sc, r, s, nz) for sc in SCENS for r in RANKS for s in EVAL for nz in NOISES if (sc, r, s, nz) not in tasks]
print(f"eval tasks loaded {len(tasks)}/{expected}; missing {len(missing)}")

# tuning-phase divergence listing
div_rows = []
for f in glob.glob(RAW.replace("raw_eval", "raw_tune") + "/task_*.json"):
    o = json.load(open(f))
    for u, lst in o["methods"].items():
        nd = sum(1 for x in lst if x["diverged"])
        if nd: div_rows.append(dict(scenario=o["scenario"], rank=o["rank"], noise=o["noise"], seed=o["seed"], method=u, n_diverged=nd, n_configs=len(lst), seed_set="tuning"))

per = []
for (sc, r, s, nz), o in sorted(tasks.items()):
    for u in UNITS:
        res = o["methods"][u][0]; cost = O.method_cost6(u, r, res["cfg"])
        if res["diverged"]: div_rows.append(dict(scenario=sc, rank=r, noise=nz, seed=s, method=u, n_diverged=1, n_configs=1, seed_set="eval"))
        row = dict(scenario=sc, rank=r, noise=nz, seed=s, method=u, cfg=json.dumps(res["cfg"]), status="diverged" if res["diverged"] else "ok",
                   avg_nrmse=res["avg_nrmse"], q1_nrmse=res["quarter_nrmse"][0], q2_nrmse=res["quarter_nrmse"][1], q3_nrmse=res["quarter_nrmse"][2], q4_nrmse=res["quarter_nrmse"][3],
                   mean_angle_deg=res.get("mean_angle_deg"), final_quarter_angle_deg=res.get("final_quarter_angle_deg"), n_reseeds=res.get("n_reseeds"),
                   deployed_params=O.deployed_params6(u, r), **{k: cost[k] for k in ("adds", "mults", "squarings", "divs", "relu_cmp", "ops_total", "state_floats", "cost_strategy")})
        if sc == "abrupt" and not res["diverged"]:
            for th in CFG["recovery_thresholds"]:
                v = res["recovery"][str(th)]
                row[f"recovery_{th}_mean_censored"] = float(np.mean([SW if x is None else x for x in v])); row[f"recovery_{th}_never"] = sum(x is None for x in v)
                row[f"recovery_{th}_per_switch"] = json.dumps(v)
        per.append(row)
wcsv(f"{OUT}/per_seed.csv", per); wcsv(f"{OUT}/diverged_configs.csv", div_rows if div_rows else [dict(note="no diverged configs")])

rng = np.random.default_rng(CFG["bootstrap_seed"]); NB = CFG["bootstrap_resamples"]
def boot(x):
    x = np.asarray([v for v in x if v is not None and np.isfinite(v)], float); n = len(x)
    if n == 0: return None, None, None
    bm = x[rng.integers(0, n, (NB, n))].mean(1)
    return float(x.mean()), float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))
def verdict(lo, hi, m=MARGIN):
    if lo is None: return "n/a"
    if hi < -m: return "A better (beyond margin)"
    if lo > m: return "A worse (beyond margin)"
    if lo >= -m and hi <= m: return "equivalent within margin"
    if hi <= m: return "A non-inferior (CI upper <= margin)"
    if hi < 0: return "A better (CI overlaps margin)"
    if lo > 0: return "A worse (CI overlaps margin)"
    return "inconclusive"
PI = {}
for p in per: PI.setdefault((p["scenario"], p["rank"], p["noise"], p["method"]), {})[p["seed"]] = p

summ = []; SM = {}
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            for u in UNITS:
                g = PI.get((sc, r, nz, u))
                if not g: continue
                rows = [g[s] for s in sorted(g)]; ok = [x for x in rows if x["status"] == "ok"]
                m, lo, hi = boot([x["avg_nrmse"] for x in ok]); x0 = rows[0]
                row = dict(scenario=sc, rank=r, noise=nz, method=u, n_seeds=len(rows), n_diverged=len(rows) - len(ok), avg_nrmse_mean=m, ci_lo=lo, ci_hi=hi,
                           q4_nrmse_mean=boot([x["q4_nrmse"] for x in ok])[0], mean_angle_deg=boot([x["mean_angle_deg"] for x in ok])[0],
                           final_quarter_angle_deg=boot([x["final_quarter_angle_deg"] for x in ok])[0],
                           mean_reseeds=(float(np.mean([x["n_reseeds"] for x in ok])) if ok and ok[0]["n_reseeds"] is not None else None),
                           selected_cfg=x0["cfg"], ops_total=x0["ops_total"], adds=x0["adds"], mults=x0["mults"], squarings=x0["squarings"], divs=x0["divs"], relu_cmp=x0["relu_cmp"],
                           state_floats=x0["state_floats"], deployed_params=x0["deployed_params"], cost_strategy=x0["cost_strategy"])
                summ.append(row); SM[(sc, r, nz, u)] = row
wcsv(f"{OUT}/summary.csv", summ)

PAIRS = [("dual_k2x", "rls_trunc"), ("dual_k2x", "dual_k1x"), ("dual_k2x", "fq_nlms"), ("dual_k2x", "rt_win"), ("dual_k1x", "rls_trunc"), ("dual_k1x", "fq_nlms"),
         ("dual_k1x", "squared_k1x"), ("fix_k1x", "dual_k1x"), ("fix_k2x", "dual_k2x"), ("fix_k1x", "rls_trunc"), ("fix_k2x", "rls_trunc"), ("fix_k2x", "fq_nlms"), ("fix_k2x", "dual_k1x")]
paired = []; PD = {}
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            for A, Bm in PAIRS:
                ga, gb = PI.get((sc, r, nz, A)), PI.get((sc, r, nz, Bm))
                if not ga or not gb: continue
                seeds = [s for s in EVAL if s in ga and s in gb and ga[s]["status"] == "ok" and gb[s]["status"] == "ok"]
                if not seeds: continue
                dd = [ga[s]["avg_nrmse"] - gb[s]["avg_nrmse"] for s in seeds]
                m, lo, hi = boot(dd); oa, ob = ga[seeds[0]]["ops_total"], gb[seeds[0]]["ops_total"]
                row = dict(scenario=sc, rank=r, noise=nz, A=A, B=Bm, n_pairs=len(seeds), A_mean=SM[(sc, r, nz, A)]["avg_nrmse_mean"], B_mean=SM[(sc, r, nz, Bm)]["avg_nrmse_mean"],
                           diff_mean=m, diff_lo=lo, diff_hi=hi, verdict=verdict(lo, hi), seeds_A_better=int(sum(x < 0 for x in dd)),
                           ops_A=oa, ops_B=ob, ops_ratio_B_over_A=ob / oa, mem_A=ga[seeds[0]]["state_floats"], mem_B=gb[seeds[0]]["state_floats"])
                paired.append(row); PD[(sc, r, nz, A, Bm)] = row
wcsv(f"{OUT}/paired_comparisons.csv", paired)

rec = []
for r in RANKS:
    for nz in NOISES:
        for u in UNITS:
            g = PI.get(("abrupt", r, nz, u))
            if not g: continue
            ok = [g[s] for s in sorted(g) if g[s]["status"] == "ok"]
            row = dict(rank=r, noise=nz, method=u, n_seeds=len(ok), n_switches=3 * len(ok))
            for th in CFG["recovery_thresholds"]:
                allv = [x for s in ok for x in json.loads(s[f"recovery_{th}_per_switch"])]
                row[f"rec{th}_mean_censored"] = float(np.mean([SW if x is None else x for x in allv]))
                hits = [x for x in allv if x is not None]
                row[f"rec{th}_median_of_recovered"] = float(np.median(hits)) if hits else None
                row[f"rec{th}_never"] = sum(x is None for x in allv)
            rec.append(row)
wcsv(f"{OUT}/recovery_abrupt.csv", rec)
REC = {(x["rank"], x["noise"], x["method"]): x for x in rec}

gap = []; GP = {}
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            s0, sr = SM[(sc, r, nz, "squared_k1x")]["avg_nrmse_mean"], SM[(sc, r, nz, "rls_trunc")]["avg_nrmse_mean"]
            row = dict(scenario=sc, rank=r, noise=nz, squared_k1x=s0, rls_trunc=sr, gap=s0 - sr)
            for u in ("dual_k1x", "dual_k2x", "fix_k1x", "fix_k2x"):
                x = SM[(sc, r, nz, u)]["avg_nrmse_mean"]; row[u] = x
                row[f"G_{u}"] = (s0 - x) / (s0 - sr) if (s0 - sr) > MARGIN else None
            gap.append(row); GP[(sc, r, nz)] = row
wcsv(f"{OUT}/gap_closure.csv", gap)

def fmt(row): return f"{row['diff_mean']:+.4f} [{row['diff_lo']:+.4f}, {row['diff_hi']:+.4f}]"
def cell(sc, r, A, Bm, rule):
    p = PD[(sc, r, 0.1, A, Bm)]
    ok = (p["diff_hi"] <= MARGIN) if rule == "ni" else (p["diff_hi"] < -MARGIN)
    return dict(scenario=sc, rank=r, A_mean=round(p["A_mean"], 4), B_mean=round(p["B_mean"], 4), diff=fmt(p), n_pairs=p["n_pairs"],
                seeds_A_better=p["seeds_A_better"], ops_A=round(p["ops_A"]), ops_B=round(p["ops_B"]), ops_ratio_B_over_A=round(p["ops_ratio_B_over_A"], 2), pass_=bool(ok))
crit = {}
c1 = [cell(sc, r, "dual_k2x", "rls_trunc", "ni") for sc in ("mixed", "eigdrift") for r in (4, 8) if r in RANKS]
c1d = [cell(sc, 2, "dual_k2x", "rls_trunc", "ni") for sc in ("mixed", "eigdrift")]
n1 = sum(c["pass_"] for c in c1); r4ok = all(c["pass_"] for c in c1 if c["rank"] == 4)
crit["C1_k2r_vs_rls_trunc"] = dict(rule="mixed & eigdrift, ranks 4,8, noise 0.1: dual_k2x - rls_trunc CI upper <= 0.01; PASS 4/4, PARTIAL if both rank-4 cells pass", cells=c1, descriptive_rank2=c1d,
                                   passed=f"PASS (4/4)" if n1 == 4 else (f"PARTIAL ({n1}/4; rank-4 cells pass)" if r4ok else f"FAIL ({n1}/4)"))
c2 = [cell(sc, r, "dual_k2x", "dual_k1x", "ni") for sc in ("rotate_slow", "rotate_fast") for r in RANKS]
n2 = sum(c["pass_"] for c in c2); crit["C2_rotation_k2r_vs_k1r"] = dict(rule="rotate_slow/fast, ranks 2/4/8, noise 0.1: dual_k2x - dual_k1x CI upper <= 0.01; PASS 6/6", cells=c2, passed=("PASS" if n2 == 6 else "FAIL") + f" ({n2}/6)")
c3 = []
for sc in ("rotate_slow", "rotate_fast", "eigdrift", "mixed"):
    for r in RANKS:
        x = cell(sc, r, "dual_k2x", "fq_nlms", "ni"); x["error_noninferior"] = x["pass_"]; x["cheaper"] = x["ops_ratio_B_over_A"] > 1; x["pass_"] = x["error_noninferior"] and x["cheaper"]; c3.append(x)
c3d = [cell("abrupt", r, "dual_k2x", "fq_nlms", "ni") for r in RANKS]
n3 = sum(c["pass_"] for c in c3); n3e = sum(c["error_noninferior"] for c in c3)
crit["C3_k2r_vs_fq_nlms"] = dict(rule="rotate_slow/fast, eigdrift, mixed x ranks 2/4/8, noise 0.1: dual_k2x - fq_nlms CI upper <= 0.01 AND ops(fq)/ops(dual_k2x) > 1; PASS 12/12",
                                 cells=c3, descriptive_abrupt=c3d, error_noninferior_count=f"{n3e}/12", passed=("PASS" if n3 == 12 else "FAIL") + f" ({n3}/12 cells pass both; error non-inferior {n3e}/12)")
for fx, base in (("fix_k1x", "dual_k1x"), ("fix_k2x", "dual_k2x")):
    eff = [cell("mixed", r, fx, base, "better") for r in RANKS]
    for e in eff: p = PD[("mixed", e["rank"], 0.1, fx, base)]; e["ci_upper_below_0"] = bool(p["diff_hi"] < 0)
    saf = [cell(sc, r, fx, base, "ni") for sc in ("rotate_slow", "rotate_fast", "abrupt", "eigdrift") for r in RANKS]
    ne = sum(c["pass_"] for c in eff); ns = sum(c["pass_"] for c in saf)
    vs_rls = [cell("mixed", r, fx, "rls_trunc", "ni") for r in RANKS]
    crit[f"C4_{fx}_vs_{base}"] = dict(rule=f"efficacy: mixed ranks 2/4/8 noise 0.1, {fx} - {base} CI upper < -0.01; safety: rotate_slow/fast, abrupt, eigdrift x ranks, CI upper <= 0.01; CONFIRMED eff 3/3 & safety 12/12; PARTIAL eff>=1 & safety 12/12",
                                      efficacy=eff, safety=saf, descriptive_vs_rls_trunc_mixed=vs_rls, efficacy_count=f"{ne}/3", safety_count=f"{ns}/12",
                                      passed=("CONFIRMED" if ne == 3 and ns == 12 else ("PARTIAL" if ne >= 1 and ns == 12 else "FAIL")) + f" (efficacy {ne}/3, safety {ns}/12)")
crit["descriptive_dual_k1x_vs_rls_trunc"] = [cell(sc, r, "dual_k1x", "rls_trunc", "ni") for sc in ("eigdrift", "mixed") for r in RANKS]
json.dump(dict(eval_tasks_loaded=len(tasks), expected=expected, missing=missing, margin=MARGIN, criteria=crit), open(f"{OUT}/criteria.json", "w"), indent=1)

# ---------------- paper table
order = ["dual_k1x", "dual_k2x", "fix_k1x", "fix_k2x", "squared_k1x", "fq_nlms", "rls_trunc", "rt_win", "static"]
lines = []
for nz in sorted(NOISES, reverse=True):
    lines.append(f"\n### Paper table — noise {nz} ({'primary' if nz == 0.1 else 'secondary, noiseless'}): mean clean nRMSE over 12 eval seeds [95% bootstrap CI]; ops/sample; state floats\n")
    for r in RANKS:
        lines.append(f"\n**Rank {r}**\n\n| Method | " + " | ".join(SCENS) + " | ops/sample | memory (floats) |\n|---|" + "---|" * (len(SCENS) + 2))
        for u in order:
            cells = []
            for sc in SCENS:
                x = SM[(sc, r, nz, u)]
                cells.append("n/a" if x["avg_nrmse_mean"] is None else f"{x['avg_nrmse_mean']:.3f} [{x['ci_lo']:.3f},{x['ci_hi']:.3f}]" + (f" ({x['n_diverged']} div)" if x["n_diverged"] else ""))
            ops = sorted(set(round(SM[(sc, r, nz, u)]["ops_total"]) for sc in SCENS)); mem = sorted(set(SM[(sc, r, nz, u)]["state_floats"] for sc in SCENS))
            os_ = f"{ops[0]:,}" if len(ops) == 1 else f"{ops[0]:,}–{ops[-1]:,}"; ms = f"{mem[0]:,}" if len(mem) == 1 else f"{mem[0]:,}–{mem[-1]:,}"
            lines.append(f"| {LABEL[u]} | " + " | ".join(cells) + f" | {os_} | {ms} |")
open(f"{OUT}/paper_table.md", "w").write("\n".join(lines) + "\n")
pt = [dict(noise=x["noise"], rank=x["rank"], scenario=x["scenario"], method=x["method"], nrmse=x["avg_nrmse_mean"], ci_lo=x["ci_lo"], ci_hi=x["ci_hi"], ops=x["ops_total"],
           adds=x["adds"], mults=x["mults"], squarings=x["squarings"], divs=x["divs"], cmp=x["relu_cmp"], state_floats=x["state_floats"], selected_cfg=x["selected_cfg"]) for x in summ if x["method"] in order]
wcsv(f"{OUT}/paper_table.csv", pt)

# ---------------- consolidated selected curves (mean over seeds)
cur = {}
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            fs = [f"{RAW}/curves_{O.task_tag(sc, r, s, nz)}.npz" for s in EVAL]
            fs = [f for f in fs if os.path.exists(f)]
            if not fs: continue
            zs = [np.load(f) for f in fs]
            for u in UNITS:
                for pre in ("E", "A"):
                    k = f"{pre}|{u}"
                    if all(k in z for z in zs): cur[f"{pre}|{sc}|{r}|{nz}|{u}"] = np.mean([z[k] for z in zs], 0).astype(np.float32)
np.savez_compressed(f"{OUT}/selected_curves_mean.npz", **cur)

# ---------------- plots
PU = ["static", "squared_k1x", "dual_k1x", "dual_k2x", "fix_k1x", "fix_k2x", "fq_nlms", "rls_trunc", "rt_win"]
for nz in NOISES:
    fig, axs = plt.subplots(1, 5, figsize=(22, 4.6), sharey=False)
    for ax, sc in zip(axs, SCENS):
        for u in PU:
            if u == "static": continue
            xs = [SM[(sc, r, nz, u)]["ops_total"] for r in RANKS]; ys = [SM[(sc, r, nz, u)]["avg_nrmse_mean"] for r in RANKS]
            ax.plot(xs, ys, "-", color=COL[u], alpha=0.35, lw=1)
            for r, x_, y_ in zip(RANKS, xs, ys):
                if y_ is not None: ax.scatter(x_, y_, color=COL[u], marker=MARK[r], s=38, label=LABEL[u] if (r == 2) else None, edgecolor="k", lw=0.4)
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_title(f"{sc}, noise {nz}"); ax.set_xlabel("estimated ops / sample (log)"); ax.grid(alpha=0.3, which="both")
    axs[0].set_ylabel("clean nRMSE (mean of 12 eval seeds, log)"); axs[0].legend(fontsize=7, loc="best", title="marker: o r2, s r4, ^ r8", title_fontsize=7)
    fig.tight_layout(); fig.savefig(f"{PL}/pareto_error_vs_ops_noise{nz}.png", dpi=105); plt.close(fig)
# forest plot of primary contrasts
rows = []
for c in crit["C1_k2r_vs_rls_trunc"]["cells"] + crit["C1_k2r_vs_rls_trunc"]["descriptive_rank2"]: rows.append(("C1 k2r−RLS", c["scenario"], c["rank"], "dual_k2x", "rls_trunc"))
for c in crit["C2_rotation_k2r_vs_k1r"]["cells"]: rows.append(("C2 k2r−k1r", c["scenario"], c["rank"], "dual_k2x", "dual_k1x"))
for c in crit["C3_k2r_vs_fq_nlms"]["cells"]: rows.append(("C3 k2r−fqNLMS", c["scenario"], c["rank"], "dual_k2x", "fq_nlms"))
for fx, base in (("fix_k1x", "dual_k1x"), ("fix_k2x", "dual_k2x")):
    for sc in ("mixed", "rotate_slow", "rotate_fast", "abrupt", "eigdrift"):
        for r in RANKS: rows.append((f"C4 {fx}−{base}", sc, r, fx, base))
fig, ax = plt.subplots(figsize=(8, 0.22 * len(rows) + 1.2))
for i, (lab, sc, r, A, Bm) in enumerate(rows):
    p = PD[(sc, r, 0.1, A, Bm)]; y = len(rows) - i
    col = "C2" if p["diff_hi"] <= MARGIN else "C3"
    ax.plot([p["diff_lo"], p["diff_hi"]], [y, y], color=col, lw=2); ax.plot(p["diff_mean"], y, "o", color=col, ms=4)
ax.set_yticks([len(rows) - i for i in range(len(rows))]); ax.set_yticklabels([f"{a} | {b} r{c}" for a, b, c, _, _ in rows], fontsize=6)
ax.axvline(0, color="k", lw=0.8); ax.axvline(MARGIN, color="k", ls=":", lw=0.8); ax.axvline(-MARGIN, color="k", ls=":", lw=0.8)
ax.set_xlabel("paired Δ nRMSE (A − B), mean and 95% bootstrap CI, noise 0.1 (green: CI upper ≤ +0.01)"); ax.grid(alpha=0.3, axis="x")
fig.tight_layout(); fig.savefig(f"{PL}/forest_primary_contrasts_noise0.1.png", dpi=110); plt.close(fig)
for sc in ("mixed", "eigdrift", "rotate_fast", "abrupt"):
    fig, axs = plt.subplots(1, 3, figsize=(16, 4.2))
    for ax, r in zip(axs, RANKS):
        for u in ["squared_k1x", "dual_k1x", "dual_k2x", "fix_k1x", "fix_k2x", "fq_nlms", "rls_trunc", "rt_win"]:
            k = f"E|{sc}|{r}|0.1|{u}"
            if k in cur: ax.plot((np.arange(len(cur[k])) + 0.5) * BLK, np.sqrt(cur[k]), color=COL[u], lw=1.2, label=LABEL[u])
        ax.set_yscale("log"); ax.set_title(f"{sc}, rank {r}, noise 0.1"); ax.set_xlabel("stream sample"); ax.grid(alpha=0.3, which="both")
    axs[0].set_ylabel(f"clean nRMSE ({BLK}-sample blocks, mean over seeds)"); axs[-1].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(f"{PL}/curves_{sc}_noise0.1.png", dpi=105); plt.close(fig)
fig, axs = plt.subplots(1, 2, figsize=(13, 4.2))
us = ["squared_k1x", "dual_k1x", "dual_k2x", "fix_k1x", "fix_k2x", "fq_nlms", "rls_trunc", "rt_win"]
for ax, th in zip(axs, CFG["recovery_thresholds"]):
    for q, u in enumerate(us):
        for j, r in enumerate(RANKS):
            x = REC[(r, 0.1, u)]
            ax.bar(j + q * 0.1 - 0.35, x[f"rec{th}_mean_censored"], 0.1, color=COL[u], label=LABEL[u] if j == 0 else None)
    ax.set_xticks(range(len(RANKS))); ax.set_xticklabels([f"rank {r}" for r in RANKS]); ax.set_title(f"abrupt, noise 0.1: recovery to nRMSE <= {th} (censored at {SW})"); ax.set_ylabel("samples (mean over 36 switches)")
axs[0].legend(fontsize=7); fig.tight_layout(); fig.savefig(f"{PL}/recovery_abrupt_noise0.1.png", dpi=105); plt.close(fig)
fig, ax = plt.subplots(figsize=(11, 4.5)); lab = []
for j, (sc, r, nz) in enumerate([(sc, r, nz) for sc in ("eigdrift", "mixed") for r in RANKS for nz in NOISES]):
    g = GP[(sc, r, nz)]
    for q, u in enumerate(("dual_k1x", "dual_k2x", "fix_k1x", "fix_k2x")):
        v = g[f"G_{u}"]
        if v is not None: ax.bar(j + q * 0.2 - 0.3, v, 0.2, color=COL[u], label=LABEL[u] if j == 0 else None)
    lab.append(f"{sc[:3]} r{r}\nn{nz}")
ax.axhline(1, color="k", lw=0.8); ax.axhline(0.8, color="k", ls=":", lw=0.8); ax.set_xticks(range(len(lab))); ax.set_xticklabels(lab, fontsize=7)
ax.set_ylabel("gap to RLS-trunc closed (vs orig squared NLMS)"); ax.legend(fontsize=7); ax.grid(alpha=0.3, axis="y"); fig.tight_layout(); fig.savefig(f"{PL}/gap_closure.png", dpi=105); plt.close(fig)
print("analysis done; missing tasks:", len(missing))
for k, v in crit.items():
    if isinstance(v, dict): print(k, "->", v["passed"])

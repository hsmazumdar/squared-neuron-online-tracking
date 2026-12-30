#!/usr/bin/env python3
"""Exp04 analysis: selection on tuning seeds (2000-2002), per-seed/summary/paired/recovery/trade-off CSVs, plots, report tables."""
import os, json, glob, csv, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import oadapt4 as OA

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
CFG = OA.CFG; G = CFG["grids"]; RAW = "results/raw"; OUT = "results"; PL = "results/plots"; os.makedirs(PL, exist_ok=True)
T = CFG["stream_len"]; BLK = CFG["block"]; SW = CFG["switch_every"]; MARGIN = CFG["tie_margin_nrmse"]
SCENS = CFG["scenarios"]; RANKS = CFG["ranks"]; NOISES = CFG["noise_levels"]; EVAL = CFG["eval_seeds"]; TUNE = CFG["tuning_seeds"]
if os.environ.get("A_RANKS"):   # partial-data test mode only (writes to results/partial_test)
    RANKS = [int(x) for x in os.environ["A_RANKS"].split(",")]; OUT = "results/partial_test"; PL = OUT + "/plots"; os.makedirs(PL, exist_ok=True)

# analysis units: name -> (family, cfg filter)
UNITS = {}
for f in ("static", "squared_k1x", "squared_k2x", "frozen", "fq_nlms", "relu", "rls_full", "rls_trunc"): UNITS[f] = (f, lambda c: True)
UNITS["tworate"] = ("tworate", lambda c: True)
for P in G["tworate_P"]: UNITS[f"tworate_P{P}"] = ("tworate", (lambda P: lambda c: c["P"] == P)(P))
UNITS["tworate_acc"] = ("tworate_acc", lambda c: True)
for P in G["tworate_acc_P"]: UNITS[f"tworate_acc_P{P}"] = ("tworate_acc", (lambda P: lambda c: c["P"] == P)(P))
UNITS["tworate_accsum"] = ("tworate_accsum", lambda c: True)
for P in CFG["grids_accsum"]["P"]: UNITS[f"tworate_accsum_P{P}"] = ("tworate_accsum", (lambda P: lambda c: c["P"] == P)(P))
UNITS["rt_win"] = ("rt_win", lambda c: True)
for R in G["window_R"]: UNITS[f"rt_win_R{R}"] = ("rt_win", (lambda R: lambda c: c["R"] == R)(R))
MAIN = ["static", "relu", "squared_k1x", "squared_k2x", "tworate", "tworate_acc", "tworate_accsum", "frozen", "fq_nlms", "rls_trunc", "rls_full", "rt_win"]
LABEL = dict(static="static burn-in fit", relu="ReLU MLP (NLMS)", squared_k1x="squared k=r NLMS", squared_k2x="squared k=2r NLMS",
             tworate="two-rate squared (best P)", tworate_acc="two-rate, accumulated W grad (block mean)", tworate_accsum="two-rate, accumulated W grad (block sum)", frozen="frozen-projection (a,v,c adapt)",
             fq_nlms="full-quadratic NLMS", rls_trunc="RLS full-quad + rank-k trunc", rls_full="RLS full quadratic", rt_win="best sliding-window rank-trunc ridge")
COL = dict(static="0.5", relu="C4", squared_k1x="C3", squared_k2x="C1", tworate="C5", tworate_acc="C7", tworate_accsum="C9", frozen="C6", fq_nlms="k", rls_trunc="C2", rls_full="C8", rt_win="C0")

tasks = {}
for f in glob.glob(f"{RAW}/task_*.json"):
    o = json.load(open(f)); tasks[(o["scenario"], o["rank"], o["seed"], o["noise"])] = o
expected = len(SCENS) * len(RANKS) * len(NOISES) * (len(EVAL) + len(TUNE))
n_accsum = 0
for f in glob.glob("results/raw_accsum/task_*.json"):
    o = json.load(open(f)); key = (o["scenario"], o["rank"], o["seed"], o["noise"])
    if key in tasks: tasks[key]["methods"].update(o["methods"]); n_accsum += 1
print(f"tasks loaded {len(tasks)}/{expected}; accsum supplementary tasks merged {n_accsum}")
for k_ in list(tasks):
    if "tworate_accsum" not in tasks[k_]["methods"]: print("WARNING missing accsum", k_)
def wcsv(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, keys); w.writeheader(); [w.writerow(r) for r in rows]

# ---------------- selection
sel = {}; sel_rows = []
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            tt = [tasks.get((sc, r, s, nz)) for s in TUNE]
            if any(t is None for t in tt): continue
            for u, (fam, flt) in UNITS.items():
                lst = tt[0]["methods"][fam]; idx = [i for i, c in enumerate(lst) if flt(c["cfg"])]
                if not idx: continue
                scores = []
                for i in idx:
                    v = [t["methods"][fam][i]["obs_mse"] for t in tt]
                    scores.append(np.mean(v) if all(x is not None for x in v) else np.inf)
                j = int(np.argmin(scores)); i = idx[j]; sel[(sc, r, nz, u)] = i
                cf = lst[i]["cfg"]
                edges = []
                for key in cf:
                    vals = sorted(set(lst[q]["cfg"][key] for q in idx))
                    if len(vals) > 1 and cf[key] in (vals[0], vals[-1]): edges.append(key)
                sel_rows.append(dict(scenario=sc, rank=r, noise=nz, unit=u, family=fam, cfg=json.dumps(cf), cfg_index=i, n_configs=len(idx),
                                     tuning_obs_mse=scores[j], n_configs_diverged_on_tuning=int(np.sum(~np.isfinite(scores))),
                                     at_grid_edge=";".join(edges)))
wcsv(f"{OUT}/selected_hparams.csv", sel_rows)

# ---------------- per-seed
per = []; div_rows = []
for (sc, r, s, nz), o in sorted(tasks.items()):
    if s not in EVAL: continue
    for u, (fam, flt) in UNITS.items():
        if (sc, r, nz, u) not in sel: continue
        i = sel[(sc, r, nz, u)]; res = o["methods"][fam][i]; cost = OA.method_cost(fam, r, res["cfg"])
        row = dict(scenario=sc, rank=r, noise=nz, seed=s, unit=u, family=fam, cfg=json.dumps(res["cfg"]), status="diverged" if res["diverged"] else "ok",
                   avg_nrmse=res["avg_nrmse"], q1_nrmse=res["quarter_nrmse"][0], q2_nrmse=res["quarter_nrmse"][1], q3_nrmse=res["quarter_nrmse"][2], q4_nrmse=res["quarter_nrmse"][3],
                   mean_angle_deg=res.get("mean_angle_deg"), final_quarter_angle_deg=res.get("final_quarter_angle_deg"), deployed_params=OA.deployed_params(fam, r),
                   **{k: cost[k] for k in ("adds", "mults", "squarings", "divs", "relu_cmp", "ops_total", "state_floats", "cost_strategy")})
        if sc == "abrupt" and not res["diverged"]:
            for th in CFG["recovery_thresholds"]:
                v = res["recovery"][str(th)]
                row[f"recovery_{th}_mean_censored"] = float(np.mean([SW if x is None else x for x in v])); row[f"recovery_{th}_never"] = sum(x is None for x in v)
                row[f"recovery_{th}_per_switch"] = json.dumps(v)
        per.append(row)
for (sc, r, s, nz), o in sorted(tasks.items()):
    for fam, lst in o["methods"].items():
        for j, rr in enumerate(lst):
            if rr["diverged"]: div_rows.append(dict(scenario=sc, rank=r, noise=nz, seed=s, family=fam, cfg=json.dumps(rr["cfg"]), seed_set="tuning" if s in TUNE else "eval"))
wcsv(f"{OUT}/per_seed.csv", per); wcsv(f"{OUT}/diverged_configs.csv", div_rows if div_rows else [dict(note="no diverged configs")])

# ---------------- bootstrap helpers
rng = np.random.default_rng(CFG["bootstrap_seed"]); NB = CFG["bootstrap_resamples"]
def boot(x):
    x = np.asarray(x, float); n = len(x)
    if n == 0: return None, None, None
    bm = x[rng.integers(0, n, (NB, n))].mean(1)
    return float(x.mean()), float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))
def verdict(lo, hi, m=MARGIN):
    if hi < -m: return "A better (beyond margin)"
    if lo > m: return "A worse (beyond margin)"
    if lo >= -m and hi <= m: return "equivalent within margin"
    if hi < 0: return "A better (CI overlaps margin)"
    if lo > 0: return "A worse (CI overlaps margin)"
    return "inconclusive"
PI = {}
for p in per: PI.setdefault((p["scenario"], p["rank"], p["noise"], p["unit"]), {})[p["seed"]] = p

# ---------------- summary
summ = []
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            for u in UNITS:
                g = PI.get((sc, r, nz, u))
                if not g: continue
                ok = [p for p in g.values() if p["status"] == "ok"]; mn, lo, hi = boot([p["avg_nrmse"] for p in ok])
                g0 = next(iter(g.values()))
                row = dict(scenario=sc, rank=r, noise=nz, unit=u, n_seeds=len(g), n_ok=len(ok), cfg_selected=g0["cfg"],
                           avg_nrmse_mean=mn, avg_nrmse_ci_lo=lo, avg_nrmse_ci_hi=hi,
                           avg_nrmse_sd=float(np.std([p["avg_nrmse"] for p in ok], ddof=1)) if len(ok) > 1 else None,
                           avg_nrmse_max=float(max(p["avg_nrmse"] for p in ok)) if ok else None,
                           q4_nrmse_mean=float(np.mean([p["q4_nrmse"] for p in ok])) if ok else None,
                           mean_angle_deg=float(np.mean([p["mean_angle_deg"] for p in ok])) if ok and ok[0]["mean_angle_deg"] is not None else None,
                           deployed_params=g0["deployed_params"], **{k: g0[k] for k in ("adds", "mults", "squarings", "divs", "relu_cmp", "ops_total", "state_floats", "cost_strategy")})
                summ.append(row)
wcsv(f"{OUT}/summary.csv", summ)
SM = {(x["scenario"], x["rank"], x["noise"], x["unit"]): x for x in summ}

# ---------------- recovery (abrupt)
recov = []
for r in RANKS:
    for nz in NOISES:
        for u in UNITS:
            g = PI.get(("abrupt", r, nz, u))
            if not g: continue
            ok = [p for p in g.values() if p["status"] == "ok"]
            row = dict(rank=r, noise=nz, unit=u, n_seeds=len(ok), n_switches=3 * len(ok), cfg_selected=next(iter(g.values()))["cfg"])
            for th in CFG["recovery_thresholds"]:
                mn, lo, hi = boot([p[f"recovery_{th}_mean_censored"] for p in ok])
                row[f"rec_{th}_mean"] = mn; row[f"rec_{th}_ci_lo"] = lo; row[f"rec_{th}_ci_hi"] = hi
                row[f"rec_{th}_never"] = int(sum(p[f"recovery_{th}_never"] for p in ok))
            recov.append(row)
wcsv(f"{OUT}/recovery_abrupt.csv", recov)

# ---------------- paired comparisons (A - B on avg nRMSE; negative = A better)
COMPS = [("squared_k1x", b) for b in ("rls_trunc", "rt_win", "fq_nlms", "rls_full", "relu")] + \
        [("squared_k2x", b) for b in ("rls_trunc", "fq_nlms", "squared_k1x")] + \
        [("tworate", b) for b in ("squared_k1x", "rls_trunc", "rt_win", "fq_nlms")] + \
        [("tworate_acc", b) for b in ("tworate", "squared_k1x")] + \
        [("tworate_accsum", b) for b in ("squared_k1x", "tworate", "rls_trunc", "fq_nlms")] + \
        [("frozen", b) for b in ("squared_k1x", "tworate", "rls_trunc", "fq_nlms")] + \
        [("fq_nlms", b) for b in ("rls_trunc", "rt_win")] + \
        [(f"tworate_P{P}", "squared_k1x") for P in G["tworate_P"]]
pairs = []
for A, Bn in COMPS:
    for sc in SCENS:
        for r in RANKS:
            for nz in NOISES:
                a_, b_ = PI.get((sc, r, nz, A)), PI.get((sc, r, nz, Bn))
                if not a_ or not b_: continue
                seeds = [s for s in a_ if s in b_ and a_[s]["status"] == "ok" and b_[s]["status"] == "ok"]
                if len(seeds) < 2: continue
                mn, lo, hi = boot([a_[s]["avg_nrmse"] - b_[s]["avg_nrmse"] for s in seeds])
                oa, ob = next(iter(a_.values()))["ops_total"], next(iter(b_.values()))["ops_total"]
                row = dict(A=A, B=Bn, scenario=sc, rank=r, noise=nz, n_pairs=len(seeds), A_nrmse=SM[(sc, r, nz, A)]["avg_nrmse_mean"], B_nrmse=SM[(sc, r, nz, Bn)]["avg_nrmse_mean"],
                           diff_mean=mn, ci_lo=lo, ci_hi=hi, verdict=verdict(lo, hi), A_better_seeds=int(sum(a_[s]["avg_nrmse"] < b_[s]["avg_nrmse"] for s in seeds)),
                           A_ops=oa, B_ops=ob, ops_ratio_B_over_A=ob / oa,
                           A_mem=next(iter(a_.values()))["state_floats"], B_mem=next(iter(b_.values()))["state_floats"])
                if sc == "abrupt":
                    for th in CFG["recovery_thresholds"]:
                        m2, l2, h2 = boot([a_[s][f"recovery_{th}_mean_censored"] - b_[s][f"recovery_{th}_mean_censored"] for s in seeds])
                        row[f"rec_{th}_diff"] = m2; row[f"rec_{th}_ci_lo"] = l2; row[f"rec_{th}_ci_hi"] = h2
                pairs.append(row)
wcsv(f"{OUT}/paired_comparisons.csv", pairs)
PR = {(p["A"], p["B"], p["scenario"], p["rank"], p["noise"]): p for p in pairs}

# ---------------- two-rate trade-off vs P + gap closure
trade = []
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            base = SM.get((sc, r, nz, "squared_k1x"))
            if not base: continue
            for P in G["tworate_P"]:
                u = f"tworate_P{P}"; s_ = SM[(sc, r, nz, u)]; pc = PR.get((u, "squared_k1x", sc, r, nz))
                trade.append(dict(scenario=sc, rank=r, noise=nz, P=P, cfg=s_["cfg_selected"], nrmse=s_["avg_nrmse_mean"], ci_lo=s_["avg_nrmse_ci_lo"], ci_hi=s_["avg_nrmse_ci_hi"],
                                  ops_total=s_["ops_total"], sq_k1x_nrmse=base["avg_nrmse_mean"], sq_k1x_ops=base["ops_total"],
                                  diff_vs_sq=pc["diff_mean"], diff_ci_lo=pc["ci_lo"], diff_ci_hi=pc["ci_hi"], within_0p01_of_sq=bool(pc["ci_hi"] <= MARGIN),
                                  fq_nlms_nrmse=SM[(sc, r, nz, "fq_nlms")]["avg_nrmse_mean"], rls_trunc_nrmse=SM[(sc, r, nz, "rls_trunc")]["avg_nrmse_mean"],
                                  frozen_nrmse=SM[(sc, r, nz, "frozen")]["avg_nrmse_mean"]))
            for P in CFG["grids_accsum"]["P"]:
                s_ = SM[(sc, r, nz, f"tworate_accsum_P{P}")]
                trade.append(dict(scenario=sc, rank=r, noise=nz, P=P, variant="accumulated block-sum", cfg=s_["cfg_selected"], nrmse=s_["avg_nrmse_mean"], ci_lo=s_["avg_nrmse_ci_lo"], ci_hi=s_["avg_nrmse_ci_hi"], ops_total=s_["ops_total"]))
            for P in G["tworate_acc_P"]:
                s_ = SM[(sc, r, nz, f"tworate_acc_P{P}")]
                trade.append(dict(scenario=sc, rank=r, noise=nz, P=P, variant="accumulated block-mean", cfg=s_["cfg_selected"], nrmse=s_["avg_nrmse_mean"], ci_lo=s_["avg_nrmse_ci_lo"], ci_hi=s_["avg_nrmse_ci_hi"], ops_total=s_["ops_total"]))
for t_ in trade: t_.setdefault("variant", "single-step (main)")
wcsv(f"{OUT}/tworate_tradeoff.csv", trade)
gap = []
for sc in ("eigdrift", "mixed", "rotate_slow", "rotate_fast", "abrupt"):
    for r in RANKS:
        for nz in NOISES:
            q = lambda u: SM[(sc, r, nz, u)]["avg_nrmse_mean"]
            g_rls = q("squared_k1x") - q("rls_trunc"); g_fq = q("squared_k1x") - q("fq_nlms")
            gap.append(dict(scenario=sc, rank=r, noise=nz, sq_k1x=q("squared_k1x"), tworate=q("tworate"), tworate_P=json.loads(SM[(sc, r, nz, "tworate")]["cfg_selected"])["P"],
                            tworate_acc=q("tworate_acc"), tworate_accsum=q("tworate_accsum"), tworate_accsum_P=json.loads(SM[(sc, r, nz, "tworate_accsum")]["cfg_selected"])["P"], frozen=q("frozen"), sq_k2x=q("squared_k2x"), rls_trunc=q("rls_trunc"), fq_nlms=q("fq_nlms"), rt_win=q("rt_win"),
                            gap_sq_minus_rls_trunc=g_rls, frac_gap_closed_vs_rls_trunc=(q("squared_k1x") - q("tworate")) / g_rls if g_rls > MARGIN else None,
                            gap_sq_minus_fq=g_fq, frac_gap_closed_vs_fq=(q("squared_k1x") - q("tworate")) / g_fq if g_fq > MARGIN else None,
                            frozen_frac_gap_closed_vs_rls_trunc=(q("squared_k1x") - q("frozen")) / g_rls if g_rls > MARGIN else None))
wcsv(f"{OUT}/gap_closure.csv", gap)

# ---------------- matched-error: squared vs fq_nlms op ratio
mt = []
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            for A in ("squared_k1x", "tworate", "frozen"):
                p = PR.get((A, "fq_nlms", sc, r, nz)) if A != "frozen" else PR.get(("frozen", "fq_nlms", sc, r, nz))
                if p: mt.append(dict(A=A, scenario=sc, rank=r, noise=nz, A_nrmse=p["A_nrmse"], fq_nrmse=p["B_nrmse"], diff=p["diff_mean"], ci_lo=p["ci_lo"], ci_hi=p["ci_hi"],
                                     verdict=p["verdict"], A_ops=p["A_ops"], fq_ops=p["B_ops"], fq_over_A_ops=p["ops_ratio_B_over_A"], A_mem=p["A_mem"], fq_mem=p["B_mem"]))
wcsv(f"{OUT}/matched_error_vs_fq_nlms.csv", mt)

# ---------------- plots
def curve(sc, r, nz, u, seeds=EVAL):
    fam = UNITS[u][0]; i = sel[(sc, r, nz, u)]; cs = []
    rd = "results/raw_accsum" if fam == "tworate_accsum" else RAW
    for s in seeds:
        z = np.load(f"{rd}/curves_{OA.task_tag(sc, r, s, nz)}.npz"); cs.append(z[f"E|{fam}|{i}"])
    return np.mean(cs, 0)
def smooth(v, w=4): return np.sqrt(np.convolve(v, np.ones(w) / w, mode="same"))
SHOW = ["squared_k1x", "tworate", "tworate_accsum", "frozen", "fq_nlms", "rls_trunc", "rt_win", "squared_k2x"]
xs = (np.arange(T // BLK) + 0.5) * BLK
for nz in NOISES:
    fig, ax = plt.subplots(3, len(RANKS), figsize=(16, 11), sharex=True, squeeze=False)
    for i, sc in enumerate(("abrupt", "eigdrift", "mixed")):
        for j, r in enumerate(RANKS):
            a_ = ax[i, j]
            for u in SHOW:
                if (sc, r, nz, u) in sel: a_.plot(xs, smooth(curve(sc, r, nz, u)), color=COL[u], lw=1.1, label=LABEL[u])
            if sc == "abrupt":
                for s_ in range(SW, T, SW): a_.axvline(s_, color="0.6", ls=":")
            else:
                a_.axvline(4000, color="0.6", ls=":"); a_.text(4050, 0.9, "lambda_1 = 0", fontsize=7)
            a_.set_yscale("log"); a_.set_ylim(3e-3, 1.5); a_.set_title(f"{sc}, rank {r}, noise {nz}"); a_.grid(alpha=0.3)
            if i == 2: a_.set_xlabel("stream sample")
            if j == 0: a_.set_ylabel("rolling clean nRMSE (200-sample, mean of 12 seeds)")
    ax[0, 0].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(f"{PL}/rolling_nrmse_switch_signflip_noise{nz}.png", dpi=110); plt.close(fig)
# Pareto
MK = dict(static="x", relu="v", squared_k1x="o", squared_k2x="s", tworate="D", tworate_acc="d", tworate_accsum="p", frozen="P", fq_nlms="*", rls_trunc="^", rls_full=">", rt_win="h")
for nz in NOISES:
    fig, ax = plt.subplots(len(RANKS), len(SCENS), figsize=(22, 12), squeeze=False)
    for j, sc in enumerate(SCENS):
        for i, r in enumerate(RANKS):
            a_ = ax[i, j]
            for u in MAIN:
                s_ = SM.get((sc, r, nz, u))
                if s_ and s_["avg_nrmse_mean"] is not None:
                    a_.scatter(s_["ops_total"], s_["avg_nrmse_mean"], color=COL[u], marker=MK[u], s=60, label=LABEL[u], zorder=3)
            px = [SM[(sc, r, nz, f"tworate_P{P}")]["ops_total"] for P in G["tworate_P"]]; py = [SM[(sc, r, nz, f"tworate_P{P}")]["avg_nrmse_mean"] for P in G["tworate_P"]]
            a_.plot(px, py, color=COL["tworate"], lw=0.8, alpha=0.7)
            for P, x_, y_ in zip(G["tworate_P"], px, py): a_.annotate(f"P{P}", (x_, y_), fontsize=6, color=COL["tworate"])
            rx = [SM[(sc, r, nz, f"rt_win_R{R}")]["ops_total"] for R in G["window_R"]]; ry = [SM[(sc, r, nz, f"rt_win_R{R}")]["avg_nrmse_mean"] for R in G["window_R"]]
            a_.plot(rx, ry, color=COL["rt_win"], lw=0.8, alpha=0.7, marker=".")
            for R, x_, y_ in zip(G["window_R"], rx, ry): a_.annotate(f"R{R}", (x_, y_), fontsize=6, color=COL["rt_win"])
            a_.set_xscale("log"); a_.set_yscale("log"); a_.set_title(f"{sc}, rank {r}"); a_.grid(alpha=0.3, which="both")
            if i == len(RANKS) - 1: a_.set_xlabel("arithmetic ops per update (estimate)")
            if j == 0: a_.set_ylabel("mean clean nRMSE (12 seeds)")
    h, l = ax[0, 0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=6, fontsize=9)
    fig.suptitle(f"exp04 error vs update cost, noise {nz} (lines: two-rate P grid, window R grid)"); fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    fig.savefig(f"{PL}/pareto_error_vs_ops_noise{nz}.png", dpi=100); plt.close(fig)
# error vs P
fig, ax = plt.subplots(len(NOISES), len(SCENS), figsize=(22, 8.5), squeeze=False)
for i, nz in enumerate(NOISES):
    for j, sc in enumerate(SCENS):
        a_ = ax[i, j]
        for k_, r in enumerate(RANKS):
            c_ = f"C{k_}"
            ys = [SM[(sc, r, nz, f"tworate_P{P}")]["avg_nrmse_mean"] for P in G["tworate_P"]]
            a_.plot(G["tworate_P"], ys, "o-", color=c_, label=f"two-rate single-step r={r}")
            pa = CFG["grids_accsum"]["P"]; a_.plot(pa, [SM[(sc, r, nz, f"tworate_accsum_P{P}")]["avg_nrmse_mean"] for P in pa], "s--", color=c_, alpha=0.6, ms=4, label=f"two-rate block-sum r={r}")
            a_.axhline(SM[(sc, r, nz, "squared_k1x")]["avg_nrmse_mean"], color=c_, ls="--", lw=0.8)
            a_.axhline(SM[(sc, r, nz, "fq_nlms")]["avg_nrmse_mean"], color=c_, ls=":", lw=0.8)
            a_.axhline(SM[(sc, r, nz, "frozen")]["avg_nrmse_mean"], color=c_, ls="-.", lw=0.6)
        a_.set_xscale("log", base=2); a_.set_yscale("log"); a_.set_title(f"{sc}, noise {nz}"); a_.grid(alpha=0.3, which="both")
        if i == len(NOISES) - 1: a_.set_xlabel("W-update period P (samples)")
        if j == 0: a_.set_ylabel("mean clean nRMSE")
ax[0, 0].legend(fontsize=7, title="dashed: sq NLMS, dotted: fq-NLMS, dash-dot: frozen", title_fontsize=6)
fig.tight_layout(); fig.savefig(f"{PL}/tworate_error_vs_P.png", dpi=100); plt.close(fig)

# ---------------- report tables
def f3(x): return "-" if x is None else f"{x:.3f}"
L = []
for r in [x for x in (2, 8) if x in RANKS]:
    for nz in NOISES:
        L.append(f"\n### Rank {r}, noise {nz}: mean clean nRMSE [95% bootstrap CI] over 12 eval seeds; ops/update (adds/mults/squarings/divs/ReLU cmp); state floats\n")
        L.append("| method | " + " | ".join(SCENS) + " | ops/update (a/m/s/d/r) | memory | ")
        L.append("|---" * (len(SCENS) + 3) + "|")
        for u in MAIN:
            cells = []
            for sc in SCENS:
                s_ = SM.get((sc, r, nz, u)); cells.append("-" if not s_ else f"{f3(s_['avg_nrmse_mean'])} [{f3(s_['avg_nrmse_ci_lo'])}, {f3(s_['avg_nrmse_ci_hi'])}]")
            s0 = SM[("rotate_fast", r, nz, u)]
            opsc = f"{s0['ops_total']:.0f} ({s0['adds']:.0f}/{s0['mults']:.0f}/{s0['squarings']:.0f}/{s0['divs']:.2f}/{s0['relu_cmp']:.0f})"
            if u in ("tworate", "tworate_acc", "tworate_accsum", "rt_win"): opsc += " (rotate_fast cfg; varies by scenario)"
            L.append(f"| {LABEL[u]} | " + " | ".join(cells) + f" | {opsc} | {s0['state_floats']:.0f} |")
open(f"{OUT}/report_tables.md", "w").write("\n".join(L) + "\n")
dec = dict(n_tasks=len(tasks), expected=expected, n_diverged_configs=len(div_rows),
           n_eval_rows_diverged=sum(p["status"] != "ok" for p in per))
json.dump(dec, open(f"{OUT}/decision_inputs.json", "w"), indent=1)
print(json.dumps(dec))

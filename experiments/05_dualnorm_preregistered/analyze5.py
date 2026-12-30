#!/usr/bin/env python3
"""Exp05 analysis: selection on tuning seeds (3000-3002) only; per-seed, summary, paired, recovery, gap closure, preregistered criteria, paper table, plots."""
import os, json, glob, csv, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import oadapt5 as O
OB = O.OB
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
CFG = O.CFG; T = CFG["stream_len"]; BLK = CFG["block"]; SW = CFG["switch_every"]; MARGIN = CFG["tie_margin_nrmse"]
SCENS = CFG["scenarios"]; RANKS = CFG["ranks"]; NOISES = CFG["noise_levels"]; EVAL = CFG["eval_seeds"]; TUNE = CFG["tuning_seeds"]
RAW = "results/raw"; OUT = "results"; PL = "results/plots"
if os.environ.get("A_RANKS"):   # partial-data test mode only (writes to results/partial_test, deleted afterwards)
    RANKS = [int(x) for x in os.environ["A_RANKS"].split(",")]; OUT = "results/partial_test"; PL = OUT + "/plots"
    EVAL = [s for s in EVAL if all(os.path.exists(f"{RAW}/task_{O.task_tag(sc, r, s, nz)}.json") for sc in SCENS for r in RANKS for nz in NOISES)]
os.makedirs(PL, exist_ok=True)
UNITS = ["static", "squared_k1x", "dual_k1x", "dual_k2x", "fix_resid", "fix_random", "frozen", "fq_nlms", "rls_trunc", "rls_full", "rt_win"]
LABEL = dict(static="static", squared_k1x="squared NLMS (orig)", dual_k1x="dual-norm squared k=r", dual_k2x="dual-norm squared k=2r",
             fix_resid="dual-norm + reseed (resid tracker)", fix_random="dual-norm + reseed (random)", frozen="frozen projections",
             fq_nlms="full-quadratic NLMS", rls_trunc="RLS + rank-k trunc", rls_full="RLS full quadratic", rt_win="best sliding window")
COL = dict(static="0.5", squared_k1x="C3", dual_k1x="C5", dual_k2x="C1", fix_resid="C9", fix_random="C7", frozen="C6", fq_nlms="k", rls_trunc="C2", rls_full="C8", rt_win="C0")
MARK = {2: "o", 4: "s", 8: "^"}

tasks = {}
for f in glob.glob(f"{RAW}/task_*.json"):
    o = json.load(open(f)); tasks[(o["scenario"], o["rank"], o["seed"], o["noise"])] = o
expected = len(SCENS) * len(RANKS) * len(NOISES) * (len(EVAL) + len(TUNE))
print(f"tasks loaded {len(tasks)}/{expected}")
missing = [(sc, r, s, nz) for sc in SCENS for r in RANKS for s in TUNE + EVAL for nz in NOISES if (sc, r, s, nz) not in tasks]
def wcsv(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, keys); w.writeheader(); [w.writerow(r) for r in rows]

# ---------------- selection (tuning seeds only)
sel = {}; sel_rows = []
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            tt = [tasks.get((sc, r, s, nz)) for s in TUNE]
            if any(t is None for t in tt): continue
            for u in UNITS:
                lst = tt[0]["methods"][u]; scores = []
                for i in range(len(lst)):
                    v = [t["methods"][u][i]["obs_mse"] for t in tt]
                    scores.append(np.mean(v) if all(x is not None for x in v) else np.inf)
                i = int(np.argmin(scores)); sel[(sc, r, nz, u)] = i; cf = lst[i]["cfg"]; edges = []
                for key in cf:
                    vals = sorted(set(x["cfg"][key] for x in lst))
                    if len(vals) > 1 and cf[key] in (vals[0], vals[-1]): edges.append(key)
                sel_rows.append(dict(scenario=sc, rank=r, noise=nz, method=u, cfg=json.dumps(cf), cfg_index=i, n_configs=len(lst), tuning_obs_mse=scores[i],
                                     n_configs_diverged_on_tuning=int(np.sum(~np.isfinite(scores))), at_grid_edge=";".join(edges)))
wcsv(f"{OUT}/selected_hparams.csv", sel_rows)

# ---------------- per-seed
per = []; div_rows = []
for (sc, r, s, nz), o in sorted(tasks.items()):
    for u, lst in o["methods"].items():
        for rr in lst:
            if rr["diverged"]: div_rows.append(dict(scenario=sc, rank=r, noise=nz, seed=s, method=u, cfg=json.dumps(rr["cfg"]), seed_set="tuning" if s in TUNE else "eval"))
    if s not in EVAL: continue
    for u in UNITS:
        if (sc, r, nz, u) not in sel: continue
        res = o["methods"][u][sel[(sc, r, nz, u)]]; cost = O.method_cost5(u, r, res["cfg"])
        row = dict(scenario=sc, rank=r, noise=nz, seed=s, method=u, cfg=json.dumps(res["cfg"]), status="diverged" if res["diverged"] else "ok",
                   avg_nrmse=res["avg_nrmse"], q1_nrmse=res["quarter_nrmse"][0], q2_nrmse=res["quarter_nrmse"][1], q3_nrmse=res["quarter_nrmse"][2], q4_nrmse=res["quarter_nrmse"][3],
                   mean_angle_deg=res.get("mean_angle_deg"), final_quarter_angle_deg=res.get("final_quarter_angle_deg"), n_reseeds=res.get("n_reseeds"),
                   deployed_params=O.deployed_params5(u, r), **{k: cost[k] for k in ("adds", "mults", "squarings", "divs", "relu_cmp", "ops_total", "state_floats", "cost_strategy")})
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

# ---------------- summary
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
                           state_floats=x0["state_floats"], deployed_params=x0["deployed_params"])
                summ.append(row); SM[(sc, r, nz, u)] = row
wcsv(f"{OUT}/summary.csv", summ)

# ---------------- paired
PAIRS = [("dual_k1x", "rls_trunc"), ("dual_k1x", "fq_nlms"), ("dual_k1x", "squared_k1x"), ("dual_k1x", "rt_win"), ("dual_k2x", "dual_k1x"), ("frozen", "dual_k1x"),
         ("fix_resid", "dual_k1x"), ("fix_random", "dual_k1x"), ("fix_resid", "fix_random"), ("fix_resid", "rls_trunc"), ("fix_resid", "fq_nlms"), ("dual_k2x", "rls_trunc")]
paired = []; PD = {}
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            for A, Bm in PAIRS:
                ga, gb = PI.get((sc, r, nz, A)), PI.get((sc, r, nz, Bm))
                if not ga or not gb: continue
                seeds = [s for s in EVAL if s in ga and s in gb and ga[s]["status"] == "ok" and gb[s]["status"] == "ok"]
                dd = [ga[s]["avg_nrmse"] - gb[s]["avg_nrmse"] for s in seeds]
                m, lo, hi = boot(dd); oa, ob = ga[seeds[0]]["ops_total"], gb[seeds[0]]["ops_total"]
                row = dict(scenario=sc, rank=r, noise=nz, A=A, B=Bm, n_pairs=len(seeds), A_mean=SM[(sc, r, nz, A)]["avg_nrmse_mean"], B_mean=SM[(sc, r, nz, Bm)]["avg_nrmse_mean"],
                           diff_mean=m, diff_lo=lo, diff_hi=hi, verdict=verdict(lo, hi), seeds_A_better=int(sum(x < 0 for x in dd)),
                           ops_A=oa, ops_B=ob, ops_ratio_B_over_A=ob / oa, mem_A=ga[seeds[0]]["state_floats"], mem_B=gb[seeds[0]]["state_floats"])
                paired.append(row); PD[(sc, r, nz, A, Bm)] = row
wcsv(f"{OUT}/paired_comparisons.csv", paired)

# ---------------- recovery (abrupt)
rec = []
for r in RANKS:
    for nz in NOISES:
        for u in UNITS:
            g = PI.get(("abrupt", r, nz, u))
            if not g: continue
            ok = [g[s] for s in sorted(g) if g[s]["status"] == "ok"]
            row = dict(rank=r, noise=nz, method=u, n_seeds=len(ok), n_switches=3 * len(ok))
            for th in CFG["recovery_thresholds"]:
                m, lo, hi = boot([x[f"recovery_{th}_mean_censored"] for x in ok])
                allv = [v for x in ok for v in json.loads(x[f"recovery_{th}_per_switch"])]
                fin = [v for v in allv if v is not None]
                row.update({f"rec{th}_mean_censored": m, f"rec{th}_ci_lo": lo, f"rec{th}_ci_hi": hi, f"rec{th}_median_censored": float(np.median([SW if v is None else v for v in allv])),
                            f"rec{th}_never": sum(v is None for v in allv)})
            rec.append(row)
wcsv(f"{OUT}/recovery_abrupt.csv", rec)

# ---------------- gap closure
gaps = []; GP = {}
for sc in ("eigdrift", "mixed"):
    for r in RANKS:
        for nz in NOISES:
            sq = SM[(sc, r, nz, "squared_k1x")]["avg_nrmse_mean"]; ref = SM[(sc, r, nz, "rls_trunc")]["avg_nrmse_mean"]; fq = SM[(sc, r, nz, "fq_nlms")]["avg_nrmse_mean"]
            row = dict(scenario=sc, rank=r, noise=nz, squared_k1x=sq, rls_trunc=ref, fq_nlms=fq, rt_win=SM[(sc, r, nz, "rt_win")]["avg_nrmse_mean"])
            for u in ("dual_k1x", "dual_k2x", "fix_resid", "fix_random", "frozen"):
                x = SM[(sc, r, nz, u)]["avg_nrmse_mean"]; row[u] = x
                row[f"G_{u}_vs_rls_trunc"] = (sq - x) / (sq - ref) if sq - ref > 0.01 else None
                row[f"G_{u}_vs_fq_nlms"] = (sq - x) / (sq - fq) if sq - fq > 0.01 else None
            gaps.append(row); GP[(sc, r, nz)] = row
wcsv(f"{OUT}/gap_closure.csv", gaps)

# ---------------- preregistered criteria
def ni(p): return p is not None and p["diff_hi"] is not None and p["diff_hi"] <= MARGIN
def bb(p): return p is not None and p["diff_hi"] is not None and p["diff_hi"] < -MARGIN
crit = {}; cl = []
def fmt(p): return f"{p['diff_mean']:+.4f} [{p['diff_lo']:+.4f}, {p['diff_hi']:+.4f}]"
def add(name, cells, passed, rule):
    crit[name] = dict(rule=rule, cells=cells, passed=passed)
c = []
for r in RANKS:
    p = PD[("eigdrift", r, 0.1, "dual_k1x", "rls_trunc")]; G = GP[("eigdrift", r, 0.1)]["G_dual_k1x_vs_rls_trunc"]
    c.append(dict(rank=r, diff=fmt(p), G=G, pass_=bool(ni(p) and G is not None and G >= 0.8)))
allp = all(x["pass_"] for x in c); p24 = all(x["pass_"] for x in c if x["rank"] in (2, 4))
add("P1_signchange_confirmation", c, "CONFIRMED (all ranks)" if allp else ("PARTIAL (ranks 2,4)" if p24 else "NOT confirmed"), "eigdrift noise 0.1: dual_k1x - rls_trunc CI upper <= 0.01 AND G >= 0.80")
c = []
for sc in ("rotate_slow", "rotate_fast"):
    for r in RANKS:
        p = PD[(sc, r, 0.1, "dual_k1x", "squared_k1x")]; c.append(dict(scenario=sc, rank=r, diff=fmt(p), pass_=ni(p)))
add("P2_rotation_preserved", c, f"{'PASS' if all(x['pass_'] for x in c) else 'FAIL'} ({sum(x['pass_'] for x in c)}/6)", "rotate_slow/fast noise 0.1: dual_k1x - squared_k1x CI upper <= 0.01")
c = []
for sc in ("rotate_slow", "rotate_fast", "eigdrift"):
    for r in RANKS:
        p = PD[(sc, r, 0.1, "dual_k1x", "fq_nlms")]; c.append(dict(scenario=sc, rank=r, diff=fmt(p), ops_ratio=p["ops_ratio_B_over_A"], pass_=ni(p)))
add("P3_vs_fq_nlms", c, f"{'PASS' if all(x['pass_'] for x in c) else 'FAIL'} ({sum(x['pass_'] for x in c)}/9)", "rotate_slow/fast/eigdrift noise 0.1: dual_k1x - fq_nlms CI upper <= 0.01")
c = []
for sc in ("rotate_slow", "rotate_fast"):
    for r in RANKS:
        p = PD[(sc, r, 0.1, "dual_k1x", "rls_trunc")]; c.append(dict(scenario=sc, rank=r, diff=fmt(p), ops_ratio=p["ops_ratio_B_over_A"], pass_=ni(p)))
add("P4_rotation_vs_rls_trunc (secondary)", c, f"{sum(x['pass_'] for x in c)}/6 non-inferior", "rotate noise 0.1: dual_k1x - rls_trunc CI upper <= 0.01")
c = [dict(rank=r, noise=nz, G=GP[("mixed", r, nz)]["G_dual_k1x_vs_rls_trunc"]) for r in RANKS for nz in NOISES]
add("P5_mixed_dualnorm_gap (descriptive)", c, "descriptive", "G of dual_k1x on mixed")
c = []
for r in RANKS:
    p = PD[("mixed", r, 0.1, "fix_resid", "dual_k1x")]; c.append(dict(rank=r, diff=fmt(p), pass_=bb(p)))
add("F1_fix_on_mixed", c, "; ".join(f"rank {x['rank']}: {'CONFIRMED' if x['pass_'] else 'not confirmed'}" for x in c), "mixed noise 0.1: fix_resid - dual_k1x CI upper < -0.01")
c = []
for sc in ("rotate_slow", "rotate_fast", "abrupt", "eigdrift"):
    for r in RANKS:
        p = PD[(sc, r, 0.1, "fix_resid", "dual_k1x")]; c.append(dict(scenario=sc, rank=r, diff=fmt(p), pass_=ni(p)))
add("F2_fix_safety", c, f"{'PASS' if all(x['pass_'] for x in c) else 'FAIL'} ({sum(x['pass_'] for x in c)}/12)", "other scenarios noise 0.1: fix_resid - dual_k1x CI upper <= 0.01")
c = [dict(rank=r, noise=nz, diff=fmt(PD[("mixed", r, nz, "fix_resid", "fix_random")]), verdict=PD[("mixed", r, nz, "fix_resid", "fix_random")]["verdict"]) for r in RANKS for nz in NOISES]
add("F3_ablation_resid_vs_random (descriptive)", c, "descriptive", "mixed: fix_resid - fix_random")
c = [dict(rank=r, noise=nz, G=GP[("mixed", r, nz)]["G_fix_resid_vs_rls_trunc"], vs_rls=fmt(PD[("mixed", r, nz, "fix_resid", "rls_trunc")]), vs_fq=fmt(PD[("mixed", r, nz, "fix_resid", "fq_nlms")])) for r in RANKS for nz in NOISES]
add("F4_fix_vs_references_on_mixed (descriptive)", c, "descriptive", "G of fix_resid; fix_resid - rls_trunc; fix_resid - fq_nlms")
json.dump(dict(tasks_loaded=len(tasks), expected=expected, missing=[list(m) for m in missing], criteria=crit), open(f"{OUT}/criteria.json", "w"), indent=1, default=float)

# ---------------- tables (markdown)
def ci(sc, r, nz, u):
    x = SM.get((sc, r, nz, u))
    return "-" if not x or x["avg_nrmse_mean"] is None else f"{x['avg_nrmse_mean']:.3f} [{x['ci_lo']:.3f}, {x['ci_hi']:.3f}]"
PT = ["squared_k1x", "dual_k1x", "fix_resid", "fq_nlms", "rls_trunc", "rt_win"]
md = []
md.append("## Paper table: stream-average clean nRMSE, mean [95% bootstrap CI] over 12 fresh eval seeds (300-311)\n")
md.append("Ops/update (estimated scalar ops per sample, predict+update) and memory (state floats) per rank:\n")
md.append("| rank | " + " | ".join(f"{LABEL[u]} ops / mem" for u in PT) + " |"); md.append("|---|" + "---|" * len(PT))
for r in RANKS:
    cells = []
    for u in PT:
        ops = sorted(set(round(SM[(sc, r, nz, u)]["ops_total"]) for sc in SCENS for nz in NOISES)); mem = sorted(set(SM[(sc, r, nz, u)]["state_floats"] for sc in SCENS for nz in NOISES))
        cells.append(f"{ops[0]:,}" + (f"-{ops[-1]:,}" if len(ops) > 1 else "") + f" / {mem[0]:,}" + (f"-{mem[-1]:,}" if len(mem) > 1 else ""))
    md.append(f"| {r} | " + " | ".join(cells) + " |")
for nz, title in ((0.1, "label noise 0.1 (PRIMARY)"), (0.0, "noiseless (secondary)")):
    md.append(f"\n### {title}\n"); md.append("| scenario | rank | " + " | ".join(LABEL[u] for u in PT) + " |"); md.append("|---|---|" + "---|" * len(PT))
    for sc in SCENS:
        for r in RANKS: md.append(f"| {sc} | {r} | " + " | ".join(ci(sc, r, nz, u) for u in PT) + " |")
md.append("\n## All methods (seed means), both noise levels\n")
md.append("| scenario | rank | noise | " + " | ".join(UNITS) + " |"); md.append("|---|---|---|" + "---|" * len(UNITS))
for sc in SCENS:
    for r in RANKS:
        for nz in NOISES:
            md.append(f"| {sc} | {r} | {nz} | " + " | ".join("-" if SM.get((sc, r, nz, u)) is None or SM[(sc, r, nz, u)]["avg_nrmse_mean"] is None else f"{SM[(sc, r, nz, u)]['avg_nrmse_mean']:.3f}" for u in UNITS) + " |")
md.append("\n## Preregistered criteria\n")
for k, v in crit.items():
    md.append(f"**{k}** — rule: {v['rule']} — **{v['passed']}**\n")
    md.append("| " + " | ".join(v["cells"][0].keys()) + " |"); md.append("|" + "---|" * len(v["cells"][0]))
    for cc in v["cells"]: md.append("| " + " | ".join((f"{x:.3f}" if isinstance(x, float) else str(x)) for x in cc.values()) + " |")
    md.append("")
md.append("\n## Recovery after abrupt switches (samples; mean of per-seed censored means [CI]; never = switches not recovered of 36)\n")
md.append("| rank | noise | method | <=0.10 | never | <=0.20 | never |"); md.append("|---|---|---|---|---|---|---|")
for x in rec:
    if x["method"] in ("static",): continue
    f = lambda th: f"{x[f'rec{th}_mean_censored']:.0f} [{x[f'rec{th}_ci_lo']:.0f}, {x[f'rec{th}_ci_hi']:.0f}]"
    md.append(f"| {x['rank']} | {x['noise']} | {x['method']} | {f(0.1)} | {x['rec0.1_never']} | {f(0.2)} | {x['rec0.2_never']} |")
md.append("\n## Key paired comparisons, noise 0.1 (A - B, mean [CI], verdict, ops ratio B/A)\n")
md.append("| scenario | rank | A | B | diff [CI] | verdict | A better seeds | ops B/A |"); md.append("|---|---|---|---|---|---|---|---|")
for p in paired:
    if p["noise"] == 0.1 and (p["A"], p["B"]) in (("dual_k1x", "rls_trunc"), ("dual_k1x", "fq_nlms"), ("fix_resid", "dual_k1x"), ("dual_k2x", "dual_k1x")):
        md.append(f"| {p['scenario']} | {p['rank']} | {p['A']} | {p['B']} | {fmt(p)} | {p['verdict']} | {p['seeds_A_better']}/12 | {p['ops_ratio_B_over_A']:.1f} |")
md.append("\n## Selected configs at grid edge (tuning seeds)\n")
for s_ in sel_rows:
    if s_["at_grid_edge"] and s_["method"] in ("dual_k1x", "dual_k2x", "fix_resid", "fix_random", "fq_nlms", "rls_trunc", "rt_win", "squared_k1x"):
        md.append(f"- {s_['scenario']} r{s_['rank']} n{s_['noise']} {s_['method']}: {s_['cfg']} edge: {s_['at_grid_edge']}")
open(f"{OUT}/report_tables.md", "w").write("\n".join(md) + "\n")

# ---------------- plots
for nz in NOISES:
    fig, axs = plt.subplots(1, 5, figsize=(24, 4.8))
    for ax, sc in zip(axs, SCENS):
        for u in ["squared_k1x", "dual_k1x", "dual_k2x", "fix_resid", "fix_random", "frozen", "fq_nlms", "rls_trunc", "rt_win"]:
            for r in RANKS:
                x = SM[(sc, r, nz, u)]
                if x["avg_nrmse_mean"] is None: continue
                ax.errorbar(x["ops_total"], x["avg_nrmse_mean"], yerr=[[x["avg_nrmse_mean"] - x["ci_lo"]], [x["ci_hi"] - x["avg_nrmse_mean"]]], fmt=MARK[r], color=COL[u], ms=6,
                            label=LABEL[u] if r == 2 else None, alpha=0.85)
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_title(f"{sc} (noise {nz})"); ax.set_xlabel("estimated ops / update"); ax.grid(alpha=0.3, which="both")
    axs[0].set_ylabel("stream-avg clean nRMSE"); axs[-1].legend(fontsize=7, loc="upper right", title="o r2  s r4  ^ r8", title_fontsize=7)
    fig.tight_layout(); fig.savefig(f"{PL}/pareto_error_vs_ops_noise{nz}.png", dpi=110); plt.close(fig)
# mixed / eigdrift error-vs-time curves, selected configs, mean over eval seeds
for sc in ("mixed", "eigdrift"):
    fig, axs = plt.subplots(1, 3, figsize=(18, 4.5))
    for ax, r in zip(axs, RANKS):
        for u in ["squared_k1x", "dual_k1x", "dual_k2x", "fix_resid", "fix_random", "fq_nlms", "rls_trunc", "rt_win"]:
            cs = []
            for s in EVAL:
                fz = f"{RAW}/curves_{O.task_tag(sc, r, s, 0.1)}.npz"
                if os.path.exists(fz): z = np.load(fz); cs.append(z[f"E|{u}|{sel[(sc, r, 0.1, u)]}"])
                elif os.path.exists(f"{OUT}/selected_curves.npz"): cs.append(np.load(f"{OUT}/selected_curves.npz")[f"E|{sc}|{r}|{s}|0.1|{u}"])
            if cs: ax.plot(np.arange(len(cs[0])) * BLK, np.sqrt(np.mean(cs, 0)), color=COL[u], label=LABEL[u], lw=1.3)
        ax.set_yscale("log"); ax.set_title(f"{sc}, rank {r}, noise 0.1"); ax.set_xlabel("stream sample"); ax.grid(alpha=0.3, which="both")
    axs[0].set_ylabel(f"clean nRMSE ({BLK}-sample blocks, mean over seeds)"); axs[-1].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(f"{PL}/curves_{sc}_noise0.1.png", dpi=110); plt.close(fig)
# gap closure bars
fig, ax = plt.subplots(figsize=(10, 4.5)); xs = []; lab = []
for j, (sc, r, nz) in enumerate([(sc, r, nz) for sc in ("eigdrift", "mixed") for r in RANKS for nz in NOISES]):
    g = GP[(sc, r, nz)]
    for q, (u, c_) in enumerate((("dual_k1x", "C5"), ("fix_resid", "C9"), ("fix_random", "C7"), ("dual_k2x", "C1"))):
        v = g[f"G_{u}_vs_rls_trunc"]
        if v is not None: ax.bar(j + q * 0.2 - 0.3, v, 0.2, color=c_, label=LABEL[u] if j == 0 else None)
    lab.append(f"{sc[:3]} r{r}\nn{nz}")
ax.axhline(1, color="k", lw=0.8); ax.axhline(0.8, color="k", ls=":", lw=0.8); ax.set_xticks(range(len(lab))); ax.set_xticklabels(lab, fontsize=7)
ax.set_ylabel("gap closed vs RLS-trunc"); ax.legend(fontsize=7); ax.grid(alpha=0.3, axis="y"); fig.tight_layout(); fig.savefig(f"{PL}/gap_closure.png", dpi=110); plt.close(fig)
# recovery
fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
for ax, th in zip(axs, CFG["recovery_thresholds"]):
    us = ["squared_k1x", "dual_k1x", "dual_k2x", "fix_resid", "fq_nlms", "rls_trunc", "rt_win"]
    for q, u in enumerate(us):
        for j, r in enumerate(RANKS):
            x = [y for y in rec if y["method"] == u and y["rank"] == r and y["noise"] == 0.1][0]
            ax.bar(j + q * 0.12 - 0.36, x[f"rec{th}_mean_censored"], 0.12, color=COL[u], label=LABEL[u] if j == 0 else None)
    ax.set_xticks(range(len(RANKS))); ax.set_xticklabels([f"rank {r}" for r in RANKS]); ax.set_title(f"abrupt, noise 0.1: recovery to nRMSE <= {th} (censored at {SW})"); ax.set_ylabel("samples")
axs[0].legend(fontsize=7); fig.tight_layout(); fig.savefig(f"{PL}/recovery_abrupt_noise0.1.png", dpi=110); plt.close(fig)
print("analysis done; missing tasks:", len(missing))
for k, v in crit.items(): print(k, "->", v["passed"])

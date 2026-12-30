#!/usr/bin/env python3
"""Exp09 analysis (written before any dev/eval result was read; tested on smoke output only).
Usage: python3 analyze9.py [--smoke]"""
import os, sys, json, glob, csv, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import oadapt9 as O
CFG = O.CFG
SMOKE = "--smoke" in sys.argv
RAW = os.path.join(HERE, "results", "smoke" if SMOKE else "raw")
OUT = os.path.join(HERE, "results", "smoke_analysis" if SMOKE else "")
os.makedirs(OUT, exist_ok=True)
DEV = CFG["smoke_seeds"] if SMOKE else CFG["dev_seeds"]
EVAL = CFG["smoke_seeds"] if SMOKE else CFG["eval_seeds"]
MARGIN = CFG["tie_margin_nrmse"]; NB = CFG["bootstrap_resamples"]
METHODS = ["persistence", "static", "lin_nlms", "sq_k1x", "shared_k1x", "dual_k1x", "shared_k2x", "dual_k2x", "fq_nlms", "rls_trunc"]
FOCAL = ["dual_k1x", "shared_k1x", "dual_k2x", "shared_k2x"]
BASE = ["fq_nlms", "rls_trunc", "sq_k1x", "lin_nlms", "static", "persistence"]
LABEL = dict(persistence="persistence", static="static (warm start only)", lin_nlms="linear NLMS", sq_k1x="sq ($k=r$)",
             shared_k1x="shared ($k=r$)", dual_k1x="dual ($k=r$)", shared_k2x="shared ($k=2r$)", dual_k2x="dual ($k=2r$)",
             fq_nlms="full-quadratic NLMS", rls_trunc="truncated RLS")

# ---------------------------------------------------------------- load
D = {}
for f in glob.glob(os.path.join(RAW, "task_*.json")):
    o = json.load(open(f)); D[(o["regime"], o["input"], o["rank"], o["seed"])] = o
CELLS = sorted({(k[0], k[1], k[2]) for k in D}, key=lambda c: (CFG["regimes"].index(c[0]), CFG["input_types"].index(c[1]), c[2]))
CELLS = [c for c in CELLS if all((c + (s,)) in D for s in set(DEV) | set(EVAL))]
NC = len(CELLS); NE = len(EVAL); ND = len(DEV)
print(f"{len(D)} task files, {NC} complete cells, dev seeds {ND}, eval seeds {NE}")
CFGS = {m: D[CELLS[0] + (EVAL[0],)]["methods"][m] for m in METHODS}
CFGS = {m: [e["cfg"] for e in v] for m, v in CFGS.items()}
def arr(m, seeds, key, q=None):
    A = np.full((NC, len(seeds), len(CFGS[m])), np.nan)
    for ci, c in enumerate(CELLS):
        for si, s in enumerate(seeds):
            for k, e in enumerate(D[c + (s,)]["methods"][m]):
                if e["diverged"]: continue
                v = e[key] if q is None else e[key][q]
                if v is not None and np.isfinite(v): A[ci, si, k] = v
    return A
NR = {m: arr(m, EVAL, "avg_nrmse") for m in METHODS}
Q4 = {m: arr(m, EVAL, "quarter_nrmse", 3) for m in METHODS}
OBS = {m: arr(m, DEV, "obs_mse") for m in METHODS}
RANKS = sorted({c[2] for c in CELLS}); REGS = [r for r in CFG["regimes"] if any(c[0] == r for c in CELLS)]
INPS = [i for i in CFG["input_types"] if any(c[1] == i for c in CELLS)]
rank_of = np.array([c[2] for c in CELLS]); reg_of = np.array([c[0] for c in CELLS]); inp_of = np.array([c[1] for c in CELLS])
OPS = {m: {r: O.cost(m, r)["ops_total"] for r in RANKS} for m in METHODS}

# ---------------------------------------------------------------- selection
def pick(obs_streams, rule):
    """obs_streams: (n_streams, ncfg) observed MSE (NaN = diverged). rule 'rmse': mean sqrt(obs); 'mse': mean obs."""
    ndiv = np.isnan(obs_streams).sum(0)
    val = np.sqrt(obs_streams) if rule == "rmse" else obs_streams
    with np.errstate(all="ignore"): obj = np.nanmean(val, 0)
    obj = np.where(np.isfinite(obj), obj, np.inf)
    ok = ndiv == 0
    if ok.any(): cand = np.where(ok, obj, np.inf)
    else: cand = np.where(ndiv == ndiv.min(), obj, np.inf)
    i = int(np.argmin(cand)); return i, float(obj[i]), int(ndiv[i])
def edge(m, i):
    cf = CFGS[m][i]; flags = []
    for key in cf:
        if key == "mode": continue
        vals = sorted({c[key] for c in CFGS[m]})
        if len(vals) > 1 and cf[key] in (vals[0], vals[-1]): flags.append(f"{key}@{'min' if cf[key] == vals[0] else 'max'}")
    return ";".join(flags)
SEL = {}     # (scope, method) -> per-cell config index array
FROZEN_ROWS = []
for m in METHODS:
    idx = np.zeros(NC, int)
    for r in RANKS:
        mask = rank_of == r; i, ob, nd = pick(OBS[m][mask].reshape(-1, len(CFGS[m])), "rmse"); idx[mask] = i
        FROZEN_ROWS.append(dict(scope=f"rank {r}", method=m, cfg=json.dumps(CFGS[m][i]), dev_objective_rmse=ob, dev_diverged_streams=nd,
                                dev_streams=int(mask.sum() * ND), edge=edge(m, i)))
    SEL[("perrank", m)] = idx
    i, ob, nd = pick(OBS[m].reshape(-1, len(CFGS[m])), "rmse"); SEL[("allrank", m)] = np.full(NC, i)
    FROZEN_ROWS.append(dict(scope="all ranks", method=m, cfg=json.dumps(CFGS[m][i]), dev_objective_rmse=ob, dev_diverged_streams=nd,
                            dev_streams=NC * ND, edge=edge(m, i)))
    SEL[("oracle", m)] = np.array([pick(OBS[m][ci], "mse")[0] for ci in range(NC)])
    with np.errstate(all="ignore"): SEL[("hindsight", m)] = np.array([int(np.argmin(np.where(np.isfinite(np.nanmean(NR[m][ci], 0)), np.nanmean(NR[m][ci], 0), np.inf))) for ci in range(NC)])

def score(m, scope, src=None, fill=True):
    A = (NR if src is None else src)[m]; idx = SEL[(scope, m)]
    S = A[np.arange(NC), :, idx]           # (NC, NE)
    return np.where(np.isnan(S), 1.0, S) if fill else S
def ndiv(m, scope): return int(np.isnan(NR[m][np.arange(NC), :, SEL[(scope, m)]]).sum())

# ---------------------------------------------------------------- bootstrap (common resamples for all comparisons; stratified by cell)
rng = np.random.default_rng(CFG["bootstrap_seed"])
IDX = rng.integers(0, NE, (NC, NB, NE)).astype(np.int16)
def cell_boot(x, ci):
    if np.isnan(x).any():
        ok = ~np.isnan(x)
        if ok.sum() == 0: return np.nan, np.nan, np.nan
        xx = np.where(ok, x, 0.0); bm = xx[IDX[ci]].sum(1) / np.maximum(ok[IDX[ci]].sum(1), 1)
        return float(np.nanmean(x)), float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))
    bm = x[IDX[ci]].mean(1); return float(x.mean()), float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))
def pooled_boot(A, mask=None):
    cs = np.arange(NC) if mask is None else np.nonzero(mask)[0]
    acc = np.zeros(NB); pt = []
    for ci in cs:
        x = A[ci]
        if np.isnan(x).any():
            ok = ~np.isnan(x); xx = np.where(ok, x, 0.0)
            acc += xx[IDX[ci]].sum(1) / np.maximum(ok[IDX[ci]].sum(1), 1); pt.append(np.nanmean(x))
        else: acc += x[IDX[ci]].mean(1); pt.append(x.mean())
    acc /= len(cs); return float(np.mean(pt)), float(np.percentile(acc, 2.5)), float(np.percentile(acc, 97.5))
def verdict(lo, hi, m=MARGIN):
    if hi < -m: return "better"
    if lo > m: return "worse"
    if lo > -m and hi < m: return "equivalent"
    return "inconclusive"

# ---------------------------------------------------------------- per-cell summaries and pairs
rows_cell, rows_pair, rows_seed, rows_regret = [], [], [], []
SC = {s: {m: score(m, s) for m in METHODS} for s in ("perrank", "allrank", "oracle", "hindsight")}
PAIRV = {}   # (scope, m, b) -> list of (verdict, lo, hi, mean) per cell
for scope in ("perrank", "allrank"):
    for m in METHODS:
        for b in BASE:
            if b == m: continue
            lst = []
            for ci in range(NC):
                dm, lo, hi = cell_boot(SC[scope][m][ci] - SC[scope][b][ci], ci); v = verdict(lo, hi); lst.append((v, lo, hi, dm))
                if scope == "perrank":
                    c = CELLS[ci]; rows_pair.append(dict(regime=c[0], input=c[1], rank=c[2], method=m, baseline=b, diff_mean=dm, diff_lo=lo, diff_hi=hi, verdict=v))
            PAIRV[(scope, m, b)] = lst
for ci, c in enumerate(CELLS):
    for m in METHODS:
        x = SC["perrank"][m][ci]; mu, lo, hi = cell_boot(x, ci)
        q4 = Q4[m][ci, :, SEL[("perrank", m)][ci]]
        rg = x - SC["oracle"][m][ci]; rmu, rlo, rhi = cell_boot(rg, ci)
        rows_cell.append(dict(regime=c[0], input=c[1], rank=c[2], method=m, ops=OPS[m][c[2]], frozen_cfg=json.dumps(CFGS[m][SEL[("perrank", m)][ci]]),
                              nrmse_mean=mu, nrmse_lo=lo, nrmse_hi=hi, q4_mean=float(np.nanmean(q4)) if np.isfinite(q4).any() else None,
                              eval_diverged=int(np.isnan(NR[m][ci, :, SEL[("perrank", m)][ci]]).sum()),
                              oracle_cfg=json.dumps(CFGS[m][SEL[("oracle", m)][ci]]), oracle_mean=float(SC["oracle"][m][ci].mean()),
                              regret_mean=rmu, regret_lo=rlo, regret_hi=rhi, hindsight_regret=float(x.mean() - SC["hindsight"][m][ci].mean())))
        for si, s in enumerate(EVAL):
            rows_seed.append(dict(regime=c[0], input=c[1], rank=c[2], method=m, seed=s, frozen=float(x[si]), frozen_allrank=float(SC["allrank"][m][ci, si]),
                                  oracle=float(SC["oracle"][m][ci, si])))

# ---------------------------------------------------------------- pooled
pooled = []
for scope in ("perrank", "allrank"):
    for m in METHODS:
        row = dict(scope=scope, method=m)
        row["all"] = pooled_boot(SC[scope][m])
        for r in RANKS: row[f"r{r}"] = pooled_boot(SC[scope][m], rank_of == r)
        for g in REGS: row[g] = pooled_boot(SC[scope][m], reg_of == g)
        for i in INPS: row[i] = pooled_boot(SC[scope][m], inp_of == i)
        row["regret"] = pooled_boot(SC[scope][m] - SC["oracle"][m])
        row["hindsight_regret"] = pooled_boot(SC[scope][m] - SC["hindsight"][m])
        row["oracle_all"] = pooled_boot(SC["oracle"][m])
        row["q4_all"] = pooled_boot(np.where(np.isnan(Q4[m][np.arange(NC), :, SEL[(scope, m)]]), 1.0, Q4[m][np.arange(NC), :, SEL[(scope, m)]]))
        row["eval_diverged"] = ndiv(m, scope)
        for b in BASE:
            if b == m: continue
            vs = [v for v, *_ in PAIRV[(scope, m, b)]]
            row[f"wtl_{b}"] = (vs.count("better"), vs.count("equivalent") + vs.count("inconclusive"), vs.count("worse"), vs.count("equivalent"))
        pooled.append(row)
P = {(r["scope"], r["method"]): r for r in pooled}

# ---------------------------------------------------------------- hypotheses
rot = np.isin(reg_of, ["rotate_slow", "rotate_fast"])
def hyp(scope):
    out = {}
    for m in FOCAL:
        d_fq = SC[scope][m] - SC[scope]["fq_nlms"]; pm, plo, phi = pooled_boot(d_fq)
        ni = sum(1 for v, lo, hi, _ in PAIRV[(scope, m, "fq_nlms")] if hi < MARGIN); need1 = int(np.ceil(0.8 * NC))
        g1 = dict(pooled_diff=[pm, plo, phi], cells_noninferior=ni, cells=NC, needed=need1, pooled_ok=bool(phi < MARGIN), cells_ok=bool(ni >= need1))
        g1["verdict"] = "PASS" if g1["pooled_ok"] and g1["cells_ok"] else "FAIL"
        g1["sensitivity_drop_diverged"] = list(pooled_boot(score(m, scope, fill=False) - score("fq_nlms", scope, fill=False)))
        d_r = SC[scope][m] - SC[scope]["rls_trunc"]; rm_, rlo, rhi = pooled_boot(d_r, rot)
        cells_rot = [PAIRV[(scope, m, "rls_trunc")][ci] for ci in np.nonzero(rot)[0]]
        eq = sum(1 for v, *_ in cells_rot if v == "equivalent"); need2 = int(np.ceil(0.75 * len(cells_rot)))
        g2 = dict(pooled_rot_diff=[rm_, rlo, rhi], cells_equivalent=eq, cells=len(cells_rot), needed=need2,
                  verdict_counts={k: sum(1 for v, *_ in cells_rot if v == k) for k in ("better", "equivalent", "inconclusive", "worse")})
        g2["verdict"] = "PASS" if (eq >= need2 and rlo > -MARGIN and rhi < MARGIN) else "FAIL"
        rd = (SC[scope][m] - SC["oracle"][m]) - (SC[scope]["fq_nlms"] - SC["oracle"]["fq_nlms"]); gm, glo, ghi = pooled_boot(rd)
        g3 = dict(regret_m=P[(scope, m)]["regret"], regret_fq=P[(scope, "fq_nlms")]["regret"], regret_diff=[gm, glo, ghi],
                  verdict="STRONG PASS" if ghi < 0 else ("PASS" if gm <= 0 else "FAIL"))
        out[m] = dict(G1=g1, G2=g2, G3=g3)
    d4 = SC[scope]["shared_k1x"] - SC[scope]["dual_k1x"]; m4, l4, h4 = pooled_boot(d4)
    cv = [verdict(*cell_boot(d4[ci], ci)[1:]) for ci in range(NC)]
    out["G4"] = dict(pooled_diff_shared_minus_dual=[m4, l4, h4], verdict="PASS (equivalent)" if (l4 > -MARGIN and h4 < MARGIN) else "FAIL",
                     cell_verdicts={k: cv.count(k) for k in ("better", "equivalent", "inconclusive", "worse")})
    d4b = SC[scope]["shared_k2x"] - SC[scope]["dual_k2x"]; out["G4_k2x"] = dict(pooled_diff=list(pooled_boot(d4b)))
    return out
H = {"primary_perrank": hyp("perrank"), "secondary_allrank": hyp("allrank")}

# ---------------------------------------------------------------- write CSV / JSON
def wcsv(path, rows):
    with open(path, "w", newline="") as f:
        keys = list(dict.fromkeys(k for r in rows for k in r)); w = csv.DictWriter(f, fieldnames=keys, restval=''); w.writeheader(); w.writerows(rows)
wcsv(os.path.join(OUT, "frozen_configs.csv"), FROZEN_ROWS)
wcsv(os.path.join(OUT, "cell_summary.csv"), rows_cell)
wcsv(os.path.join(OUT, "paired_vs_baselines.csv"), rows_pair)
wcsv(os.path.join(OUT, "per_seed.csv"), rows_seed)
def flat(r):
    o = {}
    for k, v in r.items():
        if isinstance(v, tuple) and len(v) == 3: o[k] = v[0]; o[k + "_lo"] = v[1]; o[k + "_hi"] = v[2]
        elif isinstance(v, tuple): o[k] = "/".join(map(str, v))
        else: o[k] = v
    return o
wcsv(os.path.join(OUT, "pooled.csv"), [flat(r) for r in pooled])
json.dump(dict(hypotheses=H, n_cells=NC, n_eval_seeds=NE, n_dev_seeds=ND, analysed_at=time.strftime("%Y-%m-%d %H:%M:%S %Z")),
          open(os.path.join(OUT, "verdicts.json"), "w"), indent=1, default=float)

# ---------------------------------------------------------------- markdown tables
def f3(t): return f"{t[0]:.3f} [{t[1]:.3f}, {t[2]:.3f}]"
def fd(t): return f"{t[0]:+.4f} [{t[1]:+.4f}, {t[2]:+.4f}]"
md = [f"# Exp09 result tables (generated {time.strftime('%Y-%m-%d %H:%M %Z')}; {NC} cells x {NE} eval seeds; frozen per-rank configs unless stated)\n"]
md.append("## Frozen configurations\n\n| scope | method | config | dev objective (mean RMSE obs) | dev diverged | edge |\n|---|---|---|---|---|---|")
for r in FROZEN_ROWS: md.append(f"| {r['scope']} | {r['method']} | {r['cfg']} | {r['dev_objective_rmse']:.4f} | {r['dev_diverged_streams']}/{r['dev_streams']} | {r['edge']} |")
for scope in ("perrank", "allrank"):
    md.append(f"\n## Pooled eval nRMSE, scope={scope} (mean over cells [stratified 95% CI])\n")
    md.append("| method | ops r2/r4/r8 | all | " + " | ".join(f"r{r}" for r in RANKS) + " | last quarter | regret vs per-scenario oracle | hindsight regret | eval diverged |")
    md.append("|---" * (7 + len(RANKS)) + "|")
    for m in METHODS:
        r = P[(scope, m)]
        md.append(f"| {m} | {'/'.join(str(int(round(OPS[m][k]))) for k in RANKS)} | {f3(r['all'])} | " + " | ".join(f"{r[f'r{k}'][0]:.3f}" for k in RANKS)
                  + f" | {r['q4_all'][0]:.3f} | {fd(r['regret'])} | {r['hindsight_regret'][0]:+.4f} | {r['eval_diverged']} |")
    md.append(f"\n### Win/tie/loss per cell vs baselines (margin {MARGIN}; tie includes inconclusive; (equivalent) in brackets), scope={scope}\n")
    md.append("| method | " + " | ".join(BASE) + " |\n|---" * 1 + "|---" * len(BASE) + "|")
    for m in METHODS:
        md.append(f"| {m} | " + " | ".join(("—" if b == m else "{}/{}/{} ({})".format(*P[(scope, m)][f'wtl_{b}'])) for b in BASE) + " |")
md.append("\n## Pooled by regime (frozen per rank)\n\n| method | " + " | ".join(REGS) + " |\n" + "|---" * (len(REGS) + 1) + "|")
for m in METHODS: md.append(f"| {m} | " + " | ".join(f"{P[('perrank', m)][g][0]:.3f}" for g in REGS) + " |")
md.append("\n## Pooled by input type (frozen per rank)\n\n| method | " + " | ".join(INPS) + " |\n" + "|---" * (len(INPS) + 1) + "|")
for m in METHODS: md.append(f"| {m} | " + " | ".join(f"{P[('perrank', m)][i][0]:.3f}" for i in INPS) + " |")
md.append("\n## Per-cell nRMSE (frozen per rank; mean over eval seeds) for dual_k1x / shared_k1x / fq_nlms / rls_trunc, with dual_k1x - fq verdict\n")
md.append("| regime | input | rank | dual_k1x | shared_k1x | dual_k2x | fq_nlms | rls_trunc | dual_k1x - fq [CI] | verdict |\n|---|---|---|---|---|---|---|---|---|---|")
CS = {(r["regime"], r["input"], r["rank"], r["method"]): r for r in rows_cell}
for ci, c in enumerate(CELLS):
    v, lo, hi, dm = PAIRV[("perrank", "dual_k1x", "fq_nlms")][ci]
    md.append(f"| {c[0]} | {c[1]} | {c[2]} | " + " | ".join(f"{CS[c + (m,)]['nrmse_mean']:.3f}" for m in ("dual_k1x", "shared_k1x", "dual_k2x", "fq_nlms", "rls_trunc")) + f" | {dm:+.4f} [{lo:+.4f}, {hi:+.4f}] | {v} |")
FENCE = chr(96) * 3
md.append("\n## Hypotheses\n\n" + FENCE + "json\n" + json.dumps(H, indent=1, default=float) + "\n" + FENCE)
open(os.path.join(OUT, "report_tables.md"), "w").write("\n".join(md))

# ---------------------------------------------------------------- LaTeX table (booktabs, no multicolumn/multirow)
def tex_esc(s): return s.replace("_", r"\_")
L = [r"\begin{table}[t]", r"\centering",
     r"\caption{Exp09 frozen-configuration generalisation (synthetic robustness test; " + f"{NC} cells = 6 drift regimes $\\times$ 4 input types $\\times$ ranks 2/4/8, noise 0.1, {NE} fresh evaluation seeds per cell). One configuration per method and rank was selected on pooled development streams and frozen. nRMSE: stream-average clean nRMSE, mean over cells; CI: stratified 95\\% bootstrap. Regret: frozen minus per-scenario-tuned oracle. W/T/L: cells better/tied/worse than full-quadratic NLMS at the 0.01 margin.}}" ,
     r"\label{tab:exp09}", r"\small", r"\begin{tabular}{lrrrrrrlrl}", r"\toprule",
     r"Method & Ops $r{=}2$ & Ops $r{=}4$ & Ops $r{=}8$ & nRMSE $r{=}2$ & nRMSE $r{=}4$ & nRMSE $r{=}8$ & Pooled nRMSE [CI] & Regret & W/T/L vs FQ \\", r"\midrule"]
for m in METHODS:
    r = P[("perrank", m)]
    wtl = "--" if m == "fq_nlms" else "{}/{}/{}".format(*r["wtl_fq_nlms"][:3])
    L.append(f"{LABEL[m]} & " + " & ".join(f"{int(round(OPS[m][k])):,}".replace(",", "{,}") for k in RANKS) + " & " + " & ".join(f"{r[f'r{k}'][0]:.3f}" for k in RANKS)
             + f" & {r['all'][0]:.3f} [{r['all'][1]:.3f}, {r['all'][2]:.3f}] & {r['regret'][0]:+.3f} & {wtl} \\\\")
L += [r"\bottomrule", r"\end{tabular}", r"\end{table}", "",
      r"\begin{table}[t]", r"\centering", r"\caption{Exp09 pooled nRMSE by drift regime and by input type (frozen per-rank configurations; mean over the cells of each group).}",
      r"\label{tab:exp09regime}", r"\small", r"\begin{tabular}{l" + "r" * (len(REGS) + len(INPS)) + "}", r"\toprule",
      "Method & " + " & ".join(tex_esc(g) for g in REGS) + " & " + " & ".join(tex_esc(i) for i in INPS) + r" \\", r"\midrule"]
for m in METHODS:
    r = P[("perrank", m)]; L.append(f"{LABEL[m]} & " + " & ".join(f"{r[g][0]:.3f}" for g in REGS + INPS) + r" \\")
L += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
open(os.path.join(OUT if SMOKE else HERE, "exp09_table.tex"), "w").write("\n".join(L) + "\n")

# ---------------------------------------------------------------- figure
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
COL = dict(persistence="#999999", static="#666666", lin_nlms="#8c564b", sq_k1x="#9467bd", shared_k1x="#2ca02c", dual_k1x="#1f77b4",
           shared_k2x="#98df8a", dual_k2x="#aec7e8", fq_nlms="#d62728", rls_trunc="#ff7f0e")
MK = dict(persistence="x", static="+", lin_nlms="v", sq_k1x="s", shared_k1x="^", dual_k1x="o", shared_k2x="^", dual_k2x="o", fq_nlms="D", rls_trunc="P")
fig, axs = plt.subplots(1, len(RANKS), figsize=(4.2 * len(RANKS), 3.8), sharey=True)
axs = np.atleast_1d(axs)
for ax, rk in zip(axs, RANKS):
    for m in METHODS:
        t = P[("perrank", m)][f"r{rk}"]; x = max(OPS[m][rk], 1)
        ax.errorbar([x], [t[0]], yerr=[[t[0] - t[1]], [t[2] - t[0]]], fmt=MK[m], color=COL[m], ms=7, capsize=2,
                    label=m if rk == RANKS[0] else None, mfc="none" if m.endswith("k2x") else COL[m])
    ax.set_xscale("log"); ax.set_title(f"rank {rk} (pooled over {int((rank_of == rk).sum())} cells)"); ax.set_xlabel("ops per sample (log; persistence plotted at 1)")
    ax.grid(alpha=0.3)
axs[0].set_ylabel("pooled eval nRMSE (frozen config)")
fig.legend(loc="lower center", ncol=5, fontsize=8, frameon=False); fig.tight_layout(rect=(0, 0.12, 1, 1))
fig.savefig(os.path.join(OUT if SMOKE else HERE, "exp09_pooled_vs_ops.png"), dpi=160)

# ---------------------------------------------------------------- summary paragraph
h = H["primary_perrank"]; dk, sk = h["dual_k1x"], h["shared_k1x"]
def pr(t, sgn=True): return (f"{t[0]:+.3f}" if sgn else f"{t[0]:.3f}") + f" [{t[1]:+.3f}, {t[2]:+.3f}]"
sumtxt = (r"\paragraph{Frozen-configuration generalisation (Exp09, synthetic).} To test whether the models work when the drift regime is not known in advance, "
 r"each method's hyperparameters were selected once per rank on pooled development streams spanning six drift regimes (slow and fast rotation, eigenvalue sign change, mixed drift, abrupt switches and an unannounced regime-switching stream), "
 r"four input types (iid, correlated with condition number 10--30, vector AR(1) with $\rho=0.9$, and both) and ranks 2, 4 and 8, then frozen and evaluated on "
 + f"{NE} fresh seeds in each of the {NC} cells (Table~\\ref{{tab:exp09}}). "
 + f"Pooled over all cells, the frozen dual-normalised model ($k=r$) differed from full-quadratic NLMS by $\\Delta={dk['G1']['pooled_diff'][0]:+.3f}$ nRMSE (95\\% CI \\({dk['G1']['pooled_diff'][1]:+.3f}\\) to \\({dk['G1']['pooled_diff'][2]:+.3f}\\)) and was non-inferior in {dk['G1']['cells_noninferior']} of {NC} cells (G1: {dk['G1']['verdict']}); "
 + f"the shared-denominator variant gave $\\Delta={sk['G1']['pooled_diff'][0]:+.3f}$ (\\({sk['G1']['pooled_diff'][1]:+.3f}\\) to \\({sk['G1']['pooled_diff'][2]:+.3f}\\)), non-inferior in {sk['G1']['cells_noninferior']} of {NC} cells (G1: {sk['G1']['verdict']}). "
 + f"Under rotation the frozen dual model was equivalent to truncated RLS in {dk['G2']['cells_equivalent']} of {dk['G2']['cells']} cells (G2: {dk['G2']['verdict']}; shared: {sk['G2']['cells_equivalent']} of {sk['G2']['cells']}, {sk['G2']['verdict']}). "
 + f"Mean regret relative to per-scenario tuning was {dk['G3']['regret_m'][0]:.3f} (dual), {sk['G3']['regret_m'][0]:.3f} (shared) and {dk['G3']['regret_fq'][0]:.3f} (full-quadratic NLMS) (G3: dual {dk['G3']['verdict']}, shared {sk['G3']['verdict']}). "
 + f"The frozen shared and dual models differed by $\\Delta={h['G4']['pooled_diff_shared_minus_dual'][0]:+.3f}$ (G4: {h['G4']['verdict']}). "
 + r"These are synthetic robustness results; a real chronological stream remains to be tested.")
open(os.path.join(OUT if SMOKE else HERE, "exp09_summary.tex"), "w").write(sumtxt + "\n")
print(json.dumps({m: {g: H['primary_perrank'][m][g]['verdict'] for g in ('G1', 'G2', 'G3')} for m in FOCAL}), H["primary_perrank"]["G4"]["verdict"])
print("analysis written to", OUT if SMOKE else HERE)

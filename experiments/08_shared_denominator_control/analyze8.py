#!/usr/bin/env python3
"""Exp08 analysis: mechanical selection on tuning seeds, eval statistics, H1/H2 verdicts, gap fraction, tables."""
import os, json, glob, csv
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json")))
RAW = os.path.join(HERE, "results/raw"); OUT = os.path.join(HERE, "results"); os.makedirs(OUT, exist_ok=True)
MARGIN = 0.01; TUNE = CFG["tuning_seeds"]; EVAL = CFG["eval_seeds"]; NZ = 0.1
G = CFG["grids"]; MUA_PRIM = G["step_mu_a_primary"]; MUA_ALL = MUA_PRIM + G["step_mu_a_extension"]; MUW = G["step_mu_w"]
import sys; sys.path.insert(0, HERE); import oadapt8 as O8

data = {}
for fn in glob.glob(os.path.join(RAW, "task_*.json")):
    t = json.load(open(fn)); data[(t["scenario"], t["rank"], t["seed"])] = t
CELLS = [(s, r, "k1x") for s in CFG["cells_k1x"]["scenarios"] for r in CFG["cells_k1x"]["ranks"]] + \
        [(s, r, "k2x") for s in CFG["cells_k2x"]["scenarios"] for r in CFG["cells_k2x"]["ranks"]]
missing = [(s, r, sd) for (s, r, w) in CELLS for sd in TUNE + EVAL if (s, r, sd) not in data]
print("tasks loaded", len(data), "missing", len(set(missing)))

def wcsv(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, keys); w.writeheader(); [w.writerow(r) for r in rows]

def select(scen, rank, meth, grid):
    lst0 = data[(scen, rank, TUNE[0])]["methods"][meth]
    idx = list(range(len(lst0)))
    if meth.startswith(("dual", "shared")) and grid == "primary":
        idx = [i for i in idx if lst0[i]["cfg"]["mu_a"] <= max(MUA_PRIM) + 1e-12]
    best, bv, ndiv = None, np.inf, 0
    for i in idx:
        vals = [data[(scen, rank, sd)]["methods"][meth][i] for sd in TUNE]
        if any(v["diverged"] or v["obs_mse"] is None for v in vals): ndiv += 1; continue
        m = np.mean([v["obs_mse"] for v in vals])
        if m < bv: bv, best = m, i
    cf = lst0[best]["cfg"]; edge = ""
    if meth.startswith(("dual", "shared")):
        axa = MUA_PRIM if grid == "primary" else MUA_ALL
        e = []
        if cf["mu_a"] in (min(axa), max(axa)): e.append(f"mu_a {'low' if cf['mu_a']==min(axa) else 'high'} edge")
        if cf["mu_w"] in (min(MUW), max(MUW)): e.append(f"mu_w {'low' if cf['mu_w']==min(MUW) else 'high'} edge")
        edge = "; ".join(e)
    else:
        key = list(cf)[0]; ax = [c["cfg"][key] for c in lst0]
        if cf[key] in (min(ax), max(ax)): edge = f"{key} {'low' if cf[key]==min(ax) else 'high'} edge"
    return best, cf, edge, ndiv, bv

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

sel_rows, per_rows, summ, pair_rows, gap_rows = [], [], {}, [], []
SEL = {}
for grid in ("primary", "extended"):
    for (s, r, w) in CELLS:
        for meth in [f"sq_{w}", f"shared_{w}", f"dual_{w}", "fq_nlms", "rls_trunc"]:
            if grid == "extended" and not meth.startswith(("dual", "shared")): SEL[(grid, s, r, w, meth)] = SEL[("primary", s, r, w, meth)]; continue
            i, cf, edge, ndiv, bv = select(s, r, meth, grid)
            ev = [data[(s, r, sd)]["methods"][meth][i] for sd in EVAL]
            nr = [None if e["diverged"] else e["avg_nrmse"] for e in ev]
            gr = [e.get("mean_Ga_over_G") for e in ev]
            SEL[(grid, s, r, w, meth)] = dict(i=i, cfg=cf, edge=edge, nr=nr, quarters=[e["quarter_nrmse"] for e in ev],
                                             ratio=float(np.mean(gr)) if gr[0] is not None else None, ndiv=ndiv)
            sel_rows.append(dict(grid=grid, scenario=s, rank=r, width=w, method=meth, cfg=json.dumps(cf), edge_flag=edge,
                                 tuning_obs_mse=bv, configs_excluded_diverged=ndiv, eval_diverged=sum(x is None for x in nr),
                                 mean_Ga_over_G_eval=SEL[(grid, s, r, w, meth)]["ratio"]))

def cellstats(grid):
    res = {}
    for (s, r, w) in CELLS:
        M = {m: SEL[(grid, s, r, w, m)] for m in [f"sq_{w}", f"shared_{w}", f"dual_{w}", "fq_nlms", "rls_trunc"]}
        st = {m: boot(M[m]["nr"]) for m in M}
        def pair(A, Bm):
            a, b = M[A]["nr"], M[Bm]["nr"]; ok = [j for j in range(len(a)) if a[j] is not None and b[j] is not None]
            dm, lo, hi = boot([a[j] - b[j] for j in ok])
            return dict(A=A, B=Bm, n=len(ok), diff_mean=dm, diff_lo=lo, diff_hi=hi, verdict=verdict(lo, hi))
        prs = [pair(f"dual_{w}", f"shared_{w}"), pair(f"dual_{w}", f"sq_{w}"), pair(f"shared_{w}", f"sq_{w}"),
               pair(f"dual_{w}", "rls_trunc"), pair(f"dual_{w}", "fq_nlms")]
        sq, sh, du = (np.array(M[m]["nr"], float) for m in (f"sq_{w}", f"shared_{w}", f"dual_{w}"))
        ok = np.isfinite(sq) & np.isfinite(sh) & np.isfinite(du); sq, sh, du = sq[ok], sh[ok], du[ok]
        gap = sq.mean() - du.mean()
        if gap > MARGIN:
            F = (sq.mean() - sh.mean()) / gap
            ii = rng.integers(0, len(sq), (NB, len(sq)))
            gb = sq[ii].mean(1) - du[ii].mean(1); Fb = (sq[ii].mean(1) - sh[ii].mean(1)) / np.where(np.abs(gb) > 1e-12, gb, np.nan)
            Fl, Fh = np.nanpercentile(Fb, 2.5), np.nanpercentile(Fb, 97.5)
        else: F = Fl = Fh = None
        res[(s, r, w)] = dict(M=M, st=st, pairs=prs, gap=float(gap), F=F, F_lo=Fl, F_hi=Fh)
    return res

R = {g: cellstats(g) for g in ("primary", "extended")}
H1C = [("eigdrift", 2, "k1x"), ("eigdrift", 4, "k1x"), ("eigdrift", 8, "k1x"), ("eigdrift", 4, "k2x"), ("eigdrift", 8, "k2x"), ("mixed", 4, "k2x"), ("mixed", 8, "k2x")]
H2C = [(s, r, "k1x") for s in ("rotate_slow", "rotate_fast") for r in (2, 4, 8)]
def verdicts(g):
    p = lambda c: R[g][c]["pairs"][0]
    h1 = [c for c in H1C if p(c)["diff_hi"] < -MARGIN]; h1c = [c for c in H1C if p(c)["diff_lo"] > MARGIN]
    h2 = [c for c in H2C if p(c)["diff_lo"] >= -MARGIN and p(c)["diff_hi"] <= MARGIN]
    n1 = len(h1); v1 = "SUPPORTED" if n1 == 7 else ("PARTIALLY SUPPORTED" if n1 >= 1 else "NOT SUPPORTED")
    v2 = "PASS" if len(h2) == 6 else "FAIL"
    return dict(H1=v1, H1_cells_supporting=[f"{a} r{b} {c}" for a, b, c in h1], H1_count=f"{n1}/7",
                H1_k1x_subset=f"{sum(1 for c in h1 if c[2]=='k1x')}/3", H1_contrary_cells=[f"{a} r{b} {c}" for a, b, c in h1c],
                H2=v2, H2_count=f"{len(h2)}/6", H2_cells_passing=[f"{a} r{b} {c}" for a, b, c in h2])
V = {g: verdicts(g) for g in R}
json.dump(V, open(f"{OUT}/verdicts.json", "w"), indent=1)

for g in R:
    for c, x in R[g].items():
        s, r, w = c
        for m, (mu, lo, hi) in x["st"].items():
            per_rows.append(dict(grid=g, scenario=s, rank=r, width=w, method=m, mean_nrmse=mu, ci_lo=lo, ci_hi=hi, cfg=json.dumps(x["M"][m]["cfg"]),
                                 ops=O8.cost(m, r)["ops_total"], state_floats=O8.cost(m, r)["state_floats"],
                                 quarter_means=json.dumps([float(np.mean([q[k] for q in x["M"][m]["quarters"] if q[k] is not None])) for k in range(4)])))
        for pz in x["pairs"]: pair_rows.append(dict(grid=g, scenario=s, rank=r, width=w, **pz))
        gap_rows.append(dict(grid=g, scenario=s, rank=r, width=w, sq_minus_dual=x["gap"], F_shared_closes=x["F"], F_lo=x["F_lo"], F_hi=x["F_hi"]))
wcsv(f"{OUT}/selected_hparams.csv", sel_rows); wcsv(f"{OUT}/cell_summary.csv", per_rows); wcsv(f"{OUT}/paired_diffs.csv", pair_rows); wcsv(f"{OUT}/gap_fraction.csv", gap_rows)
ps = []
for (s, r, w) in CELLS:
    for m in [f"sq_{w}", f"shared_{w}", f"dual_{w}", "fq_nlms", "rls_trunc"]:
        for g in ("primary", "extended"):
            if g == "extended" and not m.startswith(("dual", "shared")): continue
            for sd, v in zip(EVAL, SEL[(g, s, r, w, m)]["nr"]): ps.append(dict(grid=g, scenario=s, rank=r, width=w, method=m, seed=sd, avg_nrmse=v))
wcsv(f"{OUT}/per_seed.csv", ps)

# ---------------- markdown tables
f4 = lambda v: "n/a" if v is None else f"{v:.4f}"
def fd(p): return f"{p['diff_mean']:+.4f} [{p['diff_lo']:+.4f}, {p['diff_hi']:+.4f}]"
md = []
for g in ("primary", "extended"):
    md.append(f"\n## Grid: {g}  —  H1 {V[g]['H1']} ({V[g]['H1_count']}; k=r subset {V[g]['H1_k1x_subset']}; contrary {V[g]['H1_contrary_cells']}), H2 {V[g]['H2']} ({V[g]['H2_count']})\n")
    md.append("| Cell | sq | shared_sep | dual | fq_nlms | rls_trunc | Δ dual−shared [95% CI] | verdict | Δ shared−sq | F (closed by shared) [CI] |")
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    for c in CELLS:
        x = R[g][c]; s, r, w = c; st = x["st"]
        ci = lambda m: f"{st[m][0]:.4f} [{st[m][1]:.4f}, {st[m][2]:.4f}]"
        Fs = "no gap" if x["F"] is None else f"{x['F']:.2f} [{x['F_lo']:.2f}, {x['F_hi']:.2f}]"
        md.append(f"| {s} r{r} {w} | {ci('sq_'+w)} | {ci('shared_'+w)} | {ci('dual_'+w)} | {ci('fq_nlms')} | {ci('rls_trunc')} | {fd(x['pairs'][0])} | {x['pairs'][0]['verdict']} | {fd(x['pairs'][2])} | {Fs} |")
md.append("\n## Selected step sizes (tuning seeds), edge flags and mean G_a/G (eval seeds)\n")
md.append("| grid | cell | sq μ | shared μ_a, μ_w | dual μ_a, μ_w | shared G_a/G | dual G_a/G | edges |"); md.append("|---|---|---|---|---|---|---|---|")
for g in ("primary", "extended"):
    for (s, r, w) in CELLS:
        a, b, cq = SEL[(g, s, r, w, f"shared_{w}")], SEL[(g, s, r, w, f"dual_{w}")], SEL[(g, s, r, w, f"sq_{w}")]
        ed = "; ".join(f"{n}: {z['edge']}" for n, z in (("sq", cq), ("shared", a), ("dual", b)) if z["edge"])
        md.append(f"| {g} | {s} r{r} {w} | {cq['cfg']['mu']} | {a['cfg']['mu_a']}, {a['cfg']['mu_w']} | {b['cfg']['mu_a']}, {b['cfg']['mu_w']} | {a['ratio']:.3f} | {b['ratio']:.3f} | {ed} |")
md.append("\n## Quarter-stream nRMSE (primary grid; mean over eval seeds; quarters of 4000 samples)\n")
md.append("| Cell | sq | shared_sep | dual |"); md.append("|---|---|---|---|")
for (s, r, w) in CELLS:
    row = [f"{s} r{r} {w}"]
    for m in (f"sq_{w}", f"shared_{w}", f"dual_{w}"):
        Q = SEL[("primary", s, r, w, m)]["quarters"]; row.append(" / ".join(f"{np.mean([q[k] for q in Q if q[k] is not None]):.3f}" for k in range(4)))
    md.append("| " + " | ".join(row) + " |")
open(f"{OUT}/report_tables.md", "w").write("\n".join(md) + "\n")

# ---------------- LaTeX booktabs table (primary grid)
L = [r"\begin{table}[t]", r"\centering", r"\small",
     r"\caption{Exp08 shared-denominator control (noise 0.1, " + str(len(EVAL)) + r" fresh evaluation seeds, stream-average clean nRMSE, mean). \emph{sq}: one step size, one shared denominator; \emph{shared}: separate $\mu_a,\mu_w$, one shared denominator; \emph{dual}: separate $\mu_a,\mu_w$ and separate denominators. $\Delta$ = dual $-$ shared with paired 95\% bootstrap CI; margin 0.01. $F$ = fraction of the sq$\to$dual gap closed by shared (only where the gap exceeds 0.01).}",
     r"\label{tab:exp08}", r"\begin{tabular}{llrrrrrr}", r"\toprule",
     r"Scenario & $k$ & sq & shared & dual & $\Delta$ (dual$-$shared) [95\% CI] & $F$ & RLS-trunc \\", r"\midrule"]
nm = {"rotate_slow": "Rotate slow", "rotate_fast": "Rotate fast", "eigdrift": "Sign change", "mixed": "Mixed"}
for (s, r, w) in CELLS:
    x = R["primary"][(s, r, w)]; st = x["st"]; p = x["pairs"][0]
    Fs = "--" if x["F"] is None else f"{x['F']:.2f}"
    L.append(f"{nm[s]}, $r={r}$ & ${'r' if w=='k1x' else '2r'}$ & {st['sq_'+w][0]:.4f} & {st['shared_'+w][0]:.4f} & {st['dual_'+w][0]:.4f} & ${p['diff_mean']:+.4f}$ [${p['diff_lo']:+.4f}$, ${p['diff_hi']:+.4f}$] & {Fs} & {st['rls_trunc'][0]:.4f} \\\\")
L += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
open(os.path.join(HERE, "exp08_table.tex"), "w").write("\n".join(L) + "\n")
print(json.dumps(V, indent=1))

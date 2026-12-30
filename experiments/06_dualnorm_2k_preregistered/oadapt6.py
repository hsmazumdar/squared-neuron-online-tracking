#!/usr/bin/env python3
"""Exp06: PREREGISTERED fresh-seed confirmation of dual-normalised squared NLMS with k=2r and of the stalled-unit
re-seeding fix on the full dual-norm step-size grid.  Two phases (selection frozen before any evaluation seed runs):
  tune   : tuning seeds 4000-4002, full grids, per-config metrics stored (no curves)
  select : mechanical selection rule -> results/selected_hparams.json/.csv (lowest mean observed-label MSE over tuning seeds)
  eval   : evaluation seeds 400-411, only the selected config per (scenario, rank, noise, method); metrics + curves stored
Stream generator, baselines and cost model are imported unchanged from oadapt6_base.py (byte copy of exp04 oadapt4.py =
exp05 oadapt5_base.py; it reads ./config.json).  The dual-norm / re-seeding runner is exp05's run_dual, unchanged."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, math, time, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import oadapt6_base as OB
np.seterr(all="ignore")
CFG = OB.CFG; d = OB.d; B = OB.B; T = OB.T; C = OB.C; addc = OB.addc; scale = OB.scale; total = OB.total
FX = CFG["fix"]
METHODS = ["static", "squared_k1x", "dual_k1x", "dual_k2x", "fix_k1x", "fix_k2x", "fq_nlms", "rls_trunc", "rls_full", "rt_win"]

# ---------------------------------------------------------------- cost model additions (exp05, generalised to k units)
def dual_cost(k):
    return addc(OB.pred_sq(k), OB.upd_coef_nlms(k), OB.upd_w_step(k)), k * d + k + d + 1
def stall_cost(k, Ts):
    ce = FX["check_every"]
    chk = C(squarings=k * d, adds=k * (d - 1) + k, mults=k + 1, relu_cmp=(k - 1) + k)
    rs = C(adds=k - 1, mults=1 + d + 1, divs=1)
    return addc(scale(chk, 1.0 / ce), scale(rs, k / Ts))
def tracker_cost():
    rn = FX["oja_renorm_every"]
    per = C(adds=1 + 2 * ((d - 1) + d + 2) + 2, mults=1 + 2 * (d + 1 + d + 1 + 1) + 3, squarings=2, divs=1)
    renorm = C(squarings=2 * d, adds=2 * (d - 1), mults=2 * d, divs=2)
    return addc(per, scale(renorm, 1.0 / rn))
def method_cost6(method, rank, cfg):
    k = rank
    if method == "dual_k1x": c, mem = dual_cost(k); strat = "dual-NLMS"
    elif method == "dual_k2x": c, mem = dual_cost(2 * k); strat = "dual-NLMS k=2r"
    elif method in ("fix_k1x", "fix_k2x"):
        kk = k if method == "fix_k1x" else 2 * k
        c, mem = dual_cost(kk); c = addc(c, stall_cost(kk, cfg["Ts"]), tracker_cost()); mem += kk + 2 * d + 3
        strat = f"dual-NLMS k={'r' if kk == k else '2r'} + reseed(resid tracker)"
    else:
        return OB.method_cost(method, rank, cfg)
    out = dict(c); out["ops_total"] = total(c); out["state_floats"] = mem; out["cost_strategy"] = strat
    return out
def deployed_params6(method, rank):
    k = rank
    if method in ("dual_k1x", "fix_k1x"): return k * d + k + d + 1
    if method in ("dual_k2x", "fix_k2x"): return 2 * k * d + 2 * k + d + 1
    return OB.deployed_params(method, rank)

# ---------------------------------------------------------------- dual-normalised squared NLMS with optional stalled-unit re-seeding (exp05 run_dual, unchanged)
def run_dual(S, m0, cfgs, rank, fix=None, rseed=0):
    X, yo, yc = S["X"], S["yo"], S["yc"]
    M = len(cfgs); k = len(m0["b"])
    A = lambda key, dv=0.0: np.array([c.get(key, dv) for c in cfgs], float)
    mua, muw = A("mu_a"), A("mu_w")
    W = np.repeat((np.sqrt(np.abs(m0["b"]))[:, None] * m0["U"])[None], M, 0)
    a = np.repeat(np.sign(m0["b"])[None], M, 0).astype(float); a[a == 0] = 1.0
    v = np.repeat(m0["v"][None], M, 0).copy(); c = np.full(M, float(m0["c"]))
    E2 = np.empty((M, T)); Eo = np.zeros(M); div = np.zeros(M, bool)
    ae = CFG["angle_every"]; ang = np.full((M, T // ae), np.nan); eps = CFG["nlms_eps"]
    nres = np.zeros(M, int); rng = np.random.default_rng(rseed)
    if fix:
        tau, Ts = A("tau"), A("Ts"); cnt = np.zeros((M, k)); ce = FX["check_every"]
    if fix == "resid":
        eta = A("eta"); beta = FX["beta"]
        up = rng.standard_normal((M, d)); up /= np.linalg.norm(up, axis=1, keepdims=True)
        um = rng.standard_normal((M, d)); um /= np.linalg.norm(um, axis=1, keepdims=True)
        gp = np.zeros(M); gm = np.zeros(M); gt = np.zeros(M)
    for t in range(T):
        n = B + t; x = X[n]
        if t % ae == 0: OB._angles_from_WaQ(W, a, S["U_all"][n], ang, t // ae, rank)
        p = W @ x; p2 = p * p
        yh = c + v @ x + (a * p2).sum(1)
        div |= OB.bad(yh)
        E2[:, t] = (yh - yc[n]) ** 2; e = yo[n] - yh; Eo += e * e
        xx = x @ x; gc = 1 + xx + (p2 * p2).sum(1)
        sa = mua * e / (gc + eps); s = 2 * a * p
        gw = gc + (s * s).sum(1) * xx; sw = muw * e / (gw + eps)
        W += (sw[:, None] * s)[:, :, None] * x[None, None, :]
        c += sa; v += sa[:, None] * x; a += sa[:, None] * p2
        if fix == "resid":
            qp = up @ x; qm = um @ x; g = eta * e / (1 + xx)
            up += (g * qp)[:, None] * x; um -= (g * qm)[:, None] * x
            gp += beta * (e * qp * qp - gp); gm += beta * (-e * qm * qm - gm); gt += beta * (e * xx / (d + 2) - gt)
            if t % FX["oja_renorm_every"] == FX["oja_renorm_every"] - 1:
                up /= np.linalg.norm(up, axis=1, keepdims=True) + 1e-300; um /= np.linalg.norm(um, axis=1, keepdims=True) + 1e-300
        if fix and t % ce == ce - 1:
            r = np.abs(a) * (W * W).sum(2)
            st = r < (tau * r.max(1))[:, None]
            cnt = np.where(st, cnt + ce, 0.0)
            due = (cnt >= Ts[:, None]) & np.isfinite(r)
            if due.any():
                for i, j in zip(*np.nonzero(due)):
                    rbar = r[i].mean()
                    if fix == "resid":
                        if gp[i] - gt[i] >= gm[i] + gt[i]: u, sg = up[i].copy(), 1.0
                        else: u, sg = um[i].copy(), -1.0
                        u /= np.linalg.norm(u) + 1e-300
                    else:
                        u = rng.standard_normal(d); u /= np.linalg.norm(u); sg = -np.sign(a[i, j]) or 1.0
                    W[i, j] = u * math.sqrt(rbar); a[i, j] = sg * 2 * tau[i]; cnt[i, j] = 0.0; nres[i] += 1
    return E2, Eo / T, ang, div, nres

# ---------------------------------------------------------------- grids
def full_grids(smoke=False):
    G = CFG["grids"]
    g = {}
    g["static"] = [{}]
    g["squared_k1x"] = [{"mu": u} for u in G["nlms_mu"]]
    g["dual_k1x"] = [dict(mu_a=x, mu_w=y) for x in G["dual_mu_a"] for y in G["dual_mu_w"]]
    g["dual_k2x"] = list(g["dual_k1x"])
    g["fix_k1x"] = [dict(mu_a=x, mu_w=y, tau=ta, Ts=ts, eta=et) for x in G["dual_mu_a"] for y in G["dual_mu_w"]
                    for ta in G["fix_tau"] for ts in G["fix_Ts"] for et in G["fix_eta"]]
    g["fix_k2x"] = list(g["fix_k1x"])
    g["fq_nlms"] = [{"mu": u} for u in G["fq_mu"]]
    g["rls"] = [{"lambda": l} for l in G["rls_lambda"]]
    g["rt_win"] = dict(W=G["window_W"], alpha=G["window_alpha"], R=G["window_R"])
    if smoke:
        for kk in ("squared_k1x", "fq_nlms", "rls"): g[kk] = g[kk][::3]
        for kk in ("dual_k1x", "dual_k2x"): g[kk] = g[kk][::11]
        for kk in ("fix_k1x", "fix_k2x"): g[kk] = g[kk][::89]
        g["rt_win"] = dict(W=G["window_W"][::2], alpha=G["window_alpha"][1:3], R=G["window_R"][:2])
    return g

def task_tag(scen, rank, seed, noise): return f"{scen}_r{rank}_s{seed}_n{noise:.2f}"

def run_task(args):
    """phase 'tune': all configs, no curves; phase 'eval': grids = selected single configs, curves saved."""
    scen, rank, seed, noise, outdir, phase, grids = args
    tag = task_tag(scen, rank, seed, noise); fn = os.path.join(outdir, f"task_{tag}.json")
    if os.path.exists(fn): return fn, 0.0
    t0 = time.time(); S = OB.make_stream(scen, rank, seed, noise); X, yo = S["X"], S["yo"]
    m0, al0, al02 = OB.burnin_select(X[:B], yo[:B], rank)
    m0b, _, _ = OB.burnin_select(X[:B], yo[:B], 2 * rank)
    out = dict(scenario=scen, rank=rank, seed=seed, noise=noise, phase=phase, burnin_alpha=al0, burnin_alpha_refit=al02,
               burnin_nrmse_clean=float(np.sqrt(np.mean((OB.pred_model(m0, X[:B]) - S["yc"][:B]) ** 2))), methods={}, timing={})
    curves = {}; aev = CFG["angle_curve_every"] // CFG["angle_every"]
    def put(name, cfgs, E2, Eo, ang, div, extra=None):
        lst = []
        for i, cf in enumerate(cfgs):
            r, cv = OB.summarize(E2[i], Eo[i], None if ang is None else ang[i], div[i], scen)
            r["cfg"] = cf
            if extra is not None: r["n_reseeds"] = int(extra[i])
            if phase == "tune": r.pop("recovery", None); r.pop("seg_final1000_nrmse", None)
            lst.append(r)
            if phase == "eval":
                curves[f"E|{name}"] = cv
                if ang is not None: curves[f"A|{name}"] = ang[i][::aev].astype(np.float32)
        out["methods"][name] = lst
    def tm(name, t_): out["timing"][name] = round(time.time() - t_, 3)
    rs = (seed * 1000003 + rank * 101 + OB.SCEN[scen] * 7 + int(noise * 1000)) % (2 ** 31)
    tt = time.time(); put("static", [{}], *OB.run_static(S, m0, rank)); tm("static", tt)
    g = grids[(scen, rank, noise)] if isinstance(grids, dict) and (scen, rank, noise) in grids else grids
    tt = time.time(); mus = [c["mu"] for c in g["squared_k1x"]]; put("squared_k1x", g["squared_k1x"], *OB.run_squared(S, m0, mus, rank)); tm("squared_k1x", tt)
    tt = time.time(); E2, Eo, ang, dv, _ = run_dual(S, m0, g["dual_k1x"], rank); put("dual_k1x", g["dual_k1x"], E2, Eo, ang, dv); tm("dual_k1x", tt)
    tt = time.time(); E2, Eo, ang, dv, _ = run_dual(S, m0b, g["dual_k2x"], rank); put("dual_k2x", g["dual_k2x"], E2, Eo, ang, dv); tm("dual_k2x", tt)
    tt = time.time(); E2, Eo, ang, dv, nr = run_dual(S, m0, g["fix_k1x"], rank, fix="resid", rseed=rs + 1); put("fix_k1x", g["fix_k1x"], E2, Eo, ang, dv, nr); tm("fix_k1x", tt)
    tt = time.time(); E2, Eo, ang, dv, nr = run_dual(S, m0b, g["fix_k2x"], rank, fix="resid", rseed=rs + 3); put("fix_k2x", g["fix_k2x"], E2, Eo, ang, dv, nr); tm("fix_k2x", tt)
    tt = time.time(); th0 = OB.burnin_theta(X[:B], yo[:B], al0); fqm = [c["mu"] for c in g["fq_nlms"]]; put("fq_nlms", g["fq_nlms"], *OB.run_fq(S, th0, fqm, rank)); tm("fq_nlms", tt)
    # RLS: one pass runs both full and truncated for a lambda list; eval passes the union of the two selected lambdas
    lams = sorted(set([c["lambda"] for c in g["rls_trunc"]] + [c["lambda"] for c in g["rls_full"]])) if "rls_trunc" in g else [c["lambda"] for c in g["rls"]]
    tt = time.time(); rf, rt = OB.run_rls(S, lams, rank, al0)
    if "rls_trunc" in g:
        it = lams.index(g["rls_trunc"][0]["lambda"]); iff = lams.index(g["rls_full"][0]["lambda"])
        put("rls_full", g["rls_full"], *[z[iff:iff + 1] if isinstance(z, np.ndarray) and z.ndim >= 1 else z for z in rf])
        put("rls_trunc", g["rls_trunc"], *[z[it:it + 1] if isinstance(z, np.ndarray) and z.ndim >= 1 else z for z in rt])
    else:
        put("rls_full", [{"lambda": l} for l in lams], *rf); put("rls_trunc", [{"lambda": l} for l in lams], *rt)
    tm("rls", tt)
    w = g["rt_win"]
    if isinstance(w, list):   # eval: single selected config
        cf = w[0]; tt = time.time(); E2, Eo, ang, dv, cfl = OB.run_window_fast(S, [cf["W"]], [cf["alpha"]], [cf["R"]], rank)
    else:
        tt = time.time(); E2, Eo, ang, dv, cfl = OB.run_window_fast(S, w["W"], w["alpha"], w["R"], rank)
    put("rt_win", cfl, E2, Eo, ang, dv); tm("rt_win", tt)
    out["seconds"] = time.time() - t0
    if phase == "eval": np.savez_compressed(os.path.join(outdir, f"curves_{tag}.npz"), **curves)
    json.dump(out, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    return fn, out["seconds"]

# ---------------------------------------------------------------- selection (mechanical; tuning seeds only)
def select(tune_dir, seeds, scens, ranks, noises):
    sel = {}; rows = []
    for sc in scens:
        for r in ranks:
            for nz in noises:
                tt = [json.load(open(os.path.join(tune_dir, f"task_{task_tag(sc, r, s, nz)}.json"))) for s in seeds]
                for u in METHODS:
                    lst = tt[0]["methods"][u]; scores = []
                    for i in range(len(lst)):
                        v = [t["methods"][u][i]["obs_mse"] for t in tt]
                        scores.append(float(np.mean(v)) if all(x is not None for x in v) else float("inf"))
                    i = int(np.argmin(scores)); cf = lst[i]["cfg"]; edges = []
                    for key in cf:
                        vals = sorted(set(x["cfg"][key] for x in lst))
                        if len(vals) > 1 and cf[key] in (vals[0], vals[-1]): edges.append(f"{key}={'low' if cf[key] == vals[0] else 'high'}")
                    sel[f"{sc}|{r}|{nz}|{u}"] = cf
                    rows.append(dict(scenario=sc, rank=r, noise=nz, method=u, cfg=json.dumps(cf), cfg_index=i, n_configs=len(lst), tuning_obs_mse=scores[i],
                                     n_configs_diverged_on_tuning=int(np.sum(~np.isfinite(scores))), at_grid_edge=";".join(edges)))
    return sel, rows

def eval_grids(sel, scens, ranks, noises):
    out = {}
    for sc in scens:
        for r in ranks:
            for nz in noises:
                g = {u: [sel[f"{sc}|{r}|{nz}|{u}"]] for u in METHODS}
                out[(sc, r, nz)] = g
    return out

def wcsv(path, rows):
    import csv
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, keys); w.writeheader(); [w.writerow(r) for r in rows]

def run_pool(tasks, nw, label):
    import concurrent.futures as cf, multiprocessing as mp
    todo = [t for t in tasks if not os.path.exists(os.path.join(t[4], f"task_{task_tag(*t[:4])}.json"))]
    print(f"[{label}] {len(tasks)} tasks, {len(tasks)-len(todo)} already done, {len(todo)} to run, workers={nw}", flush=True)
    t0 = time.time(); done = 0; nerr = 0
    with cf.ProcessPoolExecutor(max_workers=nw, mp_context=mp.get_context("fork")) as ex:
        futs = {ex.submit(run_task, t): t for t in todo}
        for fu in cf.as_completed(futs):
            t = futs[fu]
            try:
                _, sec = fu.result(); done += 1
                print(f"[{label} {time.time()-t0:7.1f}s] done {done}/{len(todo)} {t[0]} rank={t[1]} seed={t[2]} noise={t[3]} ({sec:.1f}s)", flush=True)
            except Exception as e:
                import traceback; nerr += 1; print(f"ERROR task {t[:4]}: {e!r}\n{traceback.format_exc()}", flush=True)
    print(f"[{label}] finished: {done}/{len(todo)} ok, {nerr} errors, in {time.time()-t0:.1f}s", flush=True)
    return nerr

def cmd_sweep(a):
    ranks = CFG["ranks"]; scens = CFG["scenarios"]; noises = CFG["noise_levels"]
    base = os.path.join(HERE, "results", "smoke" if a.smoke else "")
    tdir = os.path.join(base, "raw_tune"); edir = os.path.join(base, "raw_eval")
    os.makedirs(tdir, exist_ok=True); os.makedirs(edir, exist_ok=True)
    tseeds = CFG["tuning_seeds"]; eseeds = CFG["eval_seeds"]
    if a.smoke: tseeds = [CFG["smoke_seeds"][0]]; eseeds = [CFG["smoke_seeds"][1]]; ranks = [2, 8]; noises = [0.1]
    if a.ranks: ranks = [int(x) for x in a.ranks.split(",")]
    if a.scens: scens = a.scens.split(",")
    nw = a.workers or CFG["workers"]; G = full_grids(a.smoke)
    if a.phase in ("all", "tune"):
        tasks = [(sc, r, s, n, tdir, "tune", G) for r in sorted(ranks, reverse=True) for sc in scens for s in tseeds for n in noises]
        if run_pool(tasks, nw, "tune"): print("tuning errors -> stop", flush=True); return
    if a.phase in ("all", "select"):
        sel, rows = select(tdir, tseeds, scens, ranks, noises)
        selp = os.path.join(base, "selected_hparams.json")
        json.dump(sel, open(selp, "w"), indent=0); wcsv(os.path.join(base, "selected_hparams.csv"), rows)
        print(f"[select] {len(sel)} selections written (edge selections: {sum(1 for r in rows if r['at_grid_edge'])})", flush=True)
    if a.phase in ("all", "eval"):
        sel = json.load(open(os.path.join(base, "selected_hparams.json")))
        EG = eval_grids(sel, scens, ranks, noises)
        tasks = [(sc, r, s, n, edir, "eval", EG) for s in eseeds for r in sorted(ranks, reverse=True) for sc in scens for n in noises]
        run_pool(tasks, nw, "eval")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("sweep"); s.add_argument("--smoke", action="store_true"); s.add_argument("--phase", default="all", choices=["all", "tune", "select", "eval"])
    s.add_argument("--workers", type=int, default=0); s.add_argument("--ranks", default=""); s.add_argument("--scens", default="")
    b = sp.add_parser("bench"); b.add_argument("--rank", type=int, default=8); b.add_argument("--scen", default="mixed")
    a = ap.parse_args()
    if a.cmd == "sweep": cmd_sweep(a)
    else:
        import tempfile; td = tempfile.mkdtemp()
        fn, sec = run_task((a.scen, a.rank, 9003, 0.1, td, "tune", full_grids(False)))
        o = json.load(open(fn)); print("bench seconds", round(sec, 1), o["timing"], {k: len(v) for k, v in o["methods"].items()})

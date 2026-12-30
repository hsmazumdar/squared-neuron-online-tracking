#!/usr/bin/env python3
"""Exp08: preregistered shared-denominator control for dual-normalised squared NLMS.
Generator, baselines (run_squared, run_fq, run_rls), burn-in and cost model are imported unchanged from
oadapt8_base.py (byte copy of exp05 oadapt5_base.py / exp06 oadapt6_base.py, sha256 8b7ccf79...eeda).
Subcommands: sweep [--smoke] [--phase tune|eval|all]."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, time, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import oadapt8_base as OB
np.seterr(all="ignore")
CFG = OB.CFG; d = OB.d; B = OB.B; T = OB.T; C = OB.C; addc = OB.addc; total = OB.total
G = CFG["grids"]
STEP = [dict(mu_a=x, mu_w=y) for x in G["step_mu_a_primary"] + G["step_mu_a_extension"] for y in G["step_mu_w"]]

# ---------------------------------------------------------------- cost model (exp05 conventions)
def cost(method, rank):
    k = 2 * rank if method.endswith("k2x") else rank
    if method.startswith("sq"): c = addc(OB.pred_sq(k), OB.upd_sq_nlms(k)); mem = k * d + k + d + 1
    elif method.startswith("shared"):   # as sq, but g=e/G then mu_a*g and mu_w*g: one extra mult
        c = addc(OB.pred_sq(k), OB.upd_sq_nlms(k), C(mults=1)); mem = k * d + k + d + 1
    elif method.startswith("dual"): c = addc(OB.pred_sq(k), OB.upd_coef_nlms(k), OB.upd_w_step(k)); mem = k * d + k + d + 1
    else:
        o = OB.method_cost(method, rank, None); return dict(ops_total=o["ops_total"], state_floats=o.get("state_floats"))
    return dict(c, ops_total=total(c), state_floats=mem)

# ---------------------------------------------------------------- dual / shared_sep in one vectorised batch
def run_family(S, m0, cfgs, rank):
    """cfgs: dicts with mode in {'dual','shared'}, mu_a, mu_w.  Identical to exp05 run_dual for mode='dual';
    mode='shared' replaces the c,v,a denominator G_a by the joint denominator G used for W (and by sq)."""
    X, yo, yc = S["X"], S["yo"], S["yc"]
    M = len(cfgs); k = len(m0["b"])
    mua = np.array([c["mu_a"] for c in cfgs], float); muw = np.array([c["mu_w"] for c in cfgs], float)
    shared = np.array([c["mode"] == "shared" for c in cfgs])
    W = np.repeat((np.sqrt(np.abs(m0["b"]))[:, None] * m0["U"])[None], M, 0)
    a = np.repeat(np.sign(m0["b"])[None], M, 0).astype(float); a[a == 0] = 1.0
    v = np.repeat(m0["v"][None], M, 0).copy(); c = np.full(M, float(m0["c"]))
    E2 = np.empty((M, T)); Eo = np.zeros(M); div = np.zeros(M, bool)
    ae = CFG["angle_every"]; ang = np.full((M, T // ae), np.nan); eps = CFG["nlms_eps"]
    ratio = np.zeros(M)      # running sum of G_a/G  (a-step attenuation a shared denominator imposes)
    for t in range(T):
        n = B + t; x = X[n]
        if t % ae == 0: OB._angles_from_WaQ(W, a, S["U_all"][n], ang, t // ae, rank)
        p = W @ x; p2 = p * p
        yh = c + v @ x + (a * p2).sum(1)
        div |= OB.bad(yh)
        E2[:, t] = (yh - yc[n]) ** 2; e = yo[n] - yh; Eo += e * e
        xx = x @ x; gc = 1 + xx + (p2 * p2).sum(1)
        s = 2 * a * p
        gw = gc + (s * s).sum(1) * xx
        ratio += gc / gw
        sa = mua * e / (np.where(shared, gw, gc) + eps)
        sw = muw * e / (gw + eps)
        W += (sw[:, None] * s)[:, :, None] * x[None, None, :]
        c += sa; v += sa[:, None] * x; a += sa[:, None] * p2
    return E2, Eo / T, ang, div, ratio / T

def task_tag(scen, rank, seed, noise): return f"{scen}_r{rank}_s{seed}_n{noise:.2f}"
def widths(scen, rank):
    w = []
    if scen in CFG["cells_k1x"]["scenarios"] and rank in CFG["cells_k1x"]["ranks"]: w.append("k1x")
    if scen in CFG["cells_k2x"]["scenarios"] and rank in CFG["cells_k2x"]["ranks"]: w.append("k2x")
    return w

def run_task(args):
    scen, rank, seed, noise, outdir, smoke = args
    tag = task_tag(scen, rank, seed, noise); fn = os.path.join(outdir, f"task_{tag}.json")
    if os.path.exists(fn): return fn, 0.0
    t0 = time.time(); S = OB.make_stream(scen, rank, seed, noise); X, yo = S["X"], S["yo"]
    sqm, fqm, lams, step = G["sq_mu"], G["fq_mu"], G["rls_lambda"], STEP
    if smoke: sqm = sqm[::3]; fqm = fqm[::3]; lams = lams[::3]; step = step[::9]
    out = dict(scenario=scen, rank=rank, seed=seed, noise=noise, methods={}, timing={})
    curves = {}
    def put(name, cfgs, E2, Eo, ang, div, ratio=None):
        lst = []
        for i, cf in enumerate(cfgs):
            r, cv = OB.summarize(E2[i], Eo[i], None if ang is None else ang[i], div[i], scen)
            r["cfg"] = cf
            if ratio is not None: r["mean_Ga_over_G"] = float(ratio[i])
            lst.append(r); curves[f"E|{name}|{i}"] = cv.astype(np.float16)
        out["methods"][name] = lst
    m0, al0, _ = OB.burnin_select(X[:B], yo[:B], rank)
    for wd in widths(scen, rank):
        mm = m0 if wd == "k1x" else OB.burnin_select(X[:B], yo[:B], 2 * rank)[0]
        tt = time.time(); put(f"sq_{wd}", [{"mu": u} for u in sqm], *OB.run_squared(S, mm, sqm, rank)); out["timing"][f"sq_{wd}"] = round(time.time() - tt, 2)
        fam = [dict(mode=md, **st) for md in ("dual", "shared") for st in step]
        tt = time.time(); E2, Eo, ang, dv, ra = run_family(S, mm, fam, rank)
        nd = len(step)
        put(f"dual_{wd}", fam[:nd], E2[:nd], Eo[:nd], ang[:nd], dv[:nd], ra[:nd])
        put(f"shared_{wd}", fam[nd:], E2[nd:], Eo[nd:], ang[nd:], dv[nd:], ra[nd:]); out["timing"][f"family_{wd}"] = round(time.time() - tt, 2)
    tt = time.time(); th0 = OB.burnin_theta(X[:B], yo[:B], al0); put("fq_nlms", [{"mu": u} for u in fqm], *OB.run_fq(S, th0, fqm, rank)); out["timing"]["fq_nlms"] = round(time.time() - tt, 2)
    tt = time.time(); rf, rt = OB.run_rls(S, lams, rank, al0); put("rls_trunc", [{"lambda": l} for l in lams], *rt); out["timing"]["rls"] = round(time.time() - tt, 2)
    out["seconds"] = time.time() - t0
    if seed in CFG["eval_seeds"] or smoke: np.savez_compressed(os.path.join(outdir, f"curves_{tag}.npz"), **curves)
    json.dump(out, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    return fn, out["seconds"]

def all_cells():
    cells = set()
    for sc in CFG["cells_k1x"]["scenarios"]:
        for r in CFG["cells_k1x"]["ranks"]: cells.add((sc, r))
    for sc in CFG["cells_k2x"]["scenarios"]:
        for r in CFG["cells_k2x"]["ranks"]: cells.add((sc, r))
    return sorted(cells)

def cmd_sweep(a):
    import concurrent.futures as cf, multiprocessing as mp
    if a.smoke: seeds = CFG["smoke_seeds"]
    elif a.phase == "tune": seeds = CFG["tuning_seeds"]
    elif a.phase == "eval": seeds = CFG["eval_seeds"]
    else: seeds = CFG["tuning_seeds"] + CFG["eval_seeds"]
    outdir = os.path.join(HERE, a.outdir); os.makedirs(outdir, exist_ok=True)
    cells = all_cells()
    if a.smoke: cells = [c for c in cells if c in (("rotate_fast", 2), ("eigdrift", 8), ("mixed", 4))]
    tasks = [(sc, r, s, n, outdir, a.smoke) for s in seeds for (sc, r) in cells for n in CFG["noise_levels"]]
    tasks.sort(key=lambda t: (t[2] not in CFG["tuning_seeds"], -t[1]))
    todo = [t for t in tasks if not os.path.exists(os.path.join(outdir, f"task_{task_tag(*t[:4])}.json"))]
    nw = a.workers or CFG["workers"]
    print(f"{len(tasks)} tasks, {len(tasks)-len(todo)} already done, {len(todo)} to run, workers={nw}", flush=True)
    t0 = time.time(); done = 0; nerr = 0
    with cf.ProcessPoolExecutor(max_workers=nw, mp_context=mp.get_context("fork")) as ex:
        futs = {ex.submit(run_task, t): t for t in todo}
        for fu in cf.as_completed(futs):
            t = futs[fu]
            try:
                _, sec = fu.result(); done += 1
                print(f"[{time.time()-t0:7.1f}s] done {done}/{len(todo)} {t[0]} rank={t[1]} seed={t[2]} ({sec:.1f}s)", flush=True)
            except Exception as e:
                import traceback; nerr += 1; print(f"ERROR task {t[:4]}: {e!r}\n{traceback.format_exc()}", flush=True)
    print(f"sweep finished: {done}/{len(todo)} tasks ok, {nerr} errors, in {time.time()-t0:.1f}s", flush=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("sweep"); s.add_argument("--smoke", action="store_true"); s.add_argument("--outdir", default="results/raw")
    s.add_argument("--workers", type=int, default=0); s.add_argument("--phase", default="all")
    a = ap.parse_args(); {"sweep": cmd_sweep}[a.cmd](a)

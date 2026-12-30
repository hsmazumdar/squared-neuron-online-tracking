#!/usr/bin/env python3
"""Exp09: preregistered frozen-configuration generalisation test (synthetic robustness).
Generator extended with correlated / AR(1) inputs and a regime-switching stream; methods, burn-in and cost model reused
from oadapt9_base.py (byte copy of exp05/06/08 base, sha256 8b7ccf79...eeda) and the exp08 dual/shared_sep routine.
Subcommands: sweep [--smoke] [--phase dev|eval|all]."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, math, time, sys
import numpy as np
from scipy.linalg import expm
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import oadapt9_base as OB
np.seterr(all="ignore")
CFG = OB.CFG; d = OB.d; B = OB.B; T = OB.T; C = OB.C; addc = OB.addc; total = OB.total
G = CFG["grids"]
STEP = [dict(mu_a=x, mu_w=y) for x in G["step_mu_a_primary"] + G["step_mu_a_extension"] for y in G["step_mu_w"]]
REGIMES = CFG["regimes"]; RIDX = {r: i for i, r in enumerate(REGIMES)}
INPUTS = CFG["input_types"]; IIDX = {s: i for i, s in enumerate(INPUTS)}

# ---------------------------------------------------------------- cost model (exp05/08 conventions)
def upd_lin_nlms():
    # e: 1 add; ||x||^2: d sq, d-1 adds; 1+xx+eps: 2 adds; st=mu*e/gn: 1 mult 1 div; theta += st*[1,x]: d+1 adds, d mults
    return C(adds=1 + (d - 1) + 2 + d + 1, mults=1 + d, squarings=d, divs=1)
def cost(method, rank):
    k = 2 * rank if method.endswith("k2x") else rank
    if method == "persistence": return dict(ops_total=0, state_floats=1)
    if method == "static": c = OB.pred_sq(rank); return dict(c, ops_total=total(c), state_floats=rank * d + rank + d + 1)
    if method == "lin_nlms": c = addc(C(mults=d, adds=d), upd_lin_nlms()); return dict(c, ops_total=total(c), state_floats=d + 1)
    if method.startswith("sq"): c = addc(OB.pred_sq(k), OB.upd_sq_nlms(k)); mem = k * d + k + d + 1
    elif method.startswith("shared"): c = addc(OB.pred_sq(k), OB.upd_sq_nlms(k), C(mults=1)); mem = k * d + k + d + 1
    elif method.startswith("dual"): c = addc(OB.pred_sq(k), OB.upd_coef_nlms(k), OB.upd_w_step(k)); mem = k * d + k + d + 1
    else:
        o = OB.method_cost(method, rank, None); return dict(ops_total=o["ops_total"], state_floats=o.get("state_floats"))
    return dict(c, ops_total=total(c), state_floats=mem)

# ---------------------------------------------------------------- data
def make_inputs(regime, inp, rank, seed):
    bs = CFG["base_seed"]; N = B + T
    rx = np.random.default_rng([bs, seed, 1, rank, RIDX[regime], IIDX[inp], 9])
    Z = rx.standard_normal((N, d))
    if inp in ("ar1", "corr_ar1"):
        rho = CFG["inputs"]["ar1_rho"]; s = math.sqrt(1 - rho * rho)
        for n in range(1, N): Z[n] = rho * Z[n - 1] + s * Z[n]
    Sigma = np.eye(d)
    if inp in ("corr", "corr_ar1"):
        rs = np.random.default_rng([bs, seed, 11, rank, RIDX[regime], IIDX[inp], 9])
        H = OB.haar(rs, d); lo, hi = CFG["inputs"]["corr_cond_range"]
        kap = math.exp(rs.uniform(math.log(lo), math.log(hi)))
        e = np.geomspace(1.0, kap, d); e = e * d / e.sum()
        Sigma = (H * e) @ H.T; Z = Z @ (H * np.sqrt(e)).T
    return Z, Sigma

def drift_switching(rank, seed):
    bs = CFG["base_seed"]; N = B + T; Sg = CFG["switching"]["segment_len"]
    rq = np.random.default_rng([bs, seed, 2, rank, 50 + RIDX["switching"]])
    U = OB.haar(rq, d)[:, :rank]; lam = OB.draw_lam(rq, rank)
    order = [CFG["switching"]["segment_types"][i] for i in rq.permutation(4)]
    U_all = np.empty((N, d, rank)); lam_all = np.empty((N, rank)); U_all[:B + 1] = U; lam_all[:B + 1] = lam
    Rs = None; l0 = None
    for n in range(B + 1, N):
        t = n - B; sg = min(t // Sg, 3); ty = order[sg]; ts = t - sg * Sg
        if ts == 0 or n == B + 1:
            if ty in ("rot_fast", "rot_slow"):
                Gm = rq.standard_normal((d, d)); Gm = Gm - Gm.T; Gm = Gm / np.abs(np.linalg.eigvals(Gm)).max()
                spd = 20 if ty == "rot_fast" else 5; Rs = expm(math.radians(spd) / 1000.0 * Gm)
            elif ty == "jump":
                U = OB.haar(rq, d)[:, :rank]; lam = OB.draw_lam(rq, rank)
            elif ty == "signflip":
                l0 = lam.copy()
        if ty in ("rot_fast", "rot_slow"): U = Rs @ U
        elif ty == "signflip":
            lam = l0.copy(); lam[0] = l0[0] * math.cos(math.pi * min(ts + 1, Sg) / Sg)
            lam = lam / np.sqrt(2 * np.sum(lam ** 2))
        U_all[n] = U; lam_all[n] = lam
    return U_all, lam_all, order

def make_stream(regime, inp, rank, seed, noise):
    bs = CFG["base_seed"]; N = B + T
    if regime == "switching": U_all, lam_all, order = drift_switching(rank, seed)
    else:
        S0 = OB.make_stream(regime, rank, seed, noise)        # unchanged exp04-08 drift paths (U_all, lam_all)
        U_all = np.array(S0["U_all"], copy=True); lam_all = np.array(S0["lam_all"], copy=True); order = None
    X, Sigma = make_inputs(regime, inp, rank, seed)
    Mx = np.einsum("ndr,de,nes->nrs", U_all, Sigma, U_all)
    var = 2 * np.einsum("nr,ns,nrs->n", lam_all, lam_all, Mx ** 2)
    lam_all = lam_all / np.sqrt(var)[:, None]
    proj = np.einsum("nd,ndr->nr", X, U_all)
    yc = (proj ** 2 * lam_all).sum(1)
    rn = np.random.default_rng([bs, seed, 3, rank, RIDX[regime], IIDX[inp], int(round(noise * 1000)), 9])
    yo = yc + noise * rn.standard_normal(N)
    return dict(X=X, yc=yc, yo=yo, U_all=U_all, lam_all=lam_all, order=order, clean_sd=float(np.std(yc[B:])))

# ---------------------------------------------------------------- extra methods
def run_lin(S, mus):
    X, yo, yc = S["X"], S["yo"], S["yc"]
    Ph = np.hstack([np.ones((B + T, 1)), X]); A = Ph[:B].T @ Ph[:B] + 1e-6 * B * np.diag(np.r_[0.0, np.ones(d)])
    th0 = np.linalg.solve(A, Ph[:B].T @ yo[:B])
    M = len(mus); mu = np.asarray(mus, float); th = np.repeat(th0[None], M, 0)
    E2 = np.empty((M, T)); Eo = np.zeros(M); div = np.zeros(M, bool); eps = CFG["nlms_eps"]
    for t in range(T):
        n = B + t; ph = Ph[n]; yh = th @ ph; div |= OB.bad(yh)
        E2[:, t] = (yh - yc[n]) ** 2; e = yo[n] - yh; Eo += e * e
        th += (mu * e / (ph @ ph + eps))[:, None] * ph
    return E2, Eo / T, None, div

def run_persistence(S):
    yh = S["yo"][B - 1:B + T - 1]; yc = S["yc"][B:]
    return ((yh - yc) ** 2)[None], np.array([np.mean((S["yo"][B:] - yh) ** 2)]), None, np.zeros(1, bool)

def run_family(S, m0, cfgs, rank):
    """exp08 oadapt8.run_family (dual / shared_sep), unchanged except the unused G_a/G ratio is dropped."""
    X, yo, yc = S["X"], S["yo"], S["yc"]
    M = len(cfgs)
    mua = np.array([c["mu_a"] for c in cfgs], float); muw = np.array([c["mu_w"] for c in cfgs], float)
    shared = np.array([c["mode"] == "shared" for c in cfgs])
    W = np.repeat((np.sqrt(np.abs(m0["b"]))[:, None] * m0["U"])[None], M, 0)
    a = np.repeat(np.sign(m0["b"])[None], M, 0).astype(float); a[a == 0] = 1.0
    v = np.repeat(m0["v"][None], M, 0).copy(); c = np.full(M, float(m0["c"]))
    E2 = np.empty((M, T)); Eo = np.zeros(M); div = np.zeros(M, bool)
    ae = CFG["angle_every"]; ang = np.full((M, T // ae), np.nan); eps = CFG["nlms_eps"]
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
        sa = mua * e / (np.where(shared, gw, gc) + eps)
        sw = muw * e / (gw + eps)
        W += (sw[:, None] * s)[:, :, None] * x[None, None, :]
        c += sa; v += sa[:, None] * x; a += sa[:, None] * p2
    return E2, Eo / T, ang, div

# ---------------------------------------------------------------- task
def task_tag(regime, inp, rank, seed, noise): return f"{regime}_{inp}_r{rank}_s{seed}_n{noise:.2f}"

def summ(E2, Eo, ang, div, regime):
    r, _ = OB.summarize(E2, Eo, ang, div, "abrupt" if regime == "abrupt" else "x")
    return {k: v for k, v in r.items() if k in ("diverged", "avg_nrmse", "obs_mse", "quarter_nrmse", "mean_angle_deg", "final_quarter_angle_deg", "seg_final1000_nrmse")}

def run_task(args):
    regime, inp, rank, seed, noise, outdir, smoke = args
    tag = task_tag(regime, inp, rank, seed, noise); fn = os.path.join(outdir, f"task_{tag}.json")
    if os.path.exists(fn): return fn, 0.0
    t0 = time.time()
    S = make_stream(regime, inp, rank, seed, noise); X, yo = S["X"], S["yo"]
    out = dict(regime=regime, input=inp, rank=rank, seed=seed, noise=noise, order=S["order"], clean_sd=S["clean_sd"],
               methods={}, timing={})
    sqm = G["sq_mu"][::3] if smoke else G["sq_mu"]; fqm = G["fq_mu"][::3] if smoke else G["fq_mu"]
    lams = G["rls_lambda"][::3] if smoke else G["rls_lambda"]; step = STEP[::9] if smoke else STEP
    lmu = G["lin_mu"][::3] if smoke else G["lin_mu"]
    def put(name, cfgs, E2, Eo, ang, div):
        out["methods"][name] = [dict(summ(E2[i], Eo[i], None if ang is None else ang[i], div[i], regime), cfg=cf) for i, cf in enumerate(cfgs)]
    def tm(name, tt): out["timing"][name] = round(time.time() - tt, 2)
    m0, al0, _ = OB.burnin_select(X[:B], yo[:B], rank)
    tt = time.time(); put("persistence", [{}], *run_persistence(S)); put("static", [{}], *OB.run_static(S, m0, rank)); tm("trivial", tt)
    tt = time.time(); put("lin_nlms", [{"mu": u} for u in lmu], *run_lin(S, lmu)); tm("lin_nlms", tt)
    tt = time.time(); put("sq_k1x", [{"mu": u} for u in sqm], *OB.run_squared(S, m0, sqm, rank)); tm("sq_k1x", tt)
    for wd in ("k1x", "k2x"):
        mm = m0 if wd == "k1x" else OB.burnin_select(X[:B], yo[:B], 2 * rank)[0]
        fam = [dict(mode=md, **st) for md in ("dual", "shared") for st in step]
        tt = time.time(); E2, Eo, ang, dv = run_family(S, mm, fam, rank); nd = len(step)
        put(f"dual_{wd}", fam[:nd], E2[:nd], Eo[:nd], ang[:nd], dv[:nd])
        put(f"shared_{wd}", fam[nd:], E2[nd:], Eo[nd:], ang[nd:], dv[nd:]); tm(f"family_{wd}", tt)
    tt = time.time(); th0 = OB.burnin_theta(X[:B], yo[:B], al0); put("fq_nlms", [{"mu": u} for u in fqm], *OB.run_fq(S, th0, fqm, rank)); tm("fq_nlms", tt)
    tt = time.time(); rf, rt = OB.run_rls(S, lams, rank, al0); put("rls_trunc", [{"lambda": l} for l in lams], *rt); tm("rls", tt)
    out["seconds"] = time.time() - t0
    json.dump(out, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    return fn, out["seconds"]

def cmd_sweep(a):
    import concurrent.futures as cf, multiprocessing as mp
    if a.smoke: seeds = CFG["smoke_seeds"]
    elif a.phase == "dev": seeds = CFG["dev_seeds"]
    elif a.phase == "eval": seeds = CFG["eval_seeds"]
    else: seeds = CFG["dev_seeds"] + CFG["eval_seeds"]
    outdir = os.path.join(HERE, a.outdir); os.makedirs(outdir, exist_ok=True)
    cells = [(rg, ip, r) for rg in REGIMES for ip in INPUTS for r in CFG["ranks"]]
    if a.smoke: cells = [c for c in cells if c in (("switching", "corr_ar1", 8), ("rotate_fast", "corr", 2), ("eigdrift", "ar1", 4), ("abrupt", "iid", 2))]
    tasks = [(rg, ip, r, s, n, outdir, a.smoke) for s in seeds for (rg, ip, r) in cells for n in CFG["noise_levels"]]
    tasks.sort(key=lambda t: (t[3] not in CFG["dev_seeds"], -t[2]))
    todo = [t for t in tasks if not os.path.exists(os.path.join(outdir, f"task_{task_tag(*t[:5])}.json"))]
    nw = a.workers or CFG["workers"]
    print(time.strftime("%Y-%m-%d %H:%M:%S %Z"), f"{len(tasks)} tasks, {len(tasks)-len(todo)} already done, {len(todo)} to run, workers={nw}", flush=True)
    t0 = time.time(); done = 0; nerr = 0
    with cf.ProcessPoolExecutor(max_workers=nw, mp_context=mp.get_context("fork")) as ex:
        futs = {ex.submit(run_task, t): t for t in todo}
        for fu in cf.as_completed(futs):
            t = futs[fu]
            try:
                _, sec = fu.result(); done += 1
                print(f"[{time.time()-t0:7.1f}s] done {done}/{len(todo)} {t[0]} {t[1]} rank={t[2]} seed={t[3]} ({sec:.1f}s)", flush=True)
            except Exception as e:
                import traceback; nerr += 1; print(f"ERROR task {t[:5]}: {e!r}\n{traceback.format_exc()}", flush=True)
    print(time.strftime("%Y-%m-%d %H:%M:%S %Z"), f"sweep finished: {done}/{len(todo)} tasks ok, {nerr} errors, in {time.time()-t0:.1f}s", flush=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("sweep"); s.add_argument("--smoke", action="store_true"); s.add_argument("--outdir", default="results/raw")
    s.add_argument("--workers", type=int, default=0); s.add_argument("--phase", default="all")
    a = ap.parse_args(); {"sweep": cmd_sweep}[a.cmd](a)

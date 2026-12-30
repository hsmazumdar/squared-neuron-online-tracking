#!/usr/bin/env python3
"""Exp05: preregistered fresh-seed confirmation of dual-normalised squared NLMS + stalled-unit re-seeding fix.
Stream generator, baselines and cost model are imported unchanged from oadapt5_base.py (= byte copy of exp04 oadapt4.py,
which reads ./config.json).  Subcommands: sweep [--smoke]."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, math, time, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import oadapt5_base as OB
np.seterr(all="ignore")
CFG = OB.CFG; d = OB.d; B = OB.B; T = OB.T; C = OB.C; addc = OB.addc; scale = OB.scale; total = OB.total
FX = CFG["fix"]

# ---------------------------------------------------------------- cost model additions
def dual_cost(k):
    return addc(OB.pred_sq(k), OB.upd_coef_nlms(k), OB.upd_w_step(k)), k * d + k + d + 1
def stall_cost(k, Ts):
    ce = FX["check_every"]
    # every check: ||w_j||^2 (kd squarings, k(d-1) adds), r_j = |a_j|*n_j (k mults), max (k-1 cmp), tau*max (1 mult), k cmp, k counter adds
    chk = C(squarings=k * d, adds=k * (d - 1) + k, mults=k + 1, relu_cmp=(k - 1) + k)
    # re-seed (at most once per unit per Ts samples): mean r (k-1 adds, 1 mult), sqrt (1 div-equivalent), w = u*s (d mults), a set (1 mult)
    rs = C(adds=k - 1, mults=1 + d + 1, divs=1)
    return addc(scale(chk, 1.0 / ce), scale(rs, k / Ts))
def tracker_cost():
    rn = FX["oja_renorm_every"]
    # g=eta*e/(1+xx): 1 add 1 mult 1 div (xx shared); per vector: q=u.x d mults d-1 adds; g*q 1 mult; u+=(.)x d mults d adds;
    # q^2 1 sq; e*q^2 1 mult; EMA g += beta(.-g): 1 add 1 mult 1 add  -> x2 ; trace EMA: e*xx 1 mult, /(d+2) 1 mult, EMA 2 adds 1 mult; side compare 2 adds 1 cmp (at checks, ignored: <1)
    per = C(adds=1 + 2 * ((d - 1) + d + 2) + 2, mults=1 + 2 * (d + 1 + d + 1 + 1) + 3, squarings=2, divs=1)
    renorm = C(squarings=2 * d, adds=2 * (d - 1), mults=2 * d, divs=2)
    return addc(per, scale(renorm, 1.0 / rn))
def method_cost5(method, rank, cfg):
    k = rank
    if method == "dual_k1x": c, mem = dual_cost(k); strat = "dual-NLMS"
    elif method == "dual_k2x": c, mem = dual_cost(2 * k); strat = "dual-NLMS k=2r"
    elif method == "fix_resid":
        c, mem = dual_cost(k); c = addc(c, stall_cost(k, cfg["Ts"]), tracker_cost()); mem += k + 2 * d + 3; strat = "dual-NLMS+reseed(resid tracker)"
    elif method == "fix_random":
        c, mem = dual_cost(k); c = addc(c, stall_cost(k, cfg["Ts"])); mem += k; strat = "dual-NLMS+reseed(random)"
    else:
        return OB.method_cost(method, rank, cfg)
    out = dict(c); out["ops_total"] = total(c); out["state_floats"] = mem; out["cost_strategy"] = strat
    return out
def deployed_params5(method, rank):
    k = rank
    if method in ("dual_k1x", "fix_resid", "fix_random"): return k * d + k + d + 1
    if method == "dual_k2x": return 2 * k * d + 2 * k + d + 1
    return OB.deployed_params(method, rank)

# ---------------------------------------------------------------- dual-normalised squared NLMS with optional stalled-unit re-seeding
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

# ---------------------------------------------------------------- one task
def task_tag(scen, rank, seed, noise): return f"{scen}_r{rank}_s{seed}_n{noise:.2f}"

def run_task(args):
    scen, rank, seed, noise, outdir, smoke = args
    tag = task_tag(scen, rank, seed, noise); fn = os.path.join(outdir, f"task_{tag}.json")
    if os.path.exists(fn): return fn, 0.0
    t0 = time.time(); S = OB.make_stream(scen, rank, seed, noise); X, yo = S["X"], S["yo"]; G = CFG["grids"]
    mus, lams, Ws, als, Rs, fqm, fmu = G["nlms_mu"], G["rls_lambda"], G["window_W"], G["window_alpha"], G["window_R"], G["fq_mu"], G["frozen_mu_a"]
    dcf = [dict(mu_a=x, mu_w=y) for x in G["dual_mu_a"] for y in G["dual_mu_w"]]
    fr = [dict(mu_a=x, mu_w=y, tau=ta, Ts=ts, eta=et) for x in G["fix_mu_a"] for y in G["fix_mu_w"] for ta in G["fix_tau"] for ts in G["fix_Ts"] for et in G["fix_eta"]]
    fd = [dict(mu_a=x, mu_w=y, tau=ta, Ts=ts) for x in G["fix_mu_a"] for y in G["fix_mu_w"] for ta in G["fix_tau"] for ts in G["fix_Ts"]]
    if smoke: mus = mus[::3]; lams = lams[::3]; Ws = Ws[::2]; als = als[1:]; Rs = Rs[::2]; fqm = fqm[::3]; fmu = fmu[::2]; dcf = dcf[::5]; fr = fr[::9]; fd = fd[::5]
    m0, al0, al02 = OB.burnin_select(X[:B], yo[:B], rank)
    m0b, _, _ = OB.burnin_select(X[:B], yo[:B], 2 * rank)
    out = dict(scenario=scen, rank=rank, seed=seed, noise=noise, burnin_alpha=al0, burnin_alpha_refit=al02,
               burnin_nrmse_clean=float(np.sqrt(np.mean((OB.pred_model(m0, X[:B]) - S["yc"][:B]) ** 2))), methods={}, timing={})
    curves = {}
    aev = CFG["angle_curve_every"] // CFG["angle_every"]
    def put(name, cfgs, E2, Eo, ang, div, extra=None):
        lst = []
        for i, cf in enumerate(cfgs):
            r, cv = OB.summarize(E2[i], Eo[i], None if ang is None else ang[i], div[i], scen)
            r["cfg"] = cf
            if extra is not None: r["n_reseeds"] = int(extra[i])
            lst.append(r); curves[f"E|{name}|{i}"] = cv
            if ang is not None: curves[f"A|{name}|{i}"] = ang[i][::aev].astype(np.float32)
        out["methods"][name] = lst
    def tm(name, t_): out["timing"][name] = round(time.time() - t_, 3)
    rs = (seed * 1000003 + rank * 101 + OB.SCEN[scen] * 7 + int(noise * 1000)) % (2 ** 31)
    tt = time.time(); put("static", [{}], *OB.run_static(S, m0, rank)); tm("static", tt)
    tt = time.time(); put("squared_k1x", [{"mu": u} for u in mus], *OB.run_squared(S, m0, mus, rank)); tm("squared_k1x", tt)
    tt = time.time(); E2, Eo, ang, dv, _ = run_dual(S, m0, dcf, rank); put("dual_k1x", dcf, E2, Eo, ang, dv); tm("dual_k1x", tt)
    tt = time.time(); E2, Eo, ang, dv, _ = run_dual(S, m0b, dcf, rank); put("dual_k2x", dcf, E2, Eo, ang, dv); tm("dual_k2x", tt)
    tt = time.time(); E2, Eo, ang, dv, nr = run_dual(S, m0, fr, rank, fix="resid", rseed=rs + 1); put("fix_resid", fr, E2, Eo, ang, dv, nr); tm("fix_resid", tt)
    tt = time.time(); E2, Eo, ang, dv, nr = run_dual(S, m0, fd, rank, fix="random", rseed=rs + 2); put("fix_random", fd, E2, Eo, ang, dv, nr); tm("fix_random", tt)
    tt = time.time(); cf0 = [dict(P=0, mu_a=x) for x in fmu]; put("frozen", cf0, *OB.run_tworate(S, m0, cf0, rank)); tm("frozen", tt)
    tt = time.time(); th0 = OB.burnin_theta(X[:B], yo[:B], al0); put("fq_nlms", [{"mu": u} for u in fqm], *OB.run_fq(S, th0, fqm, rank)); tm("fq_nlms", tt)
    tt = time.time(); rf, rt = OB.run_rls(S, lams, rank, al0)
    put("rls_full", [{"lambda": l} for l in lams], *rf); put("rls_trunc", [{"lambda": l} for l in lams], *rt); tm("rls", tt)
    tt = time.time(); E2, Eo, ang, dv, cf = OB.run_window_fast(S, Ws, als, Rs, rank); put("rt_win", cf, E2, Eo, ang, dv); tm("rt_win", tt)
    out["seconds"] = time.time() - t0
    np.savez_compressed(os.path.join(outdir, f"curves_{tag}.npz"), **curves)
    json.dump(out, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    return fn, out["seconds"]

def cmd_sweep(a):
    import concurrent.futures as cf, multiprocessing as mp
    seeds = CFG["tuning_seeds"] + CFG["eval_seeds"]; ranks = CFG["ranks"]; scens = CFG["scenarios"]; noises = CFG["noise_levels"]
    if a.smoke: seeds = CFG["smoke_seeds"]; ranks = [2, 8]; noises = [0.1]
    if a.seeds: seeds = [int(x) for x in a.seeds.split(",")]
    outdir = os.path.join(HERE, a.outdir); os.makedirs(outdir, exist_ok=True)
    tasks = [(sc, r, s, n, outdir, a.smoke) for s in seeds for r in ranks for sc in scens for n in noises]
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
                print(f"[{time.time()-t0:7.1f}s] done {done}/{len(todo)} {t[0]} rank={t[1]} seed={t[2]} noise={t[3]} ({sec:.1f}s)", flush=True)
            except Exception as e:
                import traceback; nerr += 1; print(f"ERROR task {t[:4]}: {e!r}\n{traceback.format_exc()}", flush=True)
    print(f"sweep finished: {done}/{len(todo)} tasks ok, {nerr} errors, in {time.time()-t0:.1f}s", flush=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("sweep"); s.add_argument("--smoke", action="store_true"); s.add_argument("--outdir", default="results/raw")
    s.add_argument("--workers", type=int, default=0); s.add_argument("--seeds", default="")
    a = ap.parse_args(); {"sweep": cmd_sweep}[a.cmd](a)

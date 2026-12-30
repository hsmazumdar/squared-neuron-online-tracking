#!/usr/bin/env python3
"""Select shared_sep step sizes for the FPGA test vectors, analogous to how sq/dual/fq were selected.
The sq/dual/fq vectors use exp04 tuning-seed selections (seeds 2000-2002, rank 2, noise 0.1, lowest mean observed-label
MSE over the 16,000-sample stream, configs that diverge on any tuning seed excluded). exp04 had no shared_sep model, so
this script applies the SAME selection rule to shared_sep on the SAME exp04 streams, over the exp08 preregistered
shared_sep step grid (primary mu_a x mu_w plus the mu_a extension; 80 pairs).
shared_sep (exp08 oadapt8.run_family mode='shared'): G = 1+||x||^2+sum p^4+||x||^2 sum s^2 (eps=1e-8),
c,v,a += mu_a e/G * (1, x, p^2);  W_j += mu_w e/G s_j x,  s_j = 2 a_j p_j (pre-update a).
Writes results/shared_sep_selection_exp04.json."""
import os, sys, json, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, "/workspace/snn_online_v4"); import oadapt4 as OA
E8 = json.load(open("/workspace/snn_online_v8/config.json"))["grids"]
MUA = sorted(set(E8["step_mu_a_primary"] + E8["step_mu_a_extension"])); MUW = list(E8["step_mu_w"])
SCENS = ["rotate_fast", "eigdrift"]; TUNE = [2000, 2001, 2002]; RANK = 2; NOISE = 0.1

def run_shared(S, m0, cfgs):
    X, yo, yc = S["X"], S["yo"], S["yc"]; B, T = OA.B, OA.T; eps = OA.CFG["nlms_eps"]
    M = len(cfgs); mua = np.array([c["mu_a"] for c in cfgs]); muw = np.array([c["mu_w"] for c in cfgs])
    W = np.repeat((np.sqrt(np.abs(m0["b"]))[:, None] * m0["U"])[None], M, 0)
    a = np.repeat(np.sign(m0["b"])[None], M, 0).astype(float); a[a == 0] = 1.0
    v = np.repeat(m0["v"][None], M, 0).copy(); c = np.full(M, float(m0["c"]))
    E2 = np.empty((M, T)); Eo = np.zeros(M); div = np.zeros(M, bool)
    with np.errstate(all="ignore"):
        for t in range(T):
            n = B + t; x = X[n]
            p = W @ x; p2 = p * p
            yh = c + v @ x + (a * p2).sum(1); div |= OA.bad(yh)
            E2[:, t] = (yh - yc[n]) ** 2; e = yo[n] - yh; Eo += e * e
            xx = x @ x; s = 2 * a * p
            G = 1 + xx + (p2 * p2).sum(1) + (s * s).sum(1) * xx
            g = e / (G + eps); sa = mua * g; sw = muw * g
            W += (sw[:, None] * s)[:, :, None] * x[None, None, :]
            c += sa; v += sa[:, None] * x; a += sa[:, None] * p2
    return E2, Eo / T, div

def task(args):
    scen, seed = args; S = OA.make_stream(scen, RANK, seed, NOISE); B = OA.B
    m0, al0, _ = OA.burnin_select(S["X"][:B], S["yo"][:B], RANK)
    cfgs = [dict(mu_a=x, mu_w=y) for x in MUA for y in MUW]
    t0 = time.time(); E2, Eo, div = run_shared(S, m0, cfgs)
    obs = [None if (dv or not np.isfinite(o)) else float(o) for o, dv in zip(Eo, div)]
    nr = [None if (dv or not np.all(np.isfinite(e))) else float(np.sqrt(np.mean(e))) for e, dv in zip(E2, div)]
    # sanity: shared(mu,mu) == sq(mu)
    E2s = OA.run_squared(S, m0, [0.3], RANK)[0][0]; E2c = run_shared(S, m0, [dict(mu_a=0.3, mu_w=0.3)])[0][0]
    return dict(scen=scen, seed=seed, cfgs=cfgs, obs=obs, nrmse=nr, sq_equiv_maxdiff=float(np.max(np.abs(E2s - E2c))), secs=time.time() - t0)

if __name__ == "__main__":
    with Pool(min(6, os.cpu_count() or 1)) as P: R = P.map(task, [(s, z) for s in SCENS for z in TUNE])
    out = {"grid_mu_a": MUA, "grid_mu_w": MUW, "tuning_seeds": TUNE, "rank": RANK, "noise": NOISE, "selection": {}}
    for scen in SCENS:
        rr = [r for r in R if r["scen"] == scen]; cfgs = rr[0]["cfgs"]
        sc = [np.mean([r["obs"][i] for r in rr]) if all(r["obs"][i] is not None for r in rr) else np.inf for i in range(len(cfgs))]
        j = int(np.argmin(sc)); cf = cfgs[j]
        edges = [k for k, g in (("mu_a", MUA), ("mu_w", MUW)) if cf[k] in (g[0], g[-1])]
        out["selection"][scen] = dict(cfg=cf, tuning_obs_mse=float(sc[j]), n_diverged=int(np.sum(~np.isfinite(sc))), at_grid_edge=edges,
                                      tuning_nrmse_mean=float(np.mean([r["nrmse"][j] for r in rr])),
                                      sq_equiv_maxdiff=max(r["sq_equiv_maxdiff"] for r in rr))
        print(scen, out["selection"][scen], flush=True)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "results", "shared_sep_selection_exp04.json"), "w"), indent=1)

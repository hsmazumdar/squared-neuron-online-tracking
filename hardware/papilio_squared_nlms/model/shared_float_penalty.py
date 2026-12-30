#!/usr/bin/env python3
"""Float vs fixed-point (WD=24, F=16) tracking error for shared_sep, with sq/dual/fq float references.
Streams: exp04 make_stream, rank 2, noise 0.1, seeds 200 (test-vector seed) and 201. nRMSE vs clean target over
(a) the 2,048-sample test-vector window (samples B..B+2047) and (b) the full 16,000-sample stream.
Writes results/shared_sep_float_vs_fixed.json."""
import os, sys, json
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import fxp_nlms as FX, wordlength_study as WS, tune_shared_exp04 as TS
OA = WS.OA; NW = 2048
SEL = json.load(open(os.path.join(ROOT, "results", "shared_sep_selection_exp04.json")))["selection"]
EXP08 = {"rotate_fast": dict(mu_a=0.01, mu_w=0.3), "eigdrift": dict(mu_a=1.0, mu_w=0.03)}   # exp08 primary, rank 2, k=r

def nr(e2): return float(np.sqrt(np.mean(e2)))
def task(args):
    scen, seed = args; hp = WS.hparams(); S, m0, th0 = WS.stream_setup(scen, seed); B, T = OA.B, OA.T
    out = []
    def fixed(algo, mu, muw):
        cfg = FX.Cfg(24); fi = WS.init_float(algo, m0, th0); Dm = FX.Direct(algo, cfg, WS.init_q(cfg, fi), mu, muw)
        xq = cfg.q(S["X"][B:]); yq = cfg.q(S["yo"][B:]); yh = np.array([Dm.step(xq[t], int(yq[t])) for t in range(T)])
        return (cfg.f(yh) - S["yc"][B:]) ** 2, Dm.nsat
    for algo in ["sq", "dual", "fq"]:
        h = hp[(scen, algo)]
        if algo == "sq": E2 = OA.run_squared(S, m0, [h["mu"]], 2)[0][0]
        elif algo == "dual": E2 = OA.run_tworate(S, m0, [dict(P=1, mu_a=h["mu_a"], mu_w=h["mu_w"])], 2)[0][0]
        else: E2 = OA.run_fq(S, th0, [h["mu"]], 2)[0][0]
        Fx, ns = fixed(algo, h["mu_a"] if algo == "dual" else h["mu"], h.get("mu_w"))
        out.append(dict(scenario=scen, seed=seed, algo=algo, cfg=h, float_win=nr(E2[:NW]), fixed_win=nr(Fx[:NW]), float_full=nr(E2), fixed_full=nr(Fx), nsat=ns))
    for tag, cf in (("shared_sep", SEL[scen]["cfg"]), ("shared_sep_exp08cfg", EXP08[scen])):
        E2 = TS.run_shared(S, m0, [cf])[0][0]; Fx, ns = fixed("shared_sep", cf["mu_a"], cf["mu_w"])
        out.append(dict(scenario=scen, seed=seed, algo=tag, cfg=cf, float_win=nr(E2[:NW]), fixed_win=nr(Fx[:NW]), float_full=nr(E2), fixed_full=nr(Fx), nsat=ns))
    return out

if __name__ == "__main__":
    with Pool(4) as P: R = sum(P.map(task, [(s, z) for s in ["rotate_fast", "eigdrift"] for z in [200, 201]]), [])
    for r in R: print(r["scenario"], r["seed"], r["algo"], r["cfg"], " float/fixed win %.5f/%.5f  full %.5f/%.5f  nsat %d" % (r["float_win"], r["fixed_win"], r["float_full"], r["fixed_full"], r["nsat"]), flush=True)
    json.dump(R, open(os.path.join(ROOT, "results", "shared_sep_float_vs_fixed.json"), "w"), indent=1)

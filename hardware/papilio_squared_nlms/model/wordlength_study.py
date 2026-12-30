#!/usr/bin/env python3
"""Word-length study: fixed-point (Direct model) vs float (exp04 oadapt4 runners) tracking error.
Streams: exp04 make_stream, rank 2, noise 0.1, scenarios rotate_fast and eigdrift, eval seeds 200-201.
Step sizes = exp04 tuning-seed selections (selected_hparams.csv). Writes results/wordlength_*.csv/json."""
import os, sys, json, csv, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
EXP4 = "/workspace/snn_online_v4"; sys.path.insert(0, EXP4)
import oadapt4 as OA
import fxp_nlms as FX

SCENS = ["rotate_fast", "eigdrift"]; SEEDS = [200, 201]; RANK = 2; NOISE = 0.1
WDS = [18, 20, 24, 28, 32]
UNIT = {"sq": "squared_k1x", "dual": "tworate_P1", "fq": "fq_nlms"}

def hparams():
    hp = {}
    for r in csv.DictReader(open(os.path.join(EXP4, "results/selected_hparams.csv"))):
        if int(r["rank"]) == RANK and abs(float(r["noise"]) - NOISE) < 1e-9 and r["scenario"] in SCENS:
            for a, u in UNIT.items():
                if r["unit"] == u: hp[(r["scenario"], a)] = json.loads(r["cfg"])
    return hp

def stream_setup(scen, seed):
    S = OA.make_stream(scen, RANK, seed, NOISE); B = OA.B
    m0, al0, _ = OA.burnin_select(S["X"][:B], S["yo"][:B], RANK)
    th0 = OA.burnin_theta(S["X"][:B], S["yo"][:B], al0)
    return S, m0, th0

def init_float(algo, m0, th0):
    if algo == "fq": return dict(th=th0)
    a = np.sign(m0["b"]).astype(float); a[a == 0] = 1.0
    return dict(c=float(m0["c"]), v=m0["v"], a=a, W=np.sqrt(np.abs(m0["b"]))[:, None] * m0["U"])

def init_q(cfg, fi): return {k: cfg.q(v) for k, v in fi.items()}

def task(args):
    scen, seed = args; hp = hparams(); out = []
    S, m0, th0 = stream_setup(scen, seed); B, T = OA.B, OA.T
    X, yo, yc = S["X"], S["yo"], S["yc"]
    for algo in ["sq", "dual", "fq"]:
        h = hp[(scen, algo)]
        t0 = time.time()
        if algo == "sq": E2 = OA.run_squared(S, m0, [h["mu"]], RANK)[0][0]
        elif algo == "dual": E2 = OA.run_tworate(S, m0, [dict(P=1, mu_a=h["mu_a"], mu_w=h["mu_w"])], RANK)[0][0]
        else: E2 = OA.run_fq(S, th0, [h["mu"]], RANK)[0][0]
        fl = float(np.sqrt(np.mean(E2)))
        out.append(dict(scenario=scen, seed=seed, algo=algo, WD="float", F="", nrmse=fl, nsat=0, diverged=False, secs=round(time.time() - t0, 2)))
        fi = init_float(algo, m0, th0)
        for WD in WDS:
            cfg = FX.Cfg(WD); t0 = time.time()
            mu = h["mu_a"] if algo == "dual" else h["mu"]; muw = h.get("mu_w")
            Dm = FX.Direct(algo, cfg, init_q(cfg, fi), mu, muw)
            xq = cfg.q(X[B:]); yq = cfg.q(yo[B:]); yh = np.empty(T); div = False
            try:
                for t in range(T): yh[t] = Dm.step(xq[t], int(yq[t]))
            except (AssertionError, OverflowError) as ex:
                div = True
            nr = float(np.sqrt(np.mean((cfg.f(yh) - yc[B:]) ** 2))) if not div else float("nan")
            out.append(dict(scenario=scen, seed=seed, algo=algo, WD=WD, F=cfg.F, nrmse=nr, nsat=Dm.nsat, diverged=div, secs=round(time.time() - t0, 2)))
    return out

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "..", "results"), exist_ok=True)
    jobs = [(s, sd) for s in SCENS for sd in SEEDS]
    rows = []
    with Pool(2) as pool:
        for r in pool.imap_unordered(task, jobs):
            rows += r; print("done", r[0]["scenario"], r[0]["seed"], flush=True)
    fn = os.path.join(HERE, "..", "results", "wordlength_per_seed.csv")
    with open(fn, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print("wrote", fn)

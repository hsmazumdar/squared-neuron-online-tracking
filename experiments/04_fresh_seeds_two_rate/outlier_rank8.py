#!/usr/bin/env python3
"""Rank-8 offline outlier from exp02 (seed 7, noiseless, squared k=8: test nRMSE 0.195).
Reproduce + diagnose with the exp02 code (imported read-only from /workspace/snn_squared_neuron_v2/sqexp.py; nothing there is modified).
Note: exp02 seeded each training call with hash((rank, seed, noise, 'squared', k)) whose str component is salted per process
(PYTHONHASHSEED was not fixed), so the exact exp02 initial weights cannot be regenerated; we reproduce the failure statistically
with many fresh init seeds using the identical recipe (9 candidates = 3 lrs x 3 inits, Adam, 3000 steps, val-checkpoint selection)."""
import os, sys, json, math, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, "/workspace/snn_squared_neuron_v2")
import numpy as np, torch
import sqexp as SQ
torch.set_num_threads(1)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "rank8_outlier"); os.makedirs(OUT, exist_ok=True)
TC = SQ.CFG["neural_training"]

def train_all(T, k, gen_seed, init="random", steps=None):
    """exp02 train_batched recipe, but returns every candidate (not just the selected one) plus initial/final sign splits."""
    steps = steps or TC["steps"]; lrs = [lr for lr in TC["lrs"] for _ in range(TC["inits_per_lr"])]; R = len(lrs); d = 16
    gen = torch.Generator().manual_seed(int(gen_seed))
    Xt = torch.tensor(T["Xtr"], dtype=torch.float32); yt = torch.tensor(T["ytr"], dtype=torch.float32)
    Xv = torch.tensor(T["Xva"], dtype=torch.float32); yv = torch.tensor(T["yva"], dtype=torch.float32)
    if init == "random":
        P = SQ.init_params("squared", k, d, R, gen, T["ytr"].mean())
    else:   # spectral: factorise the top-k |eig| of the full quadratic ridge Q-hat (training data only), small jitter per replica
        F, iu = SQ.quad_features(T["Xtr"]); Fv, _ = SQ.quad_features(T["Xva"])
        al, beta, b0, _ = SQ.ridge_select(np.hstack([T["Xtr"], F]), T["ytr"], np.hstack([T["Xva"], Fv]), T["yva"])
        Qh = np.zeros((d, d)); Qh[iu] = beta[d:]; Qh = (Qh + Qh.T) / 2
        ev, evec = np.linalg.eigh(Qh); o = np.argsort(-np.abs(ev))[:k]
        W0 = (np.sqrt(np.abs(ev[o]))[:, None] * evec[:, o].T); a0 = np.sign(ev[o])
        W = torch.tensor(W0, dtype=torch.float32)[None].repeat(R, 1, 1) + 0.01 * torch.randn(R, k, d, generator=gen) / math.sqrt(d)
        P = {"W": W, "a": torch.tensor(a0, dtype=torch.float32)[None].repeat(R, 1), "v": torch.tensor(beta[:d], dtype=torch.float32)[None].repeat(R, 1),
             "c": torch.full((R,), float(b0))}
    a_init = P["a"].clone()
    names = list(P)
    for n in names: P[n].requires_grad_(True)
    m = {n: torch.zeros_like(P[n]) for n in names}; s = {n: torch.zeros_like(P[n]) for n in names}
    lr0 = torch.tensor(lrs); best = {n: P[n].detach().clone() for n in names}; bv = torch.full((R,), float("inf"))
    ff = TC["cosine_final_lr_fraction"]
    for t in range(steps):
        loss = ((SQ.sq_forward(P, Xt) - yt) ** 2).mean(1)
        g = torch.autograd.grad(loss.sum(), [P[n] for n in names])
        lr_t = lr0 * (ff + (1 - ff) * 0.5 * (1 + math.cos(math.pi * t / steps)))
        with torch.no_grad():
            for n, gk in zip(names, g):
                gk = torch.nan_to_num(gk); m[n].mul_(0.9).add_(gk, alpha=0.1); s[n].mul_(0.999).addcmul_(gk, gk, value=0.001)
                mh = m[n] / (1 - 0.9 ** (t + 1)); sh = s[n] / (1 - 0.999 ** (t + 1)); sp = (R,) + (1,) * (P[n].dim() - 1)
                P[n].sub_(lr_t.view(sp) * mh / (sh.sqrt() + 1e-8))
            if t % TC["eval_every"] == 0 or t == steps - 1:
                vm = ((SQ.sq_forward(P, Xv) - yv) ** 2).mean(1); imp = torch.isfinite(vm) & (vm < bv); bv = torch.where(imp, vm, bv)
                for n in names:
                    sp = (R,) + (1,) * (P[n].dim() - 1); best[n] = torch.where(imp.view(sp), P[n].detach(), best[n])
    rows = []
    for i in range(R):
        Pi = {n: best[n][i:i + 1].double() for n in names}
        te = float(np.sqrt(np.mean((SQ.predict("squared", Pi, T["Xte"]) - T["yte"]) ** 2)) / T["sd"])
        a = Pi["a"][0].numpy(); Wm = Pi["W"][0].numpy(); Qk = (Wm.T * a) @ Wm
        ang = SQ.subspace_metrics(Qk, Wm.T, T["U"], T["U"].shape[1])["max_principal_angle_deg"]
        rows.append(dict(lr=lrs[i], cand=i, val_mse=float(bv[i]), test_nrmse=te, max_angle_deg=ang,
                         init_npos=int((a_init[i] > 0).sum()), final_npos=int((a > 0).sum()), final_nneg=int((a < 0).sum())))
    return rows

t0 = time.time(); res = dict(note=__doc__, runs=[])
T7 = SQ.make_task(8, 7, 0.0)
lam = T7["lam"]; res["seed7_true_eig_signs"] = dict(npos=int((lam > 0).sum()), nneg=int((lam < 0).sum()), lam=[float(x) for x in lam])
rec = [r for r in __import__("csv").DictReader(open("/workspace/snn_squared_neuron_v2/results/per_seed.csv"))
       if r["rank"] == "8" and r["seed"] == "7" and r["noise"] == "0.0" and r["method"] == "squared" and r["size"] == "8"]
res["exp02_recorded_row"] = rec[0] if rec else None
plan = [("seed7_random", 7, "random", list(range(8))), ("seed7_spectral", 7, "spectral", [0, 1])]
plan += [(f"seed{s}_random", s, "random", [0, 1]) for s in range(12) if s != 7]
for name, sd, init, gseeds in plan:
    T = T7 if sd == 7 else SQ.make_task(8, sd, 0.0)
    for g in gseeds:
        rows = train_all(T, 8, 900000 + 1000 * sd + g, init)
        for r in rows: r.update(run=name, data_seed=sd, init=init, gen_seed=g)
        res["runs"] += rows
        json.dump(res, open(os.path.join(OUT, "outlier_raw.json"), "w"), indent=1)
        print(f"[{time.time()-t0:6.0f}s] {name} gen {g}: test nRMSE per cand " + " ".join(f"{r['test_nrmse']:.3f}" for r in rows), flush=True)
res["seconds"] = time.time() - t0
json.dump(res, open(os.path.join(OUT, "outlier_raw.json"), "w"), indent=1)
print("done", res["seconds"])

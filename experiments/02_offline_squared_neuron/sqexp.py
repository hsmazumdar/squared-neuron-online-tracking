#!/usr/bin/env python3
"""Squared-input neuron compression experiment (v2).

Model (modern extension of slide-1 neuron):  y_hat = c + v^T x + sum_j a_j (w_j^T x)^2
Subcommands:
  identity   exact identity check + learned two-unit product fit
  sweep      rank sweep (use --smoke for a small smoke test, --fresh for fresh seeds)
  analyze    build per-seed / summary CSVs, bootstrap comparisons, plots
"""
import argparse, json, math, os, sys, time, glob, platform
import numpy as np
import torch
from scipy.linalg import subspace_angles, orth

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json")))

# ----------------------------------------------------------------------------- models (torch, batched over R replicas)
def sq_forward(P, X):
    """P: W (R,k,d), a (R,k), v (R,d), c (R).  X (n,d) -> (R,n)."""
    proj = X @ P["W"].transpose(1, 2)               # (R,n,k)  w_j^T x
    quad = (proj * proj * P["a"][:, None, :]).sum(-1)  # sum_j a_j (w_j^T x)^2
    lin = (X @ P["v"].T).T                           # (R,n)
    return P["c"][:, None] + lin + quad

def relu_forward(P, X):
    h = torch.relu(X @ P["W1"].transpose(1, 2) + P["b1"][:, None, :])  # (R,n,h)
    return (h * P["w2"][:, None, :]).sum(-1) + P["b2"][:, None]

FWD = {"squared": sq_forward, "relu": relu_forward}

def init_params(kind, width, d, R, gen, ymean):
    if kind == "squared":
        W = torch.randn(R, width, d, generator=gen) / math.sqrt(d)
        a = 0.1 * torch.randn(R, width, generator=gen)          # both signs allowed
        v = torch.zeros(R, d); c = torch.full((R,), float(ymean))
        return {"W": W, "a": a, "v": v, "c": c}
    else:
        b = 1.0 / math.sqrt(d)
        W1 = (torch.rand(R, width, d, generator=gen) * 2 - 1) * b
        b1 = (torch.rand(R, width, generator=gen) * 2 - 1) * b
        b2w = 1.0 / math.sqrt(width)
        w2 = (torch.rand(R, width, generator=gen) * 2 - 1) * b2w
        b2 = torch.full((R,), float(ymean))
        return {"W1": W1, "b1": b1, "w2": w2, "b2": b2}

def train_batched(kind, width, Xtr, ytr, Xva, yva, seed, steps=None):
    tc = CFG["neural_training"]; steps = steps or tc["steps"]
    lrs = [lr for lr in tc["lrs"] for _ in range(tc["inits_per_lr"])]
    R = len(lrs); d = Xtr.shape[1]
    gen = torch.Generator().manual_seed(int(seed))
    Xt = torch.tensor(Xtr, dtype=torch.float32); yt = torch.tensor(ytr, dtype=torch.float32)
    Xv = torch.tensor(Xva, dtype=torch.float32); yv = torch.tensor(yva, dtype=torch.float32)
    P = init_params(kind, width, d, R, gen, ytr.mean())
    names = list(P.keys())
    for k in names: P[k].requires_grad_(True)
    m = {k: torch.zeros_like(P[k]) for k in names}; s = {k: torch.zeros_like(P[k]) for k in names}
    lr0 = torch.tensor(lrs, dtype=torch.float32)
    best = {k: P[k].detach().clone() for k in names}
    best_val = torch.full((R,), float("inf")); best_step = torch.full((R,), -1, dtype=torch.long)
    nonfinite = torch.zeros(R, dtype=torch.bool)
    f = FWD[kind]; b1, b2, eps = 0.9, 0.999, 1e-8; ff = tc["cosine_final_lr_fraction"]
    for t in range(steps):
        pred = f(P, Xt)
        loss = ((pred - yt) ** 2).mean(1)
        g = torch.autograd.grad(loss.sum(), [P[k] for k in names])
        frac = ff + (1 - ff) * 0.5 * (1 + math.cos(math.pi * t / steps))
        lr_t = lr0 * frac
        with torch.no_grad():
            for k, gk in zip(names, g):
                gk = torch.nan_to_num(gk, nan=0.0, posinf=0.0, neginf=0.0)
                m[k].mul_(b1).add_(gk, alpha=1 - b1); s[k].mul_(b2).addcmul_(gk, gk, value=1 - b2)
                mh = m[k] / (1 - b1 ** (t + 1)); sh = s[k] / (1 - b2 ** (t + 1))
                shape = (R,) + (1,) * (P[k].dim() - 1)
                P[k].sub_(lr_t.view(shape) * mh / (sh.sqrt() + eps))
            if t % tc["eval_every"] == 0 or t == steps - 1:
                vm = ((f(P, Xv) - yv) ** 2).mean(1)
                fin = torch.isfinite(vm)
                nonfinite |= ~fin
                imp = fin & (vm < best_val)
                best_val = torch.where(imp, vm, best_val); best_step = torch.where(imp, torch.tensor(t), best_step)
                for k in names:
                    shape = (R,) + (1,) * (P[k].dim() - 1)
                    best[k] = torch.where(imp.view(shape), P[k].detach(), best[k])
    cands = [{"lr": lrs[i], "init": i % tc["inits_per_lr"], "best_val_mse_f32": float(best_val[i]),
              "best_step": int(best_step[i]), "ever_nonfinite": bool(nonfinite[i])} for i in range(R)]
    vals = best_val.numpy().copy(); vals[~np.isfinite(vals)] = np.inf
    i = int(np.argmin(vals))
    sel = {k: best[k][i:i + 1].detach().double() for k in names}
    return sel, cands, i

def predict(kind, P, X):
    with torch.no_grad():
        return FWD[kind](P, torch.tensor(X, dtype=torch.float64))[0].numpy()

# ----------------------------------------------------------------------------- ridge models (numpy float64)
def quad_features(X):
    d = X.shape[1]; iu = np.triu_indices(d)
    return X[:, iu[0]] * X[:, iu[1]], iu

def ridge_fit(F, y, alpha):
    mu = F.mean(0); ym = y.mean(); Fc = F - mu
    A = Fc.T @ Fc + alpha * len(y) * np.eye(F.shape[1])
    beta = np.linalg.solve(A, Fc.T @ (y - ym))
    return beta, ym - mu @ beta

def ridge_select(Ftr, ytr, Fva, yva):
    best = None
    for al in CFG["ridge_alphas"]:
        beta, b0 = ridge_fit(Ftr, ytr, al)
        mse = np.mean((Fva @ beta + b0 - yva) ** 2)
        if best is None or mse < best[0]: best = (mse, al, beta, b0)
    return best[1], best[2], best[3], len(CFG["ridge_alphas"])

# ----------------------------------------------------------------------------- cost model
def cost(method, size, d=16):
    if method == "linear":  return dict(params=d + 1, mults=d, adds=d, squarings=0, relu_cmp=0)
    if method == "fullquad":
        p = d * (d + 1) // 2
        return dict(params=p + d + 1, mults=(p - d) + (p + d), adds=p + d, squarings=d, relu_cmp=0)
    if method in ("squared", "ranktrunc"):
        k = size
        return dict(params=k * d + k + d + 1, mults=k * d + k + d, adds=k * (d - 1) + d + k, squarings=k, relu_cmp=0)
    if method == "relu":
        h = size
        return dict(params=h * d + h + h + 1, mults=h * d + h, adds=h * d + h, squarings=0, relu_cmp=h)
    raise ValueError(method)

# ----------------------------------------------------------------------------- data
def haar_orthogonal(rng, d):
    A = rng.standard_normal((d, d)); Qm, Rm = np.linalg.qr(A)
    return Qm * np.sign(np.diag(Rm))

def make_task(rank, seed, noise):
    d = CFG["d"]; bs = CFG["base_seed"]
    rx = np.random.default_rng([bs, seed, 1])
    n_tr, n_va, n_te, n_sh = CFG["n_train"], CFG["n_val"], CFG["n_test"], CFG["n_shift"]
    Xtr = rx.standard_normal((n_tr, d)); Xva = rx.standard_normal((n_va, d)); Xte = rx.standard_normal((n_te, d))
    Xsh = rx.uniform(-math.sqrt(3), math.sqrt(3), (n_sh, d))
    rq = np.random.default_rng([bs, seed, 2, rank])
    U = haar_orthogonal(rq, d)[:, :rank]
    lo, hi = CFG["eig_magnitude_range"]
    mag = rq.uniform(lo, hi, rank)
    npos = 1 if rank == 1 else math.ceil(rank / 2)
    lam = np.array([m if i < npos else -m for i, m in enumerate(mag)])
    Q = (U * lam) @ U.T
    qf = lambda X: np.einsum("ni,ij,nj->n", X, Q, X)
    sd = qf(Xtr).std()
    Q = Q / sd; lam = lam / sd
    ytr, yva, yte, ysh = qf(Xtr), qf(Xva), qf(Xte), qf(Xsh)
    sd_clean = ytr.std()          # == 1 by construction
    rn = np.random.default_rng([bs, seed, 3, rank, int(round(noise * 1000))])
    ytr_n = ytr + noise * sd_clean * rn.standard_normal(n_tr)
    yva_n = yva + noise * sd_clean * rn.standard_normal(n_va)
    return dict(Xtr=Xtr, Xva=Xva, Xte=Xte, Xsh=Xsh, ytr=ytr_n, yva=yva_n, ytr_clean=ytr, yva_clean=yva,
                yte=yte, ysh=ysh, Q=Q, U=U, lam=lam, sd=sd_clean, sd_shift=ysh.std())

# ----------------------------------------------------------------------------- subspace metrics
def subspace_metrics(Qhat, dirs, U, rank):
    out = {}
    ev, evec = np.linalg.eigh(Qhat)
    order = np.argsort(-np.abs(ev))
    top = evec[:, order[:rank]]
    out["max_principal_angle_deg"] = float(np.degrees(subspace_angles(top, U).max()))
    if dirs is not None and dirs.shape[1] > 0:
        B = orth(dirs)
        out["true_subspace_captured_by_span_w"] = float(np.linalg.norm(B.T @ U) ** 2 / rank)
    return out

def q_metrics(Qhat, dirs, T):
    out = subspace_metrics(Qhat, dirs, T["U"], T["U"].shape[1])
    out["rel_Q_frobenius_error"] = float(np.linalg.norm(Qhat - T["Q"]) / np.linalg.norm(T["Q"]))
    return out

# ----------------------------------------------------------------------------- one task = (rank, seed, noise), all methods
def run_task(args):
    rank, seed, noise, outdir, smoke, methods = args
    fn = os.path.join(outdir, f"task_r{rank:02d}_s{seed:03d}_n{noise:.2f}.json")
    if os.path.exists(fn): return fn
    torch.set_num_threads(1)
    t0 = time.time()
    T = make_task(rank, seed, noise)
    sd = T["sd"]; nv2 = (noise * sd) ** 2
    rows, cands_all = [], []
    def score(method, size, pred_va, pred_te, pred_sh, extra):
        mse_va = np.mean((pred_va - T["yva"]) ** 2)
        row = dict(rank=rank, seed=seed, noise=noise, method=method, size=size, **cost(method, size),
                   val_nrmse=float(np.sqrt(mse_va) / sd),
                   val_nrmse_noisecorr=float(np.sqrt(max(mse_va - nv2, 0.0)) / sd),
                   val_nrmse_clean=float(np.sqrt(np.mean((pred_va - T["yva_clean"]) ** 2)) / sd),
                   test_nrmse=float(np.sqrt(np.mean((pred_te - T["yte"]) ** 2)) / sd),
                   shift_nrmse=float(np.sqrt(np.mean((pred_sh - T["ysh"]) ** 2)) / sd),
                   shift_target_sd=float(T["sd_shift"]))
        fin = all(np.isfinite([row["val_nrmse"], row["test_nrmse"], row["shift_nrmse"]]))
        trained = method in ("squared", "relu")
        row["status"] = "ok" if (fin and (not trained or row["val_nrmse_clean"] < 1.0)) else "failed"
        row.update(extra); rows.append(row)
    sqw = CFG["sq_widths"]; rlw = CFG["relu_widths"]
    if smoke: sqw = [1, 4, 16]; rlw = [2, 16, 64]
    steps = 300 if smoke else None
    Xtr, Xva, Xte, Xsh, ytr, yva = T["Xtr"], T["Xva"], T["Xte"], T["Xsh"], T["ytr"], T["yva"]
    if "linear" in methods:
        al, beta, b0, nb = ridge_select(Xtr, ytr, Xva, yva)
        score("linear", 0, Xva @ beta + b0, Xte @ beta + b0, Xsh @ beta + b0, dict(alpha=al, search_budget=nb))
    Ftr, iu = quad_features(Xtr); Fva, _ = quad_features(Xva); Fte, _ = quad_features(Xte); Fsh, _ = quad_features(Xsh)
    full = lambda X, F: np.hstack([X, F])
    al, beta, b0, nb = ridge_select(full(Xtr, Ftr), ytr, full(Xva, Fva), yva)
    d = CFG["d"]; bq = beta[d:]
    Qh = np.zeros((d, d)); Qh[iu] = bq; Qh = (Qh + Qh.T) / 2  # diag: bq; offdiag split in half
    if "fullquad" in methods:
        pr = lambda X, F: full(X, F) @ beta + b0
        ex = dict(alpha=al, search_budget=nb)
        if noise == 0: ex.update(q_metrics(Qh, None, T))
        score("fullquad", 0, pr(Xva, Fva), pr(Xte, Fte), pr(Xsh, Fsh), ex)
    if "ranktrunc" in methods:
        ev, evec = np.linalg.eigh(Qh); order = np.argsort(-np.abs(ev))
        for k in sqw:
            Uk = evec[:, order[:k]]
            G = lambda X: np.hstack([X, (X @ Uk) ** 2])
            al2, b2_, c2, nb2 = ridge_select(G(Xtr), ytr, G(Xva), yva)
            pr = lambda X: G(X) @ b2_ + c2
            ex = dict(alpha=al2, search_budget=nb + nb2)
            if noise == 0:
                Qk = (Uk * b2_[d:]) @ Uk.T
                ex.update(q_metrics(Qk, Uk, T) if k >= rank else {"true_subspace_captured_by_span_w": float(np.linalg.norm(Uk.T @ T["U"]) ** 2 / rank),
                                                                   "rel_Q_frobenius_error": float(np.linalg.norm(Qk - T["Q"]) / np.linalg.norm(T["Q"]))})
            score("ranktrunc", k, pr(Xva), pr(Xte), pr(Xsh), ex)
    for kind, widths in (("squared", sqw), ("relu", rlw)):
        if kind not in methods: continue
        for k in widths:
            P, cands, isel = train_batched(kind, k, Xtr, ytr, Xva, yva, seed=hash((rank, seed, noise, kind, k)) % (2**31), steps=steps)
            ex = dict(search_budget=len(cands), sel_lr=cands[isel]["lr"], sel_init=cands[isel]["init"], sel_best_step=cands[isel]["best_step"],
                      n_cand_nonfinite=sum(c["ever_nonfinite"] for c in cands))
            if kind == "squared" and noise == 0:
                W = P["W"][0].numpy(); a = P["a"][0].numpy()
                Qk = (W.T * a) @ W
                if k >= rank: ex.update(q_metrics(Qk, W.T, T))
                else:
                    ex["true_subspace_captured_by_span_w"] = float(np.linalg.norm(orth(W.T).T @ T["U"]) ** 2 / rank)
                    ex["rel_Q_frobenius_error"] = float(np.linalg.norm(Qk - T["Q"]) / np.linalg.norm(T["Q"]))
                ex["n_pos_a"] = int((a > 0).sum()); ex["n_neg_a"] = int((a < 0).sum())
            score(kind, k, predict(kind, P, Xva), predict(kind, P, Xte), predict(kind, P, Xsh), ex)
            for ci, c in enumerate(cands):
                cands_all.append(dict(rank=rank, seed=seed, noise=noise, method=kind, size=k, cand=ci, selected=(ci == isel), **c))
    json.dump(dict(rows=rows, candidates=cands_all, seconds=time.time() - t0), open(fn + ".tmp", "w"))
    os.replace(fn + ".tmp", fn)
    return fn

def cmd_sweep(a):
    import concurrent.futures as cf, multiprocessing as mp
    seeds = CFG["fresh_seeds"] if a.fresh else CFG["seeds"]
    ranks = CFG["ranks"]; noises = CFG["noise_levels"]
    methods = a.methods.split(",")
    if a.smoke: seeds = seeds[:2]; ranks = [1, 8]
    outdir = os.path.join(HERE, a.outdir); os.makedirs(outdir, exist_ok=True)
    tasks = [(r, s, n, outdir, a.smoke, methods) for s in seeds for r in ranks for n in noises]
    tasks.sort(key=lambda t: -t[0])
    t0 = time.time(); done = 0
    with cf.ProcessPoolExecutor(max_workers=a.workers or CFG["workers"], mp_context=mp.get_context("fork")) as ex:
        futs = {ex.submit(run_task, t): t for t in tasks}
        for fu in cf.as_completed(futs):
            t = futs[fu]
            try: fu.result(); done += 1; print(f"[{time.time()-t0:7.1f}s] done {done}/{len(tasks)} rank={t[0]} seed={t[1]} noise={t[2]}", flush=True)
            except Exception as e: print(f"ERROR task {t[:3]}: {e!r}", flush=True)
    print(f"sweep finished: {done}/{len(tasks)} tasks in {time.time()-t0:.1f}s", flush=True)

# ----------------------------------------------------------------------------- identity / product
def cmd_identity(a):
    out = {}
    rng = np.random.default_rng(CFG["base_seed"] + 99)
    X = rng.uniform(-10, 10, (100000, 2))
    X = np.vstack([X, [[3, -4], [-3, 4], [-3, -4], [0, 5], [5, 0], [0, 0], [1e3, -1e3]]])
    P = {"W": torch.tensor([[[1.0, 1.0], [1.0, -1.0]]], dtype=torch.float64), "a": torch.tensor([[0.25, -0.25]], dtype=torch.float64),
         "v": torch.zeros(1, 2, dtype=torch.float64), "c": torch.zeros(1, dtype=torch.float64)}
    yhat = predict("squared", P, X); y = X[:, 0] * X[:, 1]
    err = np.abs(yhat - y); rel = err / np.maximum(np.abs(y), 1.0)
    out["identity"] = dict(n=len(X), input_range="Uniform(-10,10)^2 plus sign-edge cases and (1e3,-1e3)",
                           max_abs_err=float(err.max()), max_rel_err=float(rel.max()), n_mixed_sign=int((y < 0).sum()), n_same_sign=int((y > 0).sum()))
    assert rel.max() < 1e-12, "identity check failed"
    out["identity"]["passed"] = True
    # learned product fits
    learned = []
    for d_in, k in ((2, 2), (2, 1), (16, 2)):
        for seed in CFG["seeds"]:
            r = np.random.default_rng([CFG["base_seed"], seed, 77, d_in])
            Xtr = r.standard_normal((2048, d_in)); Xva = r.standard_normal((1024, d_in)); Xte = r.standard_normal((4096, d_in))
            Xsh = r.uniform(-math.sqrt(3), math.sqrt(3), (4096, d_in))
            f = lambda X: X[:, 0] * X[:, 1]
            sd = f(Xtr).std()
            Pk, cands, isel = train_batched("squared", k, Xtr, f(Xtr), Xva, f(Xva), seed=1000 + seed)
            W = Pk["W"][0].numpy(); av = Pk["a"][0].numpy(); Qk = (W.T * av) @ W
            Qt = np.zeros((d_in, d_in)); Qt[0, 1] = Qt[1, 0] = 0.5
            learned.append(dict(d=d_in, k=k, seed=seed,
                                test_nrmse=float(np.sqrt(np.mean((predict("squared", Pk, Xte) - f(Xte)) ** 2)) / sd),
                                shift_nrmse=float(np.sqrt(np.mean((predict("squared", Pk, Xsh) - f(Xsh)) ** 2)) / sd),
                                rel_Q_err=float(np.linalg.norm(Qk - Qt) / np.linalg.norm(Qt)),
                                a=[float(x) for x in av], W=[[float(x) for x in w[:min(d_in, 4)]] for w in W],
                                v_norm=float(np.linalg.norm(Pk["v"][0].numpy())), c=float(Pk["c"][0]),
                                n_cand_nonfinite=sum(c["ever_nonfinite"] for c in cands)))
            print(learned[-1]["d"], learned[-1]["k"], seed, round(learned[-1]["test_nrmse"], 6), flush=True)
    out["learned"] = learned
    json.dump(out, open(os.path.join(HERE, "results", "identity_and_product.json"), "w"), indent=1)
    print(json.dumps(out["identity"], indent=1))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("identity")
    s = sp.add_parser("sweep"); s.add_argument("--smoke", action="store_true"); s.add_argument("--fresh", action="store_true")
    s.add_argument("--outdir", default="results/raw"); s.add_argument("--methods", default="linear,fullquad,ranktrunc,squared,relu")
    s.add_argument("--workers", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    {"identity": cmd_identity, "sweep": cmd_sweep}[a.cmd](a)

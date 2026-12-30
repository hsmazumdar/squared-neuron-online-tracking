#!/usr/bin/env python3
"""Exp04 (derived from exp03 oadapt.py): online adaptation on drifting low-rank quadratic targets.

Squared-input network y_hat = c + v^T x + sum_j a_j (w_j^T x)^2 updated sample-by-sample (NLMS)
vs rank-truncated quadratic ridge alternatives (sliding-window refit, RLS + truncation), ReLU MLP, static.
All methods prequential: predict then update.  Subcommands: sweep [--smoke], (analysis in analyze.py)
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, math, time, sys
import numpy as np
from scipy.linalg import expm

np.seterr(all="ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json")))
d = CFG["d"]; B = CFG["burn_in"]; T = CFG["stream_len"]
IU = np.triu_indices(d)
SCEN = {s: i for i, s in enumerate(["abrupt", "rotate_slow", "rotate_fast", "eigdrift", "mixed"])}
P_FULL = 1 + d + len(IU[0])          # 153

# ---------------------------------------------------------------- cost model (per sample, prequential predict + update)
def C(**kw):
    out = dict(adds=0, mults=0, squarings=0, divs=0, relu_cmp=0)
    out.update(kw); return out
def addc(*cs):
    out = C()
    for c in cs:
        for k in out: out[k] += c[k]
    return out
def scale(c, f): return {k: v * f for k, v in c.items()}
def total(c): return sum(c.values())

def pred_sq(k):      # exp02 convention
    return C(mults=k * d + k + d, adds=k * (d - 1) + d + k, squarings=k)
def upd_sq_nlms(k):
    return C(adds=1 + (d - 1) + 2 * (k - 1) + 4 + 1 + d + k + k * d,
             mults=2 * k + 1 + 1 + d + k + k + k * d, squarings=d + 2 * k, divs=1)
def pred_relu(h): return C(mults=h * d + h, adds=h * d + h, relu_cmp=h)
def upd_relu_nlms(h):
    return C(adds=1 + 2 * (h - 1) + (d - 1) + 1 + 3 + 1 + h + 1 + h + h * d,
             mults=h + 1 + 1 + h + h + h * d, squarings=2 * h + d, divs=1)
def quad_feat_cost(n=1): return C(mults=n * (len(IU[0]) - d), squarings=n * d)
def pred_fullquad(): return addc(quad_feat_cost(), C(mults=P_FULL - 1, adds=P_FULL - 1))
def upd_rls():
    p = P_FULL; s = p * (p + 1) // 2
    return C(mults=p * p + p + p + p + s + s, adds=p * (p - 1) + p + 1 + p + s, divs=1)
def eigh_cost(n=d): f = 9 * n ** 3 / 2; return C(mults=f, adds=f)
def chol_cost(p): return C(mults=p ** 3 / 3 + p * p, adds=p ** 3 / 3 + p * p)
def ridge_build_cost(n, p):   # centring + Gram (upper tri) + F^T y + ridge diag
    s = p * (p + 1) // 2
    return C(adds=2 * n * p + 2 * n + n * s + n * p + p, mults=n * s + n * p, divs=p + 1)
def refit_cost_recompute(W, k):
    p = P_FULL - 1; q = d + k
    return addc(quad_feat_cost(W), ridge_build_cost(W, p), chol_cost(p), eigh_cost(),
                C(mults=W * k * d, adds=W * k * (d - 1), squarings=W * k), ridge_build_cost(W, q), chol_cost(q))
def window_costs(W, R, k):
    """returns dict of per-sample amortised cost for both strategies + memory"""
    p = P_FULL - 1; s = p * (p + 1) // 2; q = d + k
    rec = addc(pred_sq(k), scale(refit_cost_recompute(W, k), 1.0 / R))
    mem_rec = W * (d + 1) + (k * d + k + d + 1)
    # incremental sufficient statistics: add new / drop old sample to Gram, sums
    inc_ps = addc(quad_feat_cost(2), C(mults=2 * (s + p), adds=2 * (s + p) + 2 * p + 2))
    inc_refit = addc(C(mults=s + p, adds=s + p, divs=p + 1), chol_cost(p), eigh_cost(),
                     C(mults=W * k * d, adds=W * k * (d - 1), squarings=W * k), ridge_build_cost(W, q), chol_cost(q))
    inc = addc(pred_sq(k), inc_ps, scale(inc_refit, 1.0 / R))
    mem_inc = mem_rec + s + p + p + 2
    return dict(recompute=rec, incremental=inc, mem_recompute=mem_rec, mem_incremental=mem_inc)

# ---- exp04 cost additions
def upd_coef_nlms(k):
    # e:1 add; ||x||^2: d sq, d-1 adds; sum p^4: k sq, k-1 adds; gn=1+xx+s4: 2 adds; +eps: 1 add; st=mu*e/gn: 1 mult 1 div
    # c+=st: 1 add; v+=st*x: d mult d add; a+=st*p2: k mult k add
    return C(adds=1 + (d - 1) + (k - 1) + 3 + 1 + d + k, mults=1 + d + k, squarings=d + k, divs=1)
def upd_w_step(k):
    # s=2ap: 2k mults; sum s^2: k sq, k-1 adds; *xx: 1 mult; gn_w: 1 add; st_w=mu_w*e/gn_w: 1 mult 1 div; st_w*s: k mults; W+=(.)x: kd mults kd adds
    return C(mults=2 * k + 1 + 1 + k + k * d, adds=(k - 1) + 1 + k * d, squarings=k, divs=1)
def upd_w_accum_sample(k):
    # s: 2k mults; sum s^2: k sq, k-1 adds; *xx 1 mult; gn_w 1 add; g=e/gn_w 1 div; g*s: k mults; G+=(.)x: kd mults kd adds
    return C(mults=2 * k + 1 + k + k * d, adds=(k - 1) + 1 + k * d, squarings=k, divs=1)
def upd_w_accum_apply(k):   # every P samples: W += (mu_w/P) G  (constant precomputed)
    return C(mults=k * d, adds=k * d)
def upd_fq_nlms():
    p = P_FULL   # bias feature = 1: no squaring / mult needed for it
    return C(squarings=p - 1, adds=(p - 2) + 1 + 1 + 1 + p, mults=1 + (p - 1), divs=1)

def method_cost(method, rank, cfg=None):
    k = rank; p = P_FULL
    if method == "static": c = pred_sq(k); mem = k * d + k + d + 1; strat = "predict only"
    elif method == "squared_k1x": c = addc(pred_sq(k), upd_sq_nlms(k)); mem = k * d + k + d + 1; strat = "NLMS"
    elif method == "squared_k2x": k2 = 2 * k; c = addc(pred_sq(k2), upd_sq_nlms(k2)); mem = k2 * d + k2 + d + 1; strat = "NLMS"
    elif method == "relu": h = relu_width(k); c = addc(pred_relu(h), upd_relu_nlms(h)); mem = h * d + 2 * h + 1; strat = "NLMS"
    elif method == "rls_full": c = addc(pred_fullquad(), upd_rls()); mem = p * (p + 1) // 2 + p; strat = "RLS"
    elif method == "rls_trunc":
        c = addc(quad_feat_cost(), upd_rls(), pred_sq(k), scale(addc(eigh_cost(), C(adds=d - k)), 1.0 / CFG["rls_trunc_every"]))
        mem = p * (p + 1) // 2 + p + k * d + k + d + 1; strat = "RLS+trunc"
    elif method.startswith("rt_win"):
        R = cfg["R"] if "R" in cfg else (100 if method == "rt_win_R100" else 1000)
        W = cfg["W"]; wc = window_costs(W, R, k)
        if total(wc["recompute"]) <= total(wc["incremental"]): c, mem, strat = wc["recompute"], wc["mem_recompute"], "recompute"
        else: c, mem, strat = wc["incremental"], wc["mem_incremental"], "incremental"
    elif method == "frozen": c = addc(pred_sq(k), upd_coef_nlms(k)); mem = k * d + k + d + 1; strat = "coef-NLMS"
    elif method == "tworate":
        P = cfg["P"]; c = addc(pred_sq(k), upd_coef_nlms(k), scale(upd_w_step(k), 1.0 / P)); mem = k * d + k + d + 1; strat = f"two-rate P={P}"
    elif method in ("tworate_acc", "tworate_accsum"):
        P = cfg["P"]; c = addc(pred_sq(k), upd_coef_nlms(k), upd_w_accum_sample(k), scale(upd_w_accum_apply(k), 1.0 / P)); mem = 2 * k * d + k + d + 1; strat = f"two-rate-acc P={P}"
    elif method == "fq_nlms": c = addc(pred_fullquad(), upd_fq_nlms()); mem = p; strat = "NLMS"
    else: raise ValueError(method)
    out = dict(c); out["ops_total"] = total(c); out["state_floats"] = mem; out["cost_strategy"] = strat
    return out

def relu_width(k):
    return int(round((k * d + k + d + 1 - 1) / (d + 2)))

def deployed_params(method, rank):
    k = rank
    if method in ("static", "squared_k1x", "rt_win_R100", "rt_win_R1000", "rt_win", "rls_trunc", "tworate", "tworate_acc", "tworate_accsum", "frozen"): return k * d + k + d + 1
    if method == "fq_nlms": return P_FULL
    if method == "squared_k2x": return 2 * k * d + 2 * k + d + 1
    if method == "relu": h = relu_width(k); return h * d + 2 * h + 1
    if method == "rls_full": return P_FULL

# ---------------------------------------------------------------- data
def haar(rng, n):
    A = rng.standard_normal((n, n)); Qm, Rm = np.linalg.qr(A)
    return Qm * np.sign(np.diag(Rm))

def draw_lam(rng, r):
    lo, hi = CFG["eig_magnitude_range"]; mag = rng.uniform(lo, hi, r)
    npos = math.ceil(r / 2)
    lam = np.where(np.arange(r) < npos, mag, -mag)
    return lam / np.sqrt(2 * np.sum(lam ** 2))

def make_stream(scen, rank, seed, noise):
    bs = CFG["base_seed"]; N = B + T
    rx = np.random.default_rng([bs, seed, 1, rank, SCEN[scen]])
    X = rx.standard_normal((N, d))
    rq = np.random.default_rng([bs, seed, 2, rank, SCEN[scen]])
    U0 = haar(rq, d)[:, :rank]; lam0 = draw_lam(rq, rank)
    tau = np.maximum(np.arange(N) - B, 0)          # drift clock: 0 during burn-in and at first stream sample
    if scen == "abrupt":
        S = CFG["switch_every"]; nseg = T // S
        Us = [U0] + [haar(rq, d)[:, :rank] for _ in range(nseg - 1)]
        Ls = [lam0] + [draw_lam(rq, rank) for _ in range(nseg - 1)]
        seg = np.zeros(N, int); seg[B:] = np.arange(T) // S
        U_all = np.stack(Us)[seg]; lam_all = np.stack(Ls)[seg]
    if scen.startswith("rotate") or scen == "mixed":
        G = rq.standard_normal((d, d)); G = G - G.T
        G = G / np.abs(np.linalg.eigvals(G)).max()
        spd = CFG["mixed"]["rotation_deg_per_1000"] if scen == "mixed" else CFG["rotation_speed_deg_per_1000"][scen]
        theta = math.radians(spd) / 1000.0
        Rs = expm(theta * G)
        U_all = np.empty((N, d, rank)); U_all[:B + 1] = U0
        U = U0.copy()
        for n in range(B + 1, N):
            U = Rs @ U; U_all[n] = U
        lam_all = np.broadcast_to(lam0, (N, rank)).copy()
    if scen in ("eigdrift", "mixed"):
        ef = CFG["eigdrift"]; Tf = ef["flip_samples"]
        s = rq.choice([-1.0, 1.0], rank)
        lam_all = lam0[None, :] * (1 + 0.5 * s[None, :] * np.sin(2 * np.pi * tau[:, None] / T))
        lam_all[:, 0] = lam0[0] * np.cos(np.pi * np.minimum(tau, Tf) / Tf)
        lam_all = lam_all / np.sqrt(2 * np.sum(lam_all ** 2, 1, keepdims=True))
        if scen == "eigdrift": U_all = np.broadcast_to(U0, (N, d, rank))
    proj = np.einsum("nd,ndr->nr", X, U_all)
    yc = (proj ** 2 * lam_all).sum(1)
    rn = np.random.default_rng([bs, seed, 3, rank, SCEN[scen], int(round(noise * 1000))])
    yo = yc + noise * rn.standard_normal(N)       # clean sd == 1 analytically
    return dict(X=X, yc=yc, yo=yo, U_all=U_all, lam_all=lam_all)

# ---------------------------------------------------------------- offline fits
def quad(X): return X[:, IU[0]] * X[:, IU[1]]
def ridge_fit(F, y, alpha):
    mu = F.mean(0); ym = y.mean(); Fc = F - mu
    A = Fc.T @ Fc + alpha * len(y) * np.eye(F.shape[1])
    beta = np.linalg.solve(A, Fc.T @ (y - ym))
    return beta, ym - mu @ beta
def coef_to_Q(bq):
    Qh = np.zeros(bq.shape[:-1] + (d, d)); Qh[..., IU[0], IU[1]] = bq
    return (Qh + np.swapaxes(Qh, -1, -2)) / 2
def fit_rt(X, y, alpha, k, alpha2=None):
    Phi = np.hstack([X, quad(X)]); beta, b0 = ridge_fit(Phi, y, alpha)
    ev, evec = np.linalg.eigh(coef_to_Q(beta[d:])); o = np.argsort(-np.abs(ev))[:k]
    Uk = evec[:, o].T
    G = np.hstack([X, (X @ Uk.T) ** 2]); b2, c2 = ridge_fit(G, y, alpha if alpha2 is None else alpha2)
    return dict(c=c2, v=b2[:d], U=Uk, b=b2[d:])
def pred_model(m, X): return m["c"] + X @ m["v"] + ((X @ m["U"].T) ** 2) @ m["b"]

def burnin_select(X, y, k):
    """holdout alpha selection (first 1500 / last 500), then refit on all burn-in"""
    h = CFG["burn_in_holdout"]; Xt, yt, Xv, yv = X[:-h], y[:-h], X[-h:], y[-h:]
    al = CFG["burn_in_ridge_alphas"]; Pt, Pv = np.hstack([Xt, quad(Xt)]), np.hstack([Xv, quad(Xv)])
    best = min(al, key=lambda a: np.mean((Pv @ ridge_fit(Pt, yt, a)[0] + ridge_fit(Pt, yt, a)[1] - yv) ** 2))
    m_t = None
    best2 = min(al, key=lambda a2: np.mean((pred_model(fit_rt(Xt, yt, best, k, a2), Xv) - yv) ** 2))
    return fit_rt(X, y, best, k, best2), best, best2

def mlp_burnin(X, y, h, seed, steps=2000):
    hh = CFG["burn_in_holdout"]; Xt, yt, Xv, yv = X[:-hh], y[:-hh], X[-hh:], y[-hh:]
    lrs = np.repeat([0.003, 0.01, 0.03], 2); R = len(lrs); n = len(yt)
    rng = np.random.default_rng(seed)
    b = 1 / math.sqrt(d)
    P = dict(W1=rng.uniform(-b, b, (R, h, d)), b1=rng.uniform(-b, b, (R, h)),
             w2=rng.uniform(-1 / math.sqrt(h), 1 / math.sqrt(h), (R, h)), b2=np.full(R, yt.mean()))
    m = {k: np.zeros_like(v) for k, v in P.items()}; s = {k: np.zeros_like(v) for k, v in P.items()}
    best = {k: v.copy() for k, v in P.items()}; bestv = np.full(R, np.inf)
    def fwd(P, X):
        Z = np.einsum("nd,rhd->rnh", X, P["W1"]) + P["b1"][:, None, :]
        H = np.maximum(Z, 0); return Z, H, (H * P["w2"][:, None, :]).sum(-1) + P["b2"][:, None]
    for t in range(steps):
        lr = lrs * (0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * t / steps)))
        Z, H, yh = fwd(P, Xt); g = 2 * (yh - yt) / n
        gZ = g[:, :, None] * P["w2"][:, None, :] * (Z > 0)
        G = dict(W1=np.einsum("rnh,nd->rhd", gZ, Xt), b1=gZ.sum(1), w2=(H * g[:, :, None]).sum(1), b2=g.sum(1))
        for k in P:
            m[k] = 0.9 * m[k] + 0.1 * G[k]; s[k] = 0.999 * s[k] + 0.001 * G[k] ** 2
            mh = m[k] / (1 - 0.9 ** (t + 1)); sh = s[k] / (1 - 0.999 ** (t + 1))
            P[k] = P[k] - lr.reshape((R,) + (1,) * (P[k].ndim - 1)) * mh / (np.sqrt(sh) + 1e-8)
        if t % 50 == 0 or t == steps - 1:
            vm = np.mean((fwd(P, Xv)[2] - yv) ** 2, 1); vm[~np.isfinite(vm)] = np.inf
            imp = vm < bestv; bestv = np.where(imp, vm, bestv)
            for k in P: best[k][imp] = P[k][imp]
    i = int(np.argmin(bestv))
    return {k: v[i].copy() for k, v in best.items()}, float(np.sqrt(bestv[i])), float(lrs[i])

# ---------------------------------------------------------------- helpers
def max_angle_deg(Uh, Ut):
    """Uh, Ut: (d, r) with orthonormal columns -> largest principal angle in degrees"""
    sv = np.linalg.svd(Uh.T @ Ut, compute_uv=False)
    return float(np.degrees(np.arccos(np.clip(sv.min(), -1, 1))))
def top_r(Qh, r):
    ev, evec = np.linalg.eigh(Qh); o = np.argsort(-np.abs(ev))[:r]; return evec[:, o]
def bad(yh): return (~np.isfinite(yh)) | (np.abs(yh) > 1e6)

# ---------------------------------------------------------------- online methods; each returns E2 (M,T) clean sq err, Eo (M,) obs mse, ang (M,nA), div (M,)
def run_squared(S, m0, mus, rank):
    X, yo, yc = S["X"], S["yo"], S["yc"]
    M = len(mus); mu = np.asarray(mus, float)
    W = np.repeat((np.sqrt(np.abs(m0["b"]))[:, None] * m0["U"])[None], M, 0)
    a = np.repeat(np.sign(m0["b"])[None], M, 0).astype(float); a[a == 0] = 1.0
    v = np.repeat(m0["v"][None], M, 0).copy(); c = np.full(M, float(m0["c"]))
    E2 = np.empty((M, T)); Eo = np.zeros(M); div = np.zeros(M, bool)
    ae = CFG["angle_every"]; ang = np.full((M, T // ae), np.nan); eps = CFG["nlms_eps"]
    for t in range(T):
        n = B + t; x = X[n]
        if t % ae == 0:
            Qh = np.einsum("mkd,mk,mke->mde", W, a, W)
            ev, evec = np.linalg.eigh(Qh)
            o = np.argsort(-np.abs(ev), 1)[:, :rank]
            Ut = S["U_all"][n]
            for i in range(M):
                if np.all(np.isfinite(Qh[i])): ang[i, t // ae] = max_angle_deg(evec[i][:, o[i]], Ut)
        p = W @ x; p2 = p * p
        yh = c + v @ x + (a * p2).sum(1)
        div |= bad(yh)
        E2[:, t] = (yh - yc[n]) ** 2; e = yo[n] - yh; Eo += e * e
        s = 2 * a * p; xx = x @ x
        gn = 1 + xx + (p2 * p2).sum(1) + (s * s).sum(1) * xx
        st = mu * e / (gn + eps)
        c += st; v += st[:, None] * x; a += st[:, None] * p2; W += (st[:, None] * s)[:, :, None] * x[None, None, :]
    return E2, Eo / T, ang, div

def run_relu(S, P0, mus):
    X, yo, yc = S["X"], S["yo"], S["yc"]
    M = len(mus); mu = np.asarray(mus, float)
    W1 = np.repeat(P0["W1"][None], M, 0); b1 = np.repeat(P0["b1"][None], M, 0)
    w2 = np.repeat(P0["w2"][None], M, 0); b2 = np.full(M, float(P0["b2"]))
    E2 = np.empty((M, T)); Eo = np.zeros(M); div = np.zeros(M, bool); eps = CFG["nlms_eps"]
    for t in range(T):
        n = B + t; x = X[n]
        z = W1 @ x + b1; hd = np.maximum(z, 0)
        yh = (hd * w2).sum(1) + b2
        div |= bad(yh)
        E2[:, t] = (yh - yc[n]) ** 2; e = yo[n] - yh; Eo += e * e
        gb1 = w2 * (z > 0); xx = x @ x
        gn = (hd * hd).sum(1) + 1 + (gb1 * gb1).sum(1) * (1 + xx)
        st = mu * e / (gn + eps)
        w2 += st[:, None] * hd; b2 += st; sg = st[:, None] * gb1; b1 += sg; W1 += sg[:, :, None] * x[None, None, :]
    return E2, Eo / T, None, div

def trunc_from_theta(theta, k):
    c = theta[:, 0]; v = theta[:, 1:d + 1]; Qh = coef_to_Q(theta[:, d + 1:])
    ev, evec = np.linalg.eigh(Qh)
    o = np.argsort(-np.abs(ev), 1); keep, drop = o[:, :k], o[:, k:]
    b = np.take_along_axis(ev, keep, 1)
    U = np.take_along_axis(evec, keep[:, None, :], 2).transpose(0, 2, 1)
    c2 = c + np.take_along_axis(ev, drop, 1).sum(1)
    return c2, v.copy(), U, b, Qh

def run_rls(S, lams, rank, alpha0):
    X, yo, yc = S["X"], S["yo"], S["yc"]
    Phi = np.hstack([np.ones((B + T, 1)), X, quad(X)]); p = Phi.shape[1]
    M = len(lams); lam = np.asarray(lams, float); il = 1 / lam
    Pb = Phi[:B]; A = Pb.T @ Pb + alpha0 * B * np.diag(np.r_[0.0, np.ones(p - 1)])
    Ai = np.linalg.inv(A); Ai = 0.5 * (Ai + Ai.T); th0 = Ai @ (Pb.T @ yo[:B])
    P = np.repeat(Ai[None], M, 0); th = np.repeat(th0[None], M, 0)
    E2f = np.empty((M, T)); E2t = np.empty((M, T)); Eof = np.zeros(M); Eot = np.zeros(M)
    divf = np.zeros(M, bool); divt = np.zeros(M, bool)
    ae = CFG["angle_every"]; te = CFG["rls_trunc_every"]; ang = np.full((M, T // ae), np.nan)
    ct, vt, Ut, bt, Qh = trunc_from_theta(th, rank)
    for t in range(T):
        n = B + t; x = X[n]; ph = Phi[n]
        if t % te == 0 and t > 0: ct, vt, Ut, bt, Qh = trunc_from_theta(th, rank)
        if t % ae == 0:
            for i in range(M):
                if np.all(np.isfinite(Qh[i])): ang[i, t // ae] = max_angle_deg(Ut[i].T, S["U_all"][n])
        yf = th @ ph
        yt = ct + vt @ x + ((Ut @ x) ** 2 * bt).sum(1)
        divf |= bad(yf); divt |= bad(yt)
        E2f[:, t] = (yf - yc[n]) ** 2; E2t[:, t] = (yt - yc[n]) ** 2
        ef = yo[n] - yf; Eof += ef * ef; et = yo[n] - yt; Eot += et * et
        pi = P @ ph; den = lam + pi @ ph; kg = pi / den[:, None]
        th += kg * ef[:, None]
        P -= kg[:, :, None] * pi[:, None, :]; P *= il[:, None, None]
        if t % 1000 == 999: P = 0.5 * (P + P.transpose(0, 2, 1))
        if not np.all(np.isfinite(th)): divf |= ~np.all(np.isfinite(th), 1); divt |= divf
    return (E2f, Eof / T, ang, divf), (E2t, Eot / T, ang, divt)

def run_window(S, Ws, alphas, R, rank):
    X, yo, yc = S["X"], S["yo"], S["yc"]
    cfgs = [(W, al) for W in Ws for al in alphas]; M = len(cfgs)
    E2 = np.empty((M, T)); Eo = np.zeros(M); div = np.zeros(M, bool)
    ae = CFG["angle_every"]; ang = np.full((M, T // ae), np.nan)
    for i, (W, al) in enumerate(cfgs):
        m = fit_rt(X[B - min(W, B):B], yo[B - min(W, B):B], al, rank)
        for st in range(0, T, R):
            en = min(st + R, T); idx = slice(B + st, B + en)
            yh = pred_model(m, X[idx])
            if bad(yh).any(): div[i] = True
            E2[i, st:en] = (yh - yc[idx]) ** 2; Eo[i] += np.sum((yo[idx] - yh) ** 2)
            for tc in range(((st + ae - 1) // ae) * ae, en, ae):
                ang[i, tc // ae] = max_angle_deg(m["U"].T, S["U_all"][B + tc])
            ne = B + en; m = fit_rt(X[max(0, ne - W):ne], yo[max(0, ne - W):ne], al, rank)
    return E2, Eo / T, ang, div, cfgs

def run_static(S, m0, rank):
    X, yo, yc = S["X"], S["yo"], S["yc"]
    yh = pred_model(m0, X[B:]); E2 = ((yh - yc[B:]) ** 2)[None]
    ae = CFG["angle_every"]
    ang = np.array([[max_angle_deg(m0["U"].T, S["U_all"][B + t]) for t in range(0, T, ae)]])
    return E2, np.array([np.mean((yo[B:] - yh) ** 2)]), ang, bad(yh).any()[None]

# ---------------------------------------------------------------- metrics from per-sample clean squared errors
def recovery(e2, switches, thr, win):
    cs = np.concatenate([[0.0], np.cumsum(e2)]); out = []
    S = CFG["switch_every"]
    for s in switches:
        t = np.arange(s + win - 1, min(s + S, T))
        r = np.sqrt((cs[t + 1] - cs[t + 1 - win]) / win)
        hit = np.nonzero(r <= thr)[0]
        out.append(int(t[hit[0]] - s + 1) if len(hit) else None)
    return out

def summarize(e2, obs, ang, div, scen):
    blk = CFG["block"]
    res = dict(diverged=bool(div), avg_nrmse=float(np.sqrt(np.mean(e2))) if not div else None,
               obs_mse=float(obs) if np.isfinite(obs) and not div else None)
    q = T // 4
    res["quarter_nrmse"] = [float(np.sqrt(np.mean(e2[i * q:(i + 1) * q]))) if not div else None for i in range(4)]
    if scen == "abrupt" and not div:
        sw = list(range(CFG["switch_every"], T, CFG["switch_every"]))
        res["recovery"] = {str(th): recovery(e2, sw, th, CFG["recovery_window"]) for th in CFG["recovery_thresholds"]}
        S_ = CFG["switch_every"]
        res["seg_final1000_nrmse"] = [float(np.sqrt(np.mean(e2[s + S_ - 1000:s + S_]))) for s in range(0, T, S_)]
    if ang is not None:
        res["mean_angle_deg"] = float(np.nanmean(ang)) if np.isfinite(ang).any() else None
        res["final_quarter_angle_deg"] = float(np.nanmean(ang[-len(ang) // 4:])) if np.isfinite(ang).any() else None
    curve = e2.reshape(-1, blk).mean(1).astype(np.float32)
    return res, curve


# ---------------------------------------------------------------- exp04 runners
def _angles_from_WaQ(W, a, Ut, ang, col, rank):
    Qh = np.einsum("mkd,mk,mke->mde", W, a, W)
    fin = np.all(np.isfinite(Qh.reshape(len(Qh), -1)), 1)
    if not fin.any(): return
    ev, evec = np.linalg.eigh(np.where(fin[:, None, None], Qh, 0.0))
    o = np.argsort(-np.abs(ev), 1)[:, :rank]
    for i in np.nonzero(fin)[0]: ang[i, col] = max_angle_deg(evec[i][:, o[i]], Ut)

def run_tworate(S, m0, cfgs, rank, accum=False, accsum=False):
    """cfgs: dicts with P (0 = frozen projections), mu_a, mu_w."""
    X, yo, yc = S["X"], S["yo"], S["yc"]
    M = len(cfgs); mua = np.array([c["mu_a"] for c in cfgs], float); muw = np.array([c.get("mu_w", 0.0) for c in cfgs], float)
    Pv = np.array([c["P"] for c in cfgs], int); Ps = np.where(Pv > 0, Pv, 1)
    W = np.repeat((np.sqrt(np.abs(m0["b"]))[:, None] * m0["U"])[None], M, 0)
    a = np.repeat(np.sign(m0["b"])[None], M, 0).astype(float); a[a == 0] = 1.0
    v = np.repeat(m0["v"][None], M, 0).copy(); c = np.full(M, float(m0["c"]))
    G = np.zeros_like(W) if accum else None
    E2 = np.empty((M, T)); Eo = np.zeros(M); div = np.zeros(M, bool)
    ae = CFG["angle_every"]; ang = np.full((M, T // ae), np.nan); eps = CFG["nlms_eps"]
    for t in range(T):
        n = B + t; x = X[n]
        if t % ae == 0: _angles_from_WaQ(W, a, S["U_all"][n], ang, t // ae, rank)
        p = W @ x; p2 = p * p
        yh = c + v @ x + (a * p2).sum(1)
        div |= bad(yh)
        E2[:, t] = (yh - yc[n]) ** 2; e = yo[n] - yh; Eo += e * e
        xx = x @ x; gc = 1 + xx + (p2 * p2).sum(1)
        sa = mua * e / (gc + eps)
        s = 2 * a * p
        if accum:
            gw = gc + (s * s).sum(1) * xx
            G += ((e / (gw + eps))[:, None] * s)[:, :, None] * x[None, None, :]
            due = (Pv > 0) & ((t + 1) % Ps == 0)
            if due.any():
                W[due] += (muw[due] if accsum else muw[due] / Pv[due])[:, None, None] * G[due]; G[due] = 0.0
        else:
            due = (Pv > 0) & (t % Ps == 0)
            if due.any():
                gw = gc + (s * s).sum(1) * xx; sw = np.where(due, muw * e / (gw + eps), 0.0)
                W += (sw[:, None] * s)[:, :, None] * x[None, None, :]
        c += sa; v += sa[:, None] * x; a += sa[:, None] * p2
    return E2, Eo / T, ang, div

def burnin_theta(X, yo, alpha0):
    Phi = np.hstack([np.ones((len(X), 1)), X, quad(X)]); p = Phi.shape[1]
    A = Phi.T @ Phi + alpha0 * len(X) * np.diag(np.r_[0.0, np.ones(p - 1)])
    return np.linalg.solve(A, Phi.T @ yo)

def run_fq(S, th0, mus, rank):
    X, yo, yc = S["X"], S["yo"], S["yc"]
    Phi = np.hstack([np.ones((B + T, 1)), X, quad(X)])
    M = len(mus); mu = np.asarray(mus, float); th = np.repeat(th0[None], M, 0)
    E2 = np.empty((M, T)); Eo = np.zeros(M); div = np.zeros(M, bool)
    ae = CFG["angle_every"]; ang = np.full((M, T // ae), np.nan); eps = CFG["nlms_eps"]
    for t in range(T):
        n = B + t; ph = Phi[n]
        if t % ae == 0:
            Qh = coef_to_Q(th[:, d + 1:]); fin = np.all(np.isfinite(Qh.reshape(M, -1)), 1)
            if fin.any():
                ev, evec = np.linalg.eigh(np.where(fin[:, None, None], Qh, 0.0)); o = np.argsort(-np.abs(ev), 1)[:, :rank]
                for i in np.nonzero(fin)[0]: ang[i, t // ae] = max_angle_deg(evec[i][:, o[i]], S["U_all"][n])
        yh = th @ ph
        div |= bad(yh)
        E2[:, t] = (yh - yc[n]) ** 2; e = yo[n] - yh; Eo += e * e
        st = mu * e / (ph @ ph + eps)
        th += st[:, None] * ph
    return E2, Eo / T, ang, div

def run_window_fast(S, Ws, alphas, Rs, rank):
    """rank-truncated ridge on sliding windows; window sufficient statistics from a prefix-sum ring buffer.
    Fit is algebraically identical to fit_rt on X[ne-W:ne] (centred ridge, penalty alpha*n, intercept unpenalised)."""
    X, yo, yc = S["X"], S["yo"], S["yc"]
    cfgs = [dict(W=W, alpha=al, R=R) for W in Ws for al in alphas for R in Rs if R <= W]
    M = len(cfgs); Wmax = max(Ws); RB = 1
    while RB <= Wmax: RB *= 2
    n0 = B - Wmax
    Phi = np.hstack([np.ones((B + T, 1)), X, quad(X)]); p = Phi.shape[1]
    ends = sorted(set([0] + [en for R in Rs for en in range(R, T, R)]))
    need = set(B + e for e in ends)
    ringG = np.zeros((RB, p, p)); ringb = np.zeros((RB, p))
    Gc = np.zeros((p, p)); bc = np.zeros(p)
    models = {}
    al = np.asarray(alphas, float)
    def fit_at(ne):
        for W in Ws:
            i1, i0 = ne % RB, (ne - W) % RB
            Sg = ringG[i1] - ringG[i0]; sb = ringb[i1] - ringb[i0]
            nn = Sg[0, 0]; s1 = Sg[0, 1:]; mu_ = s1 / nn; ym = sb[0] / nn
            A0 = Sg[1:, 1:] - np.outer(s1, s1) / nn; rhs = sb[1:] - s1 * ym
            A = A0[None] + (al * nn)[:, None, None] * np.eye(p - 1)[None]
            beta = np.linalg.solve(A, np.broadcast_to(rhs, (len(al), p - 1))[..., None])[..., 0]
            Qh = coef_to_Q(beta[:, d:]); ev, evec = np.linalg.eigh(Qh)
            Xw = X[ne - W:ne]; yw = yo[ne - W:ne]
            for j, a_ in enumerate(alphas):
                o = np.argsort(-np.abs(ev[j]))[:rank]; Uk = evec[j][:, o].T
                Gm = np.hstack([Xw, (Xw @ Uk.T) ** 2]); b2, c2 = ridge_fit(Gm, yw, a_)
                models[(ne, W, a_)] = dict(c=c2, v=b2[:d], U=Uk, b=b2[d:])
    # advance prefix sums sample by sample; ring slot n holds sums over samples [n0, n)
    for n in range(n0, B + T):
        ringG[n % RB] = Gc; ringb[n % RB] = bc
        if n in need: fit_at(n)
        ph = Phi[n]; Gc += np.outer(ph, ph); bc += ph * yo[n]
    E2 = np.empty((M, T)); Eo = np.zeros(M); div = np.zeros(M, bool)
    ae = CFG["angle_every"]; ang = np.full((M, T // ae), np.nan)
    for i, cf in enumerate(cfgs):
        W, a_, R = cf["W"], cf["alpha"], cf["R"]
        for st in range(0, T, R):
            m = models[(B + st, W, a_)]
            en = min(st + R, T); idx = slice(B + st, B + en)
            yh = pred_model(m, X[idx])
            if bad(yh).any(): div[i] = True
            E2[i, st:en] = (yh - yc[idx]) ** 2; Eo[i] += np.sum((yo[idx] - yh) ** 2)
            for tc in range(((st + ae - 1) // ae) * ae, en, ae):
                ang[i, tc // ae] = max_angle_deg(m["U"].T, S["U_all"][B + tc])
    return E2, Eo / T, ang, div, cfgs

# ---------------------------------------------------------------- one task
def task_tag(scen, rank, seed, noise): return f"{scen}_r{rank}_s{seed}_n{noise:.2f}"

def run_task(args):
    scen, rank, seed, noise, outdir, smoke = args[:6]
    tag = task_tag(scen, rank, seed, noise)
    fn = os.path.join(outdir, f"task_{tag}.json")
    if os.path.exists(fn): return fn, 0.0
    t0 = time.time(); S = make_stream(scen, rank, seed, noise)
    X, yo = S["X"], S["yo"]; G = CFG["grids"]
    mus = G["nlms_mu"]; lams = G["rls_lambda"]; Ws = G["window_W"]; als = G["window_alpha"]; Rs = G["window_R"]
    fqm = G["fq_mu"]; Pg = G["tworate_P"]; mua = G["tworate_mu_a"]; muw = G["tworate_mu_w"]; Pacc = G["tworate_acc_P"]; fmu = G["frozen_mu_a"]
    if smoke: mus = mus[::3]; lams = lams[::3]; Ws = Ws[::2]; als = als[1:2]; Rs = Rs[::2]; fqm = fqm[::3]; Pg = Pg[::2]; mua = mua[::2]; muw = muw[::2]; Pacc = Pacc[::2]; fmu = fmu[::2]
    m0, al0, al02 = burnin_select(X[:B], yo[:B], rank)
    m0b, _, _ = burnin_select(X[:B], yo[:B], 2 * rank)
    out = dict(scenario=scen, rank=rank, seed=seed, noise=noise, burnin_alpha=al0, burnin_alpha_refit=al02,
               burnin_nrmse_clean=float(np.sqrt(np.mean((pred_model(m0, X[:B]) - S["yc"][:B]) ** 2))), methods={}, timing={})
    curves, angles = {}, {}
    def put(name, cfgs, E2, Eo, ang, div):
        lst = []
        for i, cf in enumerate(cfgs):
            r, cv = summarize(E2[i], Eo[i], None if ang is None else ang[i], div[i], scen)
            r["cfg"] = cf; lst.append(r); curves[f"{name}|{i}"] = cv
            if ang is not None: angles[f"{name}|{i}"] = ang[i].astype(np.float32)
        out["methods"][name] = lst
    def tm(name, t_): out["timing"][name] = round(time.time() - t_, 3)
    tt = time.time(); put("static", [{}], *run_static(S, m0, rank)); tm("static", tt)
    tt = time.time(); put("squared_k1x", [{"mu": u} for u in mus], *run_squared(S, m0, mus, rank)); tm("squared_k1x", tt)
    tt = time.time(); put("squared_k2x", [{"mu": u} for u in mus], *run_squared(S, m0b, mus, rank)); tm("squared_k2x", tt)
    tt = time.time()
    c2 = [dict(P=P, mu_a=x, mu_w=y) for P in Pg for x in mua for y in muw]; cf0 = [dict(P=0, mu_a=x) for x in fmu]
    E2, Eo, ang, dv = run_tworate(S, m0, c2 + cf0, rank, accum=False)
    n2 = len(c2); put("tworate", c2, E2[:n2], Eo[:n2], ang[:n2], dv[:n2]); put("frozen", cf0, E2[n2:], Eo[n2:], ang[n2:], dv[n2:]); tm("tworate+frozen", tt)
    tt = time.time(); ca = [dict(P=P, mu_a=x, mu_w=y) for P in Pacc for x in mua for y in muw]
    put("tworate_acc", ca, *run_tworate(S, m0, ca, rank, accum=True)); tm("tworate_acc", tt)
    tt = time.time(); th0 = burnin_theta(X[:B], yo[:B], al0); put("fq_nlms", [{"mu": u} for u in fqm], *run_fq(S, th0, fqm, rank)); tm("fq_nlms", tt)
    tt = time.time(); h = relu_width(rank)
    P0, mlp_hold, mlp_lr = mlp_burnin(X[:B], yo[:B], h, seed=(seed * 1000003 + rank * 101 + SCEN[scen] * 7 + int(noise * 1000)) % (2 ** 31))
    out["relu_burnin"] = dict(h=h, holdout_rmse=mlp_hold, lr=mlp_lr)
    put("relu", [{"mu": u} for u in mus], *run_relu(S, P0, mus)); tm("relu", tt)
    tt = time.time(); rf, rt = run_rls(S, lams, rank, al0)
    put("rls_full", [{"lambda": l} for l in lams], *rf); put("rls_trunc", [{"lambda": l} for l in lams], *rt); tm("rls", tt)
    tt = time.time(); E2, Eo, ang, dv, cf = run_window_fast(S, Ws, als, Rs, rank); put("rt_win", cf, E2, Eo, ang, dv); tm("rt_win", tt)
    out["seconds"] = time.time() - t0
    np.savez_compressed(os.path.join(outdir, f"curves_{tag}.npz"), **{("E|" + k): v for k, v in curves.items()}, **{("A|" + k): v for k, v in angles.items()})
    json.dump(out, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    return fn, out["seconds"]

def run_task_accsum(args):
    """supplementary pass (added after the main sweep launched): accumulated W gradient applied as the block SUM (W += mu_w * G),
    i.e. same per-sample learning rate as P=1 but applied every P samples. Same streams / burn-in fit as the main task."""
    scen, rank, seed, noise, outdir, smoke = args[:6]
    tag = task_tag(scen, rank, seed, noise); fn = os.path.join(outdir, f"task_{tag}.json")
    if os.path.exists(fn): return fn, 0.0
    t0 = time.time(); S = make_stream(scen, rank, seed, noise); X, yo = S["X"], S["yo"]; G = CFG["grids_accsum"]
    m0, _, _ = burnin_select(X[:B], yo[:B], rank)
    ca = [dict(P=P, mu_a=x, mu_w=y) for P in G["P"] for x in G["mu_a"] for y in G["mu_w"]]
    E2, Eo, ang, dv = run_tworate(S, m0, ca, rank, accum=True, accsum=True)
    out = dict(scenario=scen, rank=rank, seed=seed, noise=noise, methods={}); curves = {}; angles = {}; lst = []
    for i, cf in enumerate(ca):
        r, cv = summarize(E2[i], Eo[i], ang[i], dv[i], scen); r["cfg"] = cf; lst.append(r)
        curves[f"tworate_accsum|{i}"] = cv; angles[f"tworate_accsum|{i}"] = ang[i].astype(np.float32)
    out["methods"]["tworate_accsum"] = lst; out["seconds"] = time.time() - t0
    np.savez_compressed(os.path.join(outdir, f"curves_{tag}.npz"), **{("E|" + k): v for k, v in curves.items()}, **{("A|" + k): v for k, v in angles.items()})
    json.dump(out, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    return fn, out["seconds"]

def cmd_sweep(a):
    import concurrent.futures as cf, multiprocessing as mp
    seeds = CFG["tuning_seeds"] + CFG["eval_seeds"]; ranks = CFG["ranks"]; scens = CFG["scenarios"]; noises = CFG["noise_levels"]
    if a.smoke: seeds = [CFG["tuning_seeds"][0], CFG["eval_seeds"][0]]; ranks = [2, 8]; noises = [0.1]
    if a.only: scens = a.only.split(",")
    if a.seeds: seeds = [int(x) for x in a.seeds.split(",")]
    if a.ranks: ranks = [int(x) for x in a.ranks.split(",")]
    outdir = os.path.join(HERE, a.outdir); os.makedirs(outdir, exist_ok=True)
    tasks = [(sc, r, s, n, outdir, a.smoke) for s in seeds for r in ranks for sc in scens for n in noises]
    tasks.sort(key=lambda t: (t[2] not in CFG["tuning_seeds"], -t[1]))   # tuning seeds first, then rank 8 first
    todo = [t for t in tasks if not os.path.exists(os.path.join(outdir, f"task_{task_tag(*t[:4])}.json"))]
    print(f"{len(tasks)} tasks, {len(tasks)-len(todo)} already done, {len(todo)} to run, workers={a.workers or CFG['workers']}", flush=True)
    t0 = time.time(); done = 0; nerr = 0
    with cf.ProcessPoolExecutor(max_workers=a.workers or CFG["workers"], mp_context=mp.get_context("fork")) as ex:
        futs = {ex.submit(run_task_accsum if a.accsum else run_task, t): t for t in todo}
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
    s.add_argument("--workers", type=int, default=0); s.add_argument("--only", default=""); s.add_argument("--seeds", default=""); s.add_argument("--ranks", default=""); s.add_argument("--accsum", action="store_true")
    a = ap.parse_args(); {"sweep": cmd_sweep}[a.cmd](a)

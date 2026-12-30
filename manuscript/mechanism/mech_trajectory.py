#!/usr/bin/env python3
"""Supporting trajectory for the sign-change mechanism (manuscript v2, Sec. failure dynamics).
Re-runs ONE Exp05 evaluation stream (eigdrift, rank 4, label noise 0.1, eval seed 300) with the Exp05
code (stream generator + burn-in from oadapt5_base.py) and the Exp05 tuning-selected step sizes
(squared_k1x mu=0.3; dual_k1x mu_a=0.3, mu_w=0.1; results/selected_hparams.csv), logging
a_j, ||w_j||^2, effective strength a_j||w_j||^2, alignment with the flipping direction u_1,
the largest principal angle between the recovered top-r eigenspace and the true subspace, and the
per-sample coefficient step gamma_a/e.  Update equations are identical to run_squared / run_dual."""
import sys, json, numpy as np, os
sys.path.insert(0, "/workspace/snn_online_v5")
import oadapt5_base as OB
B, T, d = OB.B, OB.T, OB.d
SCEN, RANK, SEED, NOISE = "eigdrift", 4, 300, 0.1
OUT = os.path.dirname(os.path.abspath(__file__))
S = OB.make_stream(SCEN, RANK, SEED, NOISE)
X, yo, yc = S["X"], S["yo"], S["yc"]
m0, _, _ = OB.burnin_select(X[:B], yo[:B], RANK)
U0 = S["U_all"][B]; u1 = U0[:, 0]
eps = OB.CFG["nlms_eps"]

def run(kind, mu_a, mu_w):
    W = np.sqrt(np.abs(m0["b"]))[:, None] * m0["U"]
    a = np.sign(m0["b"]).astype(float); a[a == 0] = 1.0
    v = m0["v"].copy(); c = float(m0["c"])
    j1 = int(np.argmax(np.abs(W @ u1) / np.linalg.norm(W, axis=1)))  # unit tracking the flipping eigvec at t=0
    rec = []; e2 = np.empty(T); ga = np.empty(T)
    for t in range(T):
        n = B + t; x = X[n]
        p = W @ x; p2 = p * p
        yh = c + v @ x + (a * p2).sum()
        e2[t] = (yh - yc[n]) ** 2; e = yo[n] - yh
        xx = x @ x; s = 2 * a * p
        if kind == "sq":
            g = 1 + xx + (p2 * p2).sum() + (s * s).sum() * xx
            sa = mu_a * e / (g + eps); sw = sa; ga[t] = mu_a / (g + eps)
        else:
            gc = 1 + xx + (p2 * p2).sum(); gw = gc + (s * s).sum() * xx
            sa = mu_a * e / (gc + eps); sw = mu_w * e / (gw + eps); ga[t] = mu_a / (gc + eps)
        if t % 20 == 0:
            Qh = (W.T * a) @ W
            ev, evec = np.linalg.eigh(Qh); o = np.argsort(-np.abs(ev))[:RANK]
            ang = OB.max_angle_deg(evec[:, o], S["U_all"][n])
            Wn = W / np.linalg.norm(W, axis=1, keepdims=True); G = np.abs(Wn @ Wn.T); np.fill_diagonal(G, 0)
            rec.append(dict(t=t, lam1=float(S["lam_all"][n, 0]), a=float(a[j1]), w2=float(W[j1] @ W[j1]),
                            r=float(a[j1] * (W[j1] @ W[j1])), cos_u1=float(abs(W[j1] @ u1) / np.linalg.norm(W[j1])),
                            rayleigh_u1=float(u1 @ Qh @ u1), max_angle=ang, max_offdiag_cos=float(G.max())))
        W += sw * s[:, None] * x[None, :]
        c += sa; v += sa * x; a += sa * p2
    return dict(j1=j1, rec=rec, e2=e2, ga=ga)

R = {"sq": run("sq", 0.3, 0.3), "dual": run("dual", 0.3, 0.1)}
def blk(arr, t0, t1): return float(np.mean(arr[t0:t1]))
summ = {}
for k, Rk in R.items():
    rec = Rk["rec"]; ts = np.array([q["t"] for q in rec])
    def at(t): return rec[int(np.argmin(np.abs(ts - t)))]
    summ[k] = dict(unit=Rk["j1"],
        nrmse=dict(pre_3000_4000=np.sqrt(blk(Rk["e2"], 3000, 4000)), cross_4000_5000=np.sqrt(blk(Rk["e2"], 4000, 5000)),
                   late_12000_16000=np.sqrt(blk(Rk["e2"], 12000, 16000)), stream=np.sqrt(Rk["e2"].mean())),
        gamma_a=dict(pre_3000_4000=blk(Rk["ga"], 3000, 4000), cross_3500_4500=blk(Rk["ga"], 3500, 4500), late=blk(Rk["ga"], 12000, 16000)),
        snapshots={str(t): at(t) for t in (0, 3000, 3600, 4000, 4400, 5000, 6000, 8000, 16000)},
        max_offdiag_cos_max=max(q["max_offdiag_cos"] for q in rec))
json.dump(summ, open(os.path.join(OUT, "mech_summary.json"), "w"), indent=1, default=float)
import csv
with open(os.path.join(OUT, "mech_trajectory.csv"), "w", newline="") as f:
    w = csv.writer(f); keys = list(R["sq"]["rec"][0].keys())
    w.writerow(["method"] + keys)
    for k in R:
        for q in R[k]["rec"]: w.writerow([k] + [q[kk] for kk in keys])

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(12, 3.4))
col = {"sq": "tab:red", "dual": "tab:brown"}; lab = {"sq": "joint (squared_k1x)", "dual": "dual (dual_k1x)"}
for k in R:
    rec = R[k]["rec"]; t = np.array([q["t"] for q in rec])
    ax[0].plot(t, [q["r"] for q in rec], color=col[k], label=lab[k] + r": $a_j\|w_j\|^2$")
    ax[1].plot(t, [q["cos_u1"] for q in rec], color=col[k], label=lab[k] + r": $|\cos(w_j,u_1)|$")
    ax[1].plot(t, [q["max_angle"] / 90 for q in rec], color=col[k], ls=":", label=lab[k] + ": max angle / 90°")
    g = R[k]["ga"]; gb = g[: (T // 200) * 200].reshape(-1, 200).mean(1)
    ax[2].semilogy(np.arange(len(gb)) * 200 + 100, gb, color=col[k], label=lab[k])
rec = R["sq"]["rec"]; t = np.array([q["t"] for q in rec])
ax[0].plot(t, [q["lam1"] for q in rec], "k--", lw=1, label=r"true $\lambda_1(t)$")
for a_ in ax: a_.axvline(4000, color="grey", lw=0.6)
ax[0].set_title("(a) effective strength of flipping unit"); ax[1].set_title("(b) alignment"); ax[2].set_title(r"(c) coefficient step $\mu_a/g$")
for a_ in ax: a_.set_xlabel("stream sample"); a_.legend(fontsize=6)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig9_sign_change_mechanism.png"), dpi=200)
print(json.dumps(summ, indent=1, default=float)[:6000])

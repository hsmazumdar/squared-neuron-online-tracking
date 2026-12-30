#!/usr/bin/env python3
"""Analysis for the squared-input neuron experiment: CSVs, bootstrap comparisons, plots."""
import json, glob, os, sys, math
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json")))
RAW = sys.argv[1] if len(sys.argv) > 1 else "results/raw"
OUT = sys.argv[2] if len(sys.argv) > 2 else "results"
RAW = os.path.join(HERE, RAW); OUT = os.path.join(HERE, OUT); PLOTS = os.path.join(OUT, "plots")
os.makedirs(PLOTS, exist_ok=True)
B = CFG["bootstrap_resamples"]; MARGIN = CFG["practical_tie_margin_nrmse"]
rng = np.random.default_rng(CFG["bootstrap_seed"])
METHODS = ["linear", "fullquad", "ranktrunc", "squared", "relu"]
LABEL = {"linear": "linear ridge", "fullquad": "full quadratic ridge", "ranktrunc": "rank-truncated quad ridge",
         "squared": "squared-input net", "relu": "ReLU MLP"}
COL = {"linear": "grey", "fullquad": "black", "ranktrunc": "tab:blue", "squared": "tab:red", "relu": "tab:green"}

rows, cands, secs = [], [], []
for f in sorted(glob.glob(os.path.join(RAW, "task_*.json"))):
    D = json.load(open(f)); rows += D["rows"]; cands += D["candidates"]; secs.append(D["seconds"])
df = pd.DataFrame(rows); cd = pd.DataFrame(cands)
df["total_ops"] = df.mults + df.adds + df.squarings + df.relu_cmp
df["sel_val"] = np.where(df.noise > 0, df.val_nrmse_noisecorr, df.val_nrmse)
df.sort_values(["noise", "rank", "method", "size", "seed"]).to_csv(os.path.join(OUT, "per_seed.csv"), index=False)
cd.to_csv(os.path.join(OUT, "neural_candidates_all.csv"), index=False)

def boot_mean(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) == 0: return (np.nan, np.nan, np.nan)
    idx = rng.integers(0, len(x), (B, len(x)))
    m = x[idx].mean(1)
    return float(x.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))

# ---------------------------------------------------------------- summary
S = []
for (nz, r, m, k), g in df.groupby(["noise", "rank", "method", "size"]):
    te = boot_mean(g.test_nrmse); sh = boot_mean(g.shift_nrmse)
    S.append(dict(noise=nz, rank=r, method=m, size=k, params=int(g.params.iloc[0]), mults=int(g.mults.iloc[0]), adds=int(g.adds.iloc[0]),
                  squarings=int(g.squarings.iloc[0]), relu_cmp=int(g.relu_cmp.iloc[0]), total_ops=int(g.total_ops.iloc[0]),
                  n_runs=len(g), n_failed=int((g.status != "ok").sum()), sel_val_mean=g.sel_val.mean(),
                  test_nrmse_mean=te[0], test_ci_lo=te[1], test_ci_hi=te[2], test_nrmse_median=g.test_nrmse.median(), test_nrmse_max=g.test_nrmse.max(),
                  shift_nrmse_mean=sh[0], shift_ci_lo=sh[1], shift_ci_hi=sh[2],
                  search_budget=g.search_budget.iloc[0] if "search_budget" in g else np.nan))
S = pd.DataFrame(S); S.to_csv(os.path.join(OUT, "summary.csv"), index=False)

# ---------------------------------------------------------------- smallest model reaching each target (validation-chosen)
Tt = []
for (nz, r, m), g in S.groupby(["noise", "rank", "method"]):
    g = g.sort_values("params")
    for tgt in CFG["nrmse_targets"]:
        ok = g[g.sel_val_mean <= tgt]
        if len(ok) == 0:
            b = g.loc[g.test_nrmse_mean.idxmin()]
            Tt.append(dict(noise=nz, rank=r, method=m, target=tgt, reached="UNREACHABLE", size=np.nan, params=np.nan, mults=np.nan, adds=np.nan,
                           squarings=np.nan, relu_cmp=np.nan, total_ops=np.nan, test_nrmse_mean=np.nan, test_ci_lo=np.nan, test_ci_hi=np.nan,
                           frac_seeds_test_le_target=np.nan, best_test_nrmse_any_size=b.test_nrmse_mean, best_size=b["size"]))
            continue
        s = ok.iloc[0]
        gs = df[(df.noise == nz) & (df["rank"] == r) & (df.method == m) & (df["size"] == s["size"])]
        Tt.append(dict(noise=nz, rank=r, method=m, target=tgt, reached="yes", size=s["size"], params=s.params, mults=s.mults, adds=s.adds,
                       squarings=s.squarings, relu_cmp=s.relu_cmp, total_ops=s.total_ops, test_nrmse_mean=s.test_nrmse_mean,
                       test_ci_lo=s.test_ci_lo, test_ci_hi=s.test_ci_hi, frac_seeds_test_le_target=float((gs.test_nrmse <= tgt).mean()),
                       best_test_nrmse_any_size=g.test_nrmse_mean.min(), best_size=g.loc[g.test_nrmse_mean.idxmin(), "size"]))
Tt = pd.DataFrame(Tt); Tt.to_csv(os.path.join(OUT, "targets_smallest_model.csv"), index=False)

# ---------------------------------------------------------------- paired comparisons
def paired(mA, sA, mB, sB, tag):
    P = []
    for nz in sorted(df.noise.unique()):
        for r in sorted(df["rank"].unique()):
            a = df[(df.noise == nz) & (df["rank"] == r) & (df.method == mA) & (df["size"] == sA)].set_index("seed")
            b = df[(df.noise == nz) & (df["rank"] == r) & (df.method == mB) & (df["size"] == sB)].set_index("seed")
            common = a.index.intersection(b.index)
            if len(common) == 0: continue
            for metric in ("test_nrmse", "shift_nrmse"):
                dlt = (a.loc[common, metric] - b.loc[common, metric]).values
                mu, lo, hi = boot_mean(dlt)
                if hi < 0 and abs(mu) >= MARGIN: verdict = f"{mA} better"
                elif lo > 0 and abs(mu) >= MARGIN: verdict = f"{mB} better"
                elif hi < 0 or lo > 0: verdict = "statistically different but within tie margin"
                else: verdict = "tie (CI includes 0)"
                P.append(dict(comparison=tag, noise=nz, rank=r, metric=metric, A=f"{mA}{sA}", B=f"{mB}{sB}",
                              params_A=int(a.params.iloc[0]), params_B=int(b.params.iloc[0]),
                              ops_A=int(a.total_ops.iloc[0]) if "total_ops" in a else None, n_pairs=len(common),
                              mean_A=float(a.loc[common, metric].mean()), mean_B=float(b.loc[common, metric].mean()),
                              mean_diff_A_minus_B=mu, ci_lo=lo, ci_hi=hi, n_A_better=int((dlt < 0).sum()), verdict=verdict))
    return P
PP = []
for k in CFG["sq_widths"]:
    PP += paired("squared", k, "ranktrunc", k, f"squared_k{k}_vs_ranktrunc_k{k}")
RELU_MATCH = {1: 2, 2: 3, 4: 5, 8: 8, 16: 16}
for k, h in RELU_MATCH.items():
    PP += paired("squared", k, "relu", h, f"squared_k{k}_vs_relu_h{h}")
for k in CFG["sq_widths"]:
    PP += paired("squared", k, "relu", max(CFG["relu_widths"]), f"squared_k{k}_vs_relu_h{max(CFG['relu_widths'])}")
PP += paired("squared", 8, "fullquad", 0, "squared_k8_vs_fullquad (both 153 params)")
PP = pd.DataFrame(PP); PP.to_csv(os.path.join(OUT, "paired_comparisons.csv"), index=False)

# ---------------------------------------------------------------- subspace recovery (noiseless)
sub = df[(df.noise == 0) & df.method.isin(["squared", "ranktrunc", "fullquad"])]
cols = [c for c in ["true_subspace_captured_by_span_w", "max_principal_angle_deg", "rel_Q_frobenius_error"] if c in sub]
SB = sub.groupby(["rank", "method", "size"])[cols].agg(["mean", "max"]).reset_index()
SB.columns = ["_".join([c for c in col if c]) for col in SB.columns]
SB.to_csv(os.path.join(OUT, "subspace_recovery_noiseless.csv"), index=False)

# ---------------------------------------------------------------- failures and runtime
fails = df[df.status != "ok"]
fails.to_csv(os.path.join(OUT, "failed_fits.csv"), index=False)
nonfin = cd[cd.ever_nonfinite] if len(cd) else cd

# ---------------------------------------------------------------- decision logic
dec = {}
srt = PP[(PP.comparison.str.startswith("squared_k")) & (PP.comparison.str.contains("ranktrunc"))]
dec["sq_vs_ranktrunc_verdict_counts"] = srt.groupby(["noise", "metric"]).verdict.value_counts().unstack(fill_value=0).reset_index().to_dict("records")
srl = PP[PP.comparison.isin([f"squared_k{k}_vs_relu_h{h}" for k, h in RELU_MATCH.items()])]
dec["sq_vs_relu_matched_params_verdict_counts"] = srl.groupby(["noise", "metric"]).verdict.value_counts().unstack(fill_value=0).reset_index().to_dict("records")
# matched-error: fewest params reaching target per rank
ME = []
for (nz, r, tgt), g in Tt[Tt.reached == "yes"].groupby(["noise", "rank", "target"]):
    g = g.sort_values(["params", "total_ops"])
    d = dict(noise=nz, rank=r, target=tgt, fewest_params_method=g.iloc[0].method, fewest_params=g.iloc[0].params)
    for m in METHODS:
        gm = g[g.method == m]
        d[f"{m}_params"] = gm.params.iloc[0] if len(gm) else "UNREACHABLE"
        d[f"{m}_total_ops"] = gm.total_ops.iloc[0] if len(gm) else "UNREACHABLE"
    ME.append(d)
ME = pd.DataFrame(ME); ME.to_csv(os.path.join(OUT, "matched_error_comparison.csv"), index=False)
json.dump(dec, open(os.path.join(OUT, "decision_inputs.json"), "w"), indent=1, default=str)

# ---------------------------------------------------------------- plots
def nrmse_plot(metric, fname, title):
    noises = sorted(S.noise.unique()); ranks = sorted(S["rank"].unique())
    fig, axs = plt.subplots(len(noises), len(ranks), figsize=(4 * len(ranks), 3.6 * len(noises)), squeeze=False, sharey=True)
    for i, nz in enumerate(noises):
        for j, r in enumerate(ranks):
            ax = axs[i, j]
            for m in METHODS:
                g = S[(S.noise == nz) & (S["rank"] == r) & (S.method == m)].sort_values("params")
                if not len(g): continue
                y = g[f"{metric}_mean"].clip(lower=1e-4); lo = g[f"{metric.split('_')[0]}_ci_lo"].clip(lower=1e-4); hi = g[f"{metric.split('_')[0]}_ci_hi"].clip(lower=1e-4)
                ax.errorbar(g.params, y, yerr=[y - lo, hi - y], marker="o", ms=4, lw=1.2, capsize=2, color=COL[m], label=LABEL[m],
                            ls="-" if len(g) > 1 else "none")
            for t in CFG["nrmse_targets"]: ax.axhline(t, color="k", ls=":", lw=0.7)
            ax.set_xscale("log"); ax.set_yscale("log"); ax.set_title(f"true rank {r}, label noise {nz}")
            ax.set_xlabel("deployed parameters"); ax.grid(alpha=0.3, which="both")
            if j == 0: ax.set_ylabel(f"{metric.split('_')[0]} nRMSE (mean, 95% CI)")
    axs[0, 0].legend(fontsize=7, loc="lower left")
    fig.suptitle(title + " (values below 1e-4 drawn at 1e-4)", fontsize=9); fig.tight_layout(); fig.savefig(os.path.join(PLOTS, fname), dpi=130); plt.close(fig)
nrmse_plot("test_nrmse", "nrmse_vs_params_test.png", "Test nRMSE (clean targets, Gaussian inputs) vs deployed parameters; dotted lines = 0.05/0.10/0.20 targets")
nrmse_plot("shift_nrmse", "nrmse_vs_params_shifted.png", "Shifted test (bounded uniform inputs, same per-feature variance) nRMSE vs deployed parameters")

# ops plot (noiseless)
ranks = sorted(S["rank"].unique())
fig, axs = plt.subplots(1, len(ranks), figsize=(4 * len(ranks), 3.6), sharey=True)
for j, r in enumerate(ranks):
    for m in METHODS:
        g = S[(S.noise == 0) & (S["rank"] == r) & (S.method == m)].sort_values("total_ops")
        axs[j].plot(g.total_ops, g.test_nrmse_mean.clip(lower=1e-4), marker="o", ms=4, color=COL[m], label=LABEL[m], ls="-" if len(g) > 1 else "none")
    for t in CFG["nrmse_targets"]: axs[j].axhline(t, color="k", ls=":", lw=0.7)
    axs[j].set_xscale("log"); axs[j].set_yscale("log"); axs[j].set_title(f"true rank {r}, noiseless"); axs[j].set_xlabel("estimated ops/sample (add+mul+sq+relu)")
    axs[j].grid(alpha=0.3, which="both")
axs[0].set_ylabel("test nRMSE (mean)"); axs[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "nrmse_vs_ops_noiseless.png"), dpi=130); plt.close(fig)

# paired diff plot squared - ranktrunc
fig, axs = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for i, nz in enumerate(sorted(df.noise.unique())):
    ax = axs[i]
    for jr, r in enumerate(ranks):
        g = srt[(srt.noise == nz) & (srt["rank"] == r) & (srt.metric == "test_nrmse")].copy()
        g["k"] = g.A.str.replace("squared", "").astype(int); g = g.sort_values("k")
        x = np.log2(g.k) + (jr - 2) * 0.07
        ax.errorbar(x, g.mean_diff_A_minus_B, yerr=[g.mean_diff_A_minus_B - g.ci_lo, g.ci_hi - g.mean_diff_A_minus_B], marker="o", capsize=2, label=f"rank {r}")
    ax.axhline(0, color="k", lw=0.8); ax.axhspan(-MARGIN, MARGIN, color="grey", alpha=0.15)
    ax.set_xticks(np.log2(CFG["sq_widths"])); ax.set_xticklabels(CFG["sq_widths"]); ax.set_xlabel("width k (same deployed params for both)")
    ax.set_title(f"squared net minus rank-truncated ridge, label noise {nz}"); ax.grid(alpha=0.3)
axs[0].set_ylabel("paired test nRMSE difference (95% bootstrap CI)\n<0: squared better"); axs[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "paired_squared_minus_ranktrunc.png"), dpi=130); plt.close(fig)

# subspace plot
if "true_subspace_captured_by_span_w" in sub:
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    for r in ranks:
        for m, ls in (("squared", "-"), ("ranktrunc", "--")):
            g = sub[(sub["rank"] == r) & (sub.method == m)].groupby("size").true_subspace_captured_by_span_w.mean()
            axs[0].plot(np.log2(g.index), g.values, ls=ls, marker="o", label=f"{m} rank {r}")
            g2 = sub[(sub["rank"] == r) & (sub.method == m) & (sub["size"] >= r)].groupby("size").max_principal_angle_deg.max()
            if len(g2): axs[1].plot(np.log2(g2.index), g2.values.clip(1e-6), ls=ls, marker="o", label=f"{m} rank {r}")
    axs[0].set_ylabel("fraction of true interaction subspace in span(w_j)"); axs[0].set_title("Subspace captured (noiseless, mean over seeds)")
    axs[1].set_yscale("log"); axs[1].set_ylabel("largest principal angle, degrees (max over seeds)"); axs[1].set_title("Top-r eigvecs of learned Q vs true (k >= r)")
    for ax in axs: ax.set_xticks(np.log2(CFG["sq_widths"])); ax.set_xticklabels(CFG["sq_widths"]); ax.set_xlabel("width k"); ax.grid(alpha=0.3)
    axs[0].legend(fontsize=6, ncol=2)
    fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "subspace_recovery.png"), dpi=130); plt.close(fig)

print("rows", len(df), "tasks", len(secs), "failed", len(fails), "nonfinite candidates", len(nonfin), "task cpu-seconds total", round(sum(secs)))

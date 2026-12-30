#!/usr/bin/env python3
"""Render auto-generated Markdown tables from the analysis CSVs (no hand-typed numbers)."""
import json, os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else "results")
CFG = json.load(open(os.path.join(HERE, "config.json")))
def f(x):
    if isinstance(x, (float, np.floating)):
        if not np.isfinite(x): return str(x)
        return str(int(x)) if float(x).is_integer() and abs(x) < 1e6 and x != 0 else ("%.3g" % x)
    return str(x)
def md(df):
    cols = list(df.columns); out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in df.astype(object).itertuples(index=False): out.append("| " + " | ".join(f(v) for v in r) + " |")
    return "\n".join(out)
L = []
I = json.load(open(os.path.join(HERE, "results", "identity_and_product.json")))
L.append("## A. Exact identity check (fixed weights w1=(1,1), w2=(1,-1), a=(+1/4,-1/4), v=0, c=0)\n")
L.append(md(pd.DataFrame([I["identity"]])))
lp = pd.DataFrame(I["learned"])
g = lp.groupby(["d", "k"]).agg(seeds=("seed", "count"), test_nrmse_mean=("test_nrmse", "mean"), test_nrmse_max=("test_nrmse", "max"),
                               shift_nrmse_max=("shift_nrmse", "max"), rel_Q_err_mean=("rel_Q_err", "mean"), rel_Q_err_max=("rel_Q_err", "max"),
                               nonfinite_candidates=("n_cand_nonfinite", "sum")).reset_index()
L.append("\n## B. Learned product fit (target x1*x2, trained from 2048 examples, 9 candidates/seed chosen on validation)\n")
L.append(md(g)); L.append("\n(d=16 means 14 distractor inputs; k=1 is a negative control: one squared unit cannot represent an indefinite product.)\n")
T = pd.read_csv(os.path.join(R, "targets_smallest_model.csv"))
for tgt in CFG["nrmse_targets"]:
    L.append(f"\n## C. Smallest validation-chosen model reaching test-error target nRMSE <= {tgt}\n")
    t = T[T.target == tgt].copy()
    t["model"] = t.apply(lambda r: "UNREACHABLE (best mean test %.3g at size %s)" % (r.best_test_nrmse_any_size, r.best_size) if r.reached != "yes" else
                         "size %d: %d params; ops mul %d / add %d / sq %d / relu %d; test %.3g [%.3g, %.3g]; seeds<=target %.2f" %
                         (r["size"], r.params, r.mults, r.adds, r.squarings, r.relu_cmp, r.test_nrmse_mean, r.test_ci_lo, r.test_ci_hi, r.frac_seeds_test_le_target), axis=1)
    L.append(md(t[["noise", "rank", "method", "model"]]))
P = pd.read_csv(os.path.join(R, "paired_comparisons.csv"))
for title, sel in (("D. Squared net vs rank-truncated quadratic ridge, same k (identical deployed params/ops)", P.comparison.str.contains("ranktrunc")),
                   ("E. Squared net vs ReLU MLP at nearest parameter count", P.comparison.str.contains("relu_h") & ~P.comparison.str.contains(f"relu_h{max(CFG['relu_widths'])}")),
                   (f"F. Squared net vs largest ReLU MLP (h={max(CFG['relu_widths'])})", P.comparison.str.contains(f"relu_h{max(CFG['relu_widths'])}")),
                   ("G. Squared k=8 vs full quadratic ridge (both 153 params)", P.comparison.str.contains("fullquad"))):
    L.append(f"\n## {title}\nPaired over seeds; diff = A - B in nRMSE (negative = A better); 95% bootstrap CI; tie margin {CFG['practical_tie_margin_nrmse']}.\n")
    p = P[sel][["noise", "rank", "metric", "A", "B", "params_A", "params_B", "mean_A", "mean_B", "mean_diff_A_minus_B", "ci_lo", "ci_hi", "n_A_better", "n_pairs", "verdict"]]
    L.append(md(p))
S = pd.read_csv(os.path.join(R, "subspace_recovery_noiseless.csv"))
L.append("\n## H. Interaction-subspace recovery on noiseless data\ncaptured = ||orth(span w)^T U_true||_F^2 / r (1 = true subspace inside span of learned directions); angle = largest principal angle between top-r eigvecs of learned Q and U_true (only k>=r); relQ = ||Q_hat-Q||_F/||Q||_F.\n")
L.append(md(S))
open(os.path.join(R, "report_tables.md"), "w").write("\n".join(L) + "\n")
print("wrote", os.path.join(R, "report_tables.md"))

#!/usr/bin/env python3
"""Build exp09 config.json from the exp08 config (generator / burn-in / cost settings unchanged)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
c = json.load(open(os.path.join(HERE, "..", "snn_online_v8", "config.json")))
for k in ("cells_k1x", "cells_k2x", "fix", "tuning_seeds", "methods", "tuning_rule"): c.pop(k, None)
c["experiment"] = ("exp09: PREREGISTERED frozen-configuration generalisation test. One configuration per method (per rank; "
                   "secondary: one across ranks) is chosen on POOLED development streams spanning all drift regimes, input types "
                   "and ranks, frozen, and evaluated on fresh streams. Synthetic robustness test (no real data).")
c["dev_seeds"] = [9100, 9101, 9102, 9103]
c["eval_seeds"] = list(range(9200, 9220))
c["smoke_seeds"] = [9009]
c["regimes"] = ["rotate_slow", "rotate_fast", "eigdrift", "mixed", "abrupt", "switching"]
c["input_types"] = ["iid", "corr", "ar1", "corr_ar1"]
c["inputs"] = {"corr_cond_range": [10, 30], "corr_rule": "per stream: Sigma = H diag(e) H^T, H Haar-random orthogonal, e geometric from 1 to kappa, kappa log-uniform in [10,30], scaled so tr(Sigma)=d; x = L z with L = H diag(sqrt(e))",
               "ar1_rho": 0.9, "ar1_rule": "z_t = rho z_{t-1} + sqrt(1-rho^2) eps_t, z_0 = eps_0, eps iid N(0,I) (stationary marginal N(0,I)); corr_ar1 applies the corr transform to the AR(1) z",
               "target_normalisation": "per sample, eigenvalues rescaled so Var(x^T Q x) = 2 tr((Q Sigma)^2) = 1 under the stream's marginal input covariance (identity for iid/ar1)"}
c["switching"] = {"segment_len": 4000, "segment_types": ["rot_fast", "rot_slow", "signflip", "jump"],
                  "rule": "4 unannounced segments of 4000 stream samples in a per-seed random order; each segment continues from the previous end state. rot_fast/rot_slow: rotation 20/5 deg per 1000 samples with a fresh random generator; signflip: U fixed, lambda_1 -> -lambda_1 via cos over the segment; jump: fresh random U, lambda at the segment start, then static. Burn-in static at U0, lambda0."}
c["ranks"] = [2, 4, 8]
c["noise_levels"] = [0.1]
g = c["grids"]
g["lin_mu"] = [0.003, 0.01, 0.03, 0.1, 0.3, 0.6, 1, 1.5, 1.9]
g["grid_notes"] = "dual and shared_sep: exp08 80-pair grid (mu_a primary+extension x mu_w); sq, fq, rls as exp08; lin_nlms new."
c["selection"] = {
  "primary_frozen": "per (method, rank): over all configs with no divergence on ANY dev stream of that rank (6 regimes x 4 input types x 4 dev seeds = 96 streams), choose the config minimising the mean over those streams of sqrt(prequential observed-label MSE); ties -> lower grid index. If every config diverges somewhere: fewest diverged streams, then the objective over non-diverged streams.",
  "secondary_frozen": "per method: same rule pooled over all 288 dev streams (all ranks) - one config across ranks.",
  "oracle": "per (method, regime, input type, rank) cell: exp08 rule - lowest mean prequential observed MSE over that cell's 4 dev seeds, configs diverging on any of them excluded.",
  "eval_divergence_score": "a diverged evaluation run is scored nRMSE = 1.0 (no better than predicting the mean); divergence counts reported; sensitivity analysis drops such pairs."}
c["workers"] = 7
json.dump(c, open(os.path.join(HERE, "config.json"), "w"), indent=1)
print("config.json written")

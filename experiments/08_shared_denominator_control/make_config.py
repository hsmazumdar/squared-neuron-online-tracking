import json
c = json.load(open('../snn_online_v6/config.json'))
c['experiment'] = "exp08: PREREGISTERED shared-denominator control (shared_sep): separate step sizes mu_a, mu_w with ONE shared NLMS denominator vs dual-normalised squared NLMS (dual) vs original squared NLMS (sq)"
c['noise_levels'] = [0.1]
c['eval_seeds'] = list(range(800, 824))
c['tuning_seeds'] = [3000, 3001, 3002, 4000, 4001, 4002]
c['smoke_seeds'] = [9008]
c['workers'] = 7
c['cells_k1x'] = {"scenarios": ["rotate_slow", "rotate_fast", "eigdrift"], "ranks": [2, 4, 8]}
c['cells_k2x'] = {"scenarios": ["eigdrift", "mixed"], "ranks": [4, 8]}
c['grids'] = {
  "step_mu_a_primary": [0.003, 0.01, 0.03, 0.1, 0.3, 0.6, 1.0],
  "step_mu_a_extension": [1.5, 1.9, 2.5],
  "step_mu_w": [0.03, 0.1, 0.3, 0.6, 1, 1.5, 1.9, 2.5],
  "sq_mu": [0.003, 0.01, 0.03, 0.1, 0.3, 0.6, 1, 1.5, 1.9, 2.5],
  "fq_mu": [0.01, 0.03, 0.1, 0.3, 0.6, 1, 1.5, 1.9],
  "rls_lambda": [0.96, 0.97, 0.98, 0.99, 0.995, 0.998, 0.999],
  "grid_notes": "dual and shared_sep share the IDENTICAL step grid: primary = exp06 dual grid mu_a {0.003..1.0} x mu_w {0.03..2.5} (56 pairs); preregistered sensitivity grid adds mu_a {1.5,1.9,2.5} (80 pairs) for BOTH models, because shared_sep divides the a-step by the larger joint denominator and may want larger mu_a. sq grid = union of the two step axes (10 values; superset of exp05/06 sq grid)."
}
c['methods'] = {
  "sq_k1x": "original squared NLMS, k=r: all of c,v,a,W step mu*e/(eps+G), G = 1+||x||^2+sum_j p_j^4+||x||^2 sum_j s_j^2, p_j=w_j.x, s_j=2 a_j p_j (exp03-06 run_squared, unchanged)",
  "shared_k1x": "CONTROL shared_sep, k=r: c,v,a step mu_a*e/(eps+G); W step mu_w*e/(eps+G); SAME G as sq (one shared denominator, two step sizes). mu_a=mu_w reproduces sq exactly",
  "dual_k1x": "dual-normalised squared NLMS, k=r: c,v,a step mu_a*e/(eps+G_a), G_a = 1+||x||^2+sum_j p_j^4; W step mu_w*e/(eps+G), G = G_a + ||x||^2 sum_j s_j^2 (exp05/06 run_dual, unchanged)",
  "sq_k2x": "sq with k=2r (warm start: burn-in rank-truncated fit with 2r components)",
  "shared_k2x": "shared_sep with k=2r (same warm start)",
  "dual_k2x": "dual with k=2r (same warm start)",
  "fq_nlms": "reference: full-quadratic NLMS (153 features), exp05/06 unchanged",
  "rls_trunc": "reference: full-quadratic RLS + rank-r truncation every 10 samples, exp05/06 unchanged",
}
c['tuning_rule'] = "per (scenario, rank, method[, grid]): config with lowest mean prequential MSE against OBSERVED labels over the 6 tuning seeds; configs that diverge on any tuning seed excluded. Eval seeds 800-823 never used for selection."
for k in ('fix',): pass
json.dump(c, open('config.json', 'w'), indent=1)
print('ok')

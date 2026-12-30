import json
c=json.load(open('/workspace/snn_online_v5/config.json'))
c['experiment']="exp06: PREREGISTERED fresh-seed confirmation of dual-normalised squared NLMS with k=2r (dual_k2x) and of the stalled-unit re-seeding fix on the full dual-norm step-size grid (fix_k1x, fix_k2x)"
c['eval_seeds']=list(range(400,412)); c['tuning_seeds']=[4000,4001,4002]; c['smoke_seeds']=[4000,9002]
c['workers']=6
c['methods']={
 "static":"burn-in rank-truncated ridge (k=rank), never updated (exp04/05)",
 "squared_k1x":"original squared NLMS k=r, joint normaliser (exp03-05 unchanged; reference)",
 "dual_k1x":c['methods']['dual_k1x'],
 "dual_k2x":c['methods']['dual_k2x'],
 "fix_k1x":"dual_k1x + stalled-unit re-seeding from the streaming residual Oja tracker (exp05 fix_resid, unchanged rule; cfg.fix); step-size grid = full dual grid",
 "fix_k2x":"dual_k2x (k=2r, warm start burn-in k=2r fit) + the same stalled-unit re-seeding rule over its 2r units; step-size grid = full dual grid",
 "fq_nlms":c['methods']['fq_nlms'],
 "rls_trunc":c['methods']['rls_trunc'],
 "rls_full":c['methods']['rls_full'],
 "rt_win":"best sliding-window rank-truncated ridge over W x alpha x R (prefix-sum statistics, exp04/05), R grid now includes 5",
}
g=c['grids']
g['dual_mu_a']=[0.003,0.01,0.03,0.1,0.3,0.6,1.0]
g['dual_mu_w']=[0.03,0.1,0.3,0.6,1,1.5,1.9,2.5]
g['window_alpha']=[1e-5,1e-4,1e-3,1e-2]
g['window_R']=[5,10,25,50,100,250]
for k in ['frozen_mu_a','fix_mu_a','fix_mu_w','fix_tau','fix_Ts','fix_eta']: g.pop(k,None)
g['fix_step_grid']="identical to dual_mu_a x dual_mu_w (56 step-size pairs)"
g['fix_tau']=[0.02,0.05]; g['fix_Ts']=[125,250]; g['fix_eta']=[0.005,0.02]
g['grid_notes']="exp06 grids decided from exp05 results only (exp05 eval seeds 300-311 never reused): dual grids extended one notch at both edges (mu_a 0.003 and 1.0; mu_w 0.03 and 2.5) because exp05 selected mu_a=0.01/0.6 and mu_w=0.1/1.9 edges; fix step grid = the same 56 pairs (exp05's fix grid omitted 0.01 and 0.6); fix tau/Ts/eta: exp05 selected the lower edges (0.05/250/0.02) in most cells, so each grid is moved one notch down and keeps the exp05 mode {0.02,0.05}x{125,250}x{0.005,0.02}; window alpha extended to 1e-5 and 1e-2 (exp05 selected both edges), R extended to 5 (exp05 selected R=10, the lower edge)."
c['tuning_rule']="per (scenario, rank, noise, method): config with lowest mean prequential MSE against OBSERVED labels over tuning seeds 4000-4002; diverged configs excluded. Evaluation seeds 400-411 are never used for selection."
json.dump(c,open('/workspace/snn_online_v6/config.json','w'),indent=1)
print(len(g['dual_mu_a'])*len(g['dual_mu_w']))

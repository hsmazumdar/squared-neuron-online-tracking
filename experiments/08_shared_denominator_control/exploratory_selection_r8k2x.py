import json,glob,numpy as np
D={}
for f in glob.glob('/workspace/snn_online_v8/results/raw/task_eigdrift_r8_*.json'):
    t=json.load(open(f)); D[t['seed']]=t
tune=[3000,3001,3002,4000,4001,4002]; ev=list(range(800,824))
for meth in ['dual_k2x','shared_k2x','dual_k1x','shared_k1x']:
    L=D[3000]['methods'][meth]
    rows=[]
    for i,c in enumerate(L):
        tm=[D[s]['methods'][meth][i]['obs_mse'] for s in tune]
        en=[D[s]['methods'][meth][i]['avg_nrmse'] for s in ev]
        if None in tm or None in en: continue
        rows.append((np.mean(tm),np.mean(en),c['cfg']['mu_a'],c['cfg']['mu_w'], np.mean([D[s]['methods'][meth][i]['obs_mse'] for s in tune[:3]]), np.mean([D[s]['methods'][meth][i]['obs_mse'] for s in tune[3:]])))
    rows.sort()
    print(meth,'top5 by tuning (tuneMSE, evalnRMSE, mu_a, mu_w, tune300x, tune400x):')
    for r in rows[:5]: print('  %.5f %.4f %s %s %.5f %.5f'%r)
    b=min(rows,key=lambda r:r[1]); print('  oracle-on-eval: %.5f %.4f %s %s'%b[:4])
# per-seed dual_k2x selected
i=[j for j,c in enumerate(D[3000]['methods']['dual_k2x']) if c['cfg']=={'mode':'dual','mu_a':0.6,'mu_w':0.03}][0]
print('dual_k2x (0.6,0.03) eval per seed', np.round([D[s]['methods']['dual_k2x'][i]['avg_nrmse'] for s in ev],3))

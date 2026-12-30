import sys, time, numpy as np
sys.path.insert(0, '/workspace/snn_online_v8')
import oadapt8 as O8, oadapt8_base as OB
sys.path.insert(0, '/workspace/snn_online_v5')
import importlib.util
spec = importlib.util.spec_from_file_location('o5', '/workspace/snn_online_v5/oadapt5.py')
# exp05 module reads its own config via its base; same generator params -> just compare formulas
o5 = importlib.util.module_from_spec(spec); spec.loader.exec_module(o5)
S = OB.make_stream('eigdrift', 4, 9008, 0.1); X, yo = S['X'], S['yo']; B = OB.B
m0 = OB.burnin_select(X[:B], yo[:B], 4)[0]
mus = [0.1, 0.6, 1.5]
E2s, *_ = OB.run_squared(S, m0, mus, 4)
fam = [dict(mode='shared', mu_a=u, mu_w=u) for u in mus] + [dict(mode='dual', mu_a=0.1, mu_w=1.5), dict(mode='dual', mu_a=0.6, mu_w=0.3)]
E2f, Eo, ang, dv, ra = O8.run_family(S, m0, fam, 4)
print('shared(mu,mu) vs sq max abs diff:', np.abs(E2f[:3]-E2s).max())
E2d, *_ = o5.run_dual(S, m0, [dict(mu_a=0.1, mu_w=1.5), dict(mu_a=0.6, mu_w=0.3)], 4)
print('dual vs exp05 run_dual max abs diff:', np.abs(E2f[3:]-E2d).max())
print('mean Ga/G', ra)
t=time.time(); O8.run_task(('eigdrift', 8, 9008, 0.1, '/tmp/exp08_bench', False)); print('full eigdrift r8 task s', time.time()-t)

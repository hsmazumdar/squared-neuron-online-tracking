import sys, numpy as np
sys.path.insert(0,'/workspace/papilio_squared_nlms/model')
import wordlength_study as WS, fxp_nlms as FX
S, m0, th0 = WS.stream_setup('rotate_fast', 200)
for algo in ['sq','dual','fq']:
  for WD in [32, 18]:
    cfg = FX.Cfg(WD); fi = WS.init_float(algo, m0, th0); iq = WS.init_q(cfg, fi)
    P, m = FX.build(algo, cfg); M = FX.Machine(P, cfg); FX.load_machine(M, algo, cfg, iq, 0.3, 0.3 if algo=='dual' else None)
    Dm = FX.Direct(algo, cfg, iq, 0.3, 0.3 if algo=='dual' else None)
    xq = cfg.q(S['X'][2000:2200]); yq = cfg.q(S['yo'][2000:2200]); bad=0
    for t in range(200):
      for i in range(16): M.R[i] = int(xq[t,i])
      M.R[16] = int(yq[t]); y1 = M.run(); y2 = Dm.step(xq[t], int(yq[t]))
      st = np.array(M.R[m['state'][0]:m['state'][1]]); 
      if y1 != y2 or not np.array_equal(st, Dm.state_vec()): bad += 1
    print(algo, WD, 'instr', len(P.ins), 'cycle_model', FX.cycle_model(P), 'mismatches', bad, 'nsat', M.nsat, Dm.nsat, 'yhat_last', cfg.f(y1), S['yc'][2199])

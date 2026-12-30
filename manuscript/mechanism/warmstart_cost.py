import sys; sys.path.insert(0,'/workspace/snn_online_v5')
import oadapt5_base as OB
p=OB.P_FULL-1; na=len(OB.CFG['burn_in_ridge_alphas'])
for k in (2,4,8):
    q=OB.d+k
    tot=OB.addc(OB.quad_feat_cost(2000), OB.ridge_build_cost(1500,p), OB.ridge_build_cost(2000,p), OB.scale(OB.chol_cost(p), na+1), OB.eigh_cost(),
        OB.scale(OB.ridge_build_cost(1500,q), na), OB.ridge_build_cost(2000,q), OB.scale(OB.chol_cost(q), na+1),
        OB.C(mults=2000*k*OB.d, adds=2000*k*(OB.d-1), squarings=2000*k))
    T=OB.total(tot); print(k, round(T), round(T/16000,1), round(T/254), round(T/86699,1))

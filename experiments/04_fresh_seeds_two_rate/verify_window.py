# checks prefix-sum window fit == direct fit_rt (exp03 recipe) on a few windows
import numpy as np, oadapt4 as O
S = O.make_stream("mixed", 4, 2000, 0.1)
X, yo = S["X"], S["yo"]; B = O.B
worst = 0.0
for ne in (B, B + 250, B + 5000):
    for W in (32, 128, 500):
        for al in (1e-3, 1e-1):
            m1 = O.fit_rt(X[ne-W:ne], yo[ne-W:ne], al, 4)
            Phi = np.hstack([np.ones((len(X),1)), X, O.quad(X)])
            Sg = Phi[ne-W:ne].T @ Phi[ne-W:ne]; sb = Phi[ne-W:ne].T @ yo[ne-W:ne]
            nn = Sg[0,0]; s1 = Sg[0,1:]; ym = sb[0]/nn
            A = Sg[1:,1:] - np.outer(s1,s1)/nn + al*nn*np.eye(152); beta = np.linalg.solve(A, sb[1:] - s1*ym)
            ev, evec = np.linalg.eigh(O.coef_to_Q(beta[O.d:])); o = np.argsort(-np.abs(ev))[:4]; Uk = evec[:, o].T
            Gm = np.hstack([X[ne-W:ne], (X[ne-W:ne] @ Uk.T)**2]); b2, c2 = O.ridge_fit(Gm, yo[ne-W:ne], al)
            m2 = dict(c=c2, v=b2[:O.d], U=Uk, b=b2[O.d:])
            Xt = X[ne:ne+200]; dlt = np.max(np.abs(O.pred_model(m1, Xt) - O.pred_model(m2, Xt)))
            worst = max(worst, dlt)
print("max |pred difference| direct fit_rt vs sufficient-statistics fit:", worst)

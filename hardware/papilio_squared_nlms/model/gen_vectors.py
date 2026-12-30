#!/usr/bin/env python3
"""Generate ROM images, initial register images and bit-exact test vectors for the RTL.
usage: gen_vectors.py WD NSAMP SCEN [SEED] [ALGOS]   (ALGOS comma list, default sq,dual,fq,shared_sep)
Folder/ROM tag: algo name, except shared_sep -> 'shared' (sim/<scen>_shared_wd24, prog_shared_wd24.mem).
shared_sep step sizes: results/shared_sep_selection_exp04.json (model/tune_shared_exp04.py).
Writes sim/<scen>_<algo>/{prog.mem,init.mem,vec.mem,params.vh} and rtl/mem/prog_<algo>_wd<WD>.mem.
Vectors come from the Machine interpreter and are cross-checked against the Direct model."""
import os, sys, json
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import fxp_nlms as FX
import wordlength_study as WS

def h32(v, WD): return f"{int(v) & 0xffffffff:08x}"

TAG = {"sq": "sq", "dual": "dual", "fq": "fq", "shared_sep": "shared"}
def shared_hp(scen):
    j = json.load(open(os.path.join(ROOT, "results", "shared_sep_selection_exp04.json")))
    return j["selection"][scen]["cfg"]

def main(WD, N, scen, seed=200, algos=("sq", "dual", "fq", "shared_sep")):
    cfg = FX.Cfg(WD); hp = WS.hparams()
    S, m0, th0 = WS.stream_setup(scen, seed); B = 2000
    xq = cfg.q(S["X"][B:B + N]); yq = cfg.q(S["yo"][B:B + N]); yc = S["yc"][B:B + N]
    os.makedirs(os.path.join(ROOT, "rtl", "mem"), exist_ok=True)
    summary = {}
    sp = os.path.join(ROOT, "sim", f"{scen}_wd{WD}_summary.json")
    if os.path.exists(sp): summary = json.load(open(sp))
    for algo in algos:
        h = shared_hp(scen) if algo == "shared_sep" else hp[(scen, algo)]
        mu = h["mu_a"] if algo in ("dual", "shared_sep") else h["mu"]; muw = h.get("mu_w")
        fi = WS.init_float(algo, m0, th0); iq = WS.init_q(cfg, fi)
        P, m = FX.build(algo, cfg); M = FX.Machine(P, cfg); FX.load_machine(M, algo, cfg, iq, mu, muw)
        Dm = FX.Direct(algo, cfg, iq, mu, muw)
        lo, hi = m["state"]; init = list(M.R)
        rows = []; yh = []
        for t in range(N):
            for i in range(16): M.R[i] = int(xq[t, i])
            M.R[16] = int(yq[t]); y1 = M.run(); y2 = Dm.step(xq[t], int(yq[t]))
            stv = M.R[lo:hi]
            assert y1 == y2 and np.array_equal(np.array(stv), Dm.state_vec()), f"interp/direct mismatch {algo} t={t}"
            rows.append([int(v) for v in xq[t]] + [int(yq[t]), y1] + stv); yh.append(y1)
        d = os.path.join(ROOT, "sim", f"{scen}_{TAG[algo]}_wd{WD}"); os.makedirs(d, exist_ok=True)
        prog = P.encode(); depth = 2048; assert len(prog) <= depth
        pad = prog + ["0000000000"] * (depth - len(prog))
        open(os.path.join(d, "prog.mem"), "w").write("\n".join(pad) + "\n")
        open(os.path.join(ROOT, "rtl", "mem", f"prog_{TAG[algo]}_wd{WD}.mem"), "w").write("\n".join(pad) + "\n")
        open(os.path.join(d, "init.mem"), "w").write("\n".join(h32(v, WD) for v in init[:512]) + "\n")
        open(os.path.join(d, "vec.mem"), "w").write("\n".join(h32(v, WD) for r in rows for v in r) + "\n")
        REC = 18 + (hi - lo); cyc = FX.cycle_model(P)
        open(os.path.join(d, "params.vh"), "w").write(
            f"`define WD {WD}\n`define F {cfg.F}\n`define FR {cfg.FR}\n`define NSAMP {N}\n`define REC {REC}\n"
            f"`define STLO {lo}\n`define NST {hi - lo}\n`define CYC {cyc}\n")
        # host-script copy of the same vectors (json, readable)
        json.dump(dict(algo=algo, scenario=scen, seed=seed, WD=WD, F=cfg.F, FR=cfg.FR, mu=mu, mu_w=muw,
                       init_regs={str(i): int(v) for i, v in enumerate(init[:512]) if v != 0},
                       x=xq.tolist(), y=yq.tolist(), yhat=yh, y_clean=yc.tolist(),
                       final_state=rows[-1][18:], state_lo=lo, cycles_model=cyc, n_instr=len(P.ins)),
                  open(os.path.join(d, "vectors.json"), "w"))
        nr = float(np.sqrt(np.mean((cfg.f(np.array(yh)) - yc) ** 2)))
        summary[algo] = dict(n_instr=len(P.ins), cycles_model=cyc, n_state=hi - lo, nrmse_vectors=nr, nsat=M.nsat)
        print(algo, summary[algo], flush=True)
    json.dump(summary, open(os.path.join(ROOT, "sim", f"{scen}_wd{WD}_summary.json"), "w"), indent=1)

if __name__ == "__main__":
    a = sys.argv[1:]; main(int(a[0]), int(a[1]), a[2], int(a[3]) if len(a) > 3 else 200,
                           tuple(a[4].split(",")) if len(a) > 4 else ("sq", "dual", "fq", "shared_sep"))

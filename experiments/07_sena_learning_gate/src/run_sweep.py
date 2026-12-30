"""run_sweep.py -- paired gate comparison. Resumable: one JSON per (task, seed).
usage: python src/run_sweep.py --config config.json [--smoke] [--workers 3]
"""
from __future__ import annotations
import sys, os, json, time, argparse, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from gated_core import GatedStochasticNet, GatedNet663, Gate, StochasticConfig, g663
from tasks import load_task

ROOT = os.path.join(HERE, "..")

def wsum(ws):
    return [w.copy() for w in ws]

def run_stoch_arm(task, spec, seed, kind, q=None):
    d = load_task(task, seed)
    cfg = StochasticConfig(layer_sizes=(d["n_in"], spec["hid"], d["n_out"]),
                           epochs=spec["ep"], seed=seed)
    gate = Gate(kind, q=q, seed=seed)
    net = GatedStochasticNet(cfg, gate)
    # ---- mirrors StochasticNet.fit(recal_every=4) with per-epoch eval ----
    net.calibrate(d["Xtr"])
    gate.theta = {"out": max(2, int(net.N_fwd[-1])) / 2.0, "hid": max(2, int(net.N_fwd[-2])) / 2.0}
    rows = []
    for e in range(spec["ep"]):
        recal = (e > 0 and e % 4 == 0)
        gate.start_epoch(e); net.reset_upd()
        w0 = wsum(net.weights)
        net.train_epoch(d["Xtr"], d["Ytr"], recalibrate=recal)
        c = gate.end_epoch()
        l1 = int(sum(np.abs(w - v).sum() for w, v in zip(net.weights, w0)))
        acc = net.accuracy(d["Xte"], d["yte"], T=spec["T_curve"])
        rows.append(dict(epoch=e + 1, acc=acc, l1_change=l1, **net.upd, **c,
                         theta_out=gate.theta.get("out"), theta_hid=gate.theta.get("hid")))
    final = net.accuracy(d["Xte"], d["yte"], T=spec["T_final"])
    train_final = net.accuracy(d["Xtr"], d["ytr"], T=spec["T_curve"])
    return dict(curve=rows, final_acc=final, train_acc=train_final)

def run_663_arm(spec, seed, kind, q=None):
    X, Y = g663.patterns64()
    gate = Gate(kind, q=q, seed=seed, theta0={"out": 6.0, "hid": 6.0})
    net = GatedNet663(seed, gate, N=12)
    rows = []
    for ep in range(1, spec["ep"] + 1):
        gate.start_epoch(ep - 1); net.reset_upd()
        w0 = [net.w_ij.copy(), net.w_jk.copy(), net.w_ik.copy()]
        order = np.random.default_rng(ep).permutation(64)       # repo's ordering
        for n in order:
            net.train_sample(X[n], Y[n], lr_passes=2)
        c = gate.end_epoch()
        l1 = int(sum(np.abs(w - v).sum() for w, v in zip([net.w_ij, net.w_jk, net.w_ik], w0)))
        row = dict(epoch=ep, l1_change=l1, **net.upd, **c, theta_out=gate.theta.get("out"),
                   theta_hid=gate.theta.get("hid"))
        if ep % spec["eval_every"] == 0 or ep == 1:
            per, joint, mp = net.eval_joint(X, Y, T=16, early_exit=True)
            row.update(acc=float(joint), acc_and=float(per[0]), acc_or=float(per[1]),
                       acc_xor=float(per[2]), mean_passes=float(mp))
        rows.append(row)
    per, joint, mp = net.eval_joint(X, Y, T=32, early_exit=True)
    return dict(curve=rows, final_acc=float(joint), final_per=[float(v) for v in per],
                final_mean_passes=float(mp))

def q_from(curve):
    def ratio(r, l):
        return r[f"{l}_open_elig"] / r[f"{l}_elig"] if r[f"{l}_elig"] > 0 else 0.0
    return {l: [ratio(r, l) for r in curve] for l in ("out", "hid")}

def job(args):
    task, seed, spec, outdir, arms = args
    path = os.path.join(outdir, f"{task}_s{seed}.json")
    if os.path.exists(path):
        return task, seed, "skip", 0.0
    t0 = time.time()
    res = dict(task=task, seed=seed, spec=spec, arms={}, errors={})
    runner = (lambda k, q=None: run_663_arm(spec, seed, k, q)) if task == "logic663" else \
             (lambda k, q=None: run_stoch_arm(task, spec, seed, k, q))
    try:
        res["arms"]["peaked"] = runner("peaked")
        q = q_from(res["arms"]["peaked"]["curve"]); res["q_matched"] = q
    except Exception:
        res["errors"]["peaked"] = traceback.format_exc(); q = None
    for k in arms:
        if k == "peaked":
            continue
        try:
            if k in ("random", "det") and q is None:
                raise RuntimeError("no peaked rates")
            res["arms"][k] = runner(k, q if k in ("random", "det") else None)
        except Exception:
            res["errors"][k] = traceback.format_exc()
    res["runtime_s"] = time.time() - t0
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(res, f)
    os.replace(tmp, path)
    return task, seed, ("ok" if not res["errors"] else "ERR"), res["runtime_s"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=os.path.join(ROOT, "config.json"))
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    key = "smoke" if a.smoke else "full"
    outdir = os.path.join(ROOT, "results", "raw_smoke" if a.smoke else "raw")
    os.makedirs(outdir, exist_ok=True)
    jobs = []
    for task in cfg[key]["tasks"]:
        spec = dict(cfg["tasks"][task]); spec.update(cfg[key].get("override", {}).get(task, {}))
        for s in cfg[key]["seeds"]:
            jobs.append((task, s, spec, outdir, cfg["arms"]))
    # slowest tasks first
    order = cfg.get("order", [])
    jobs.sort(key=lambda j: order.index(j[0]) if j[0] in order else 99)
    log = open(os.path.join(ROOT, "sweep_smoke.log" if a.smoke else "sweep.log"), "a")
    def L(m):
        log.write(time.strftime("%Y-%m-%d %H:%M:%S ") + m + "\n"); log.flush()
    L(f"START {key} jobs={len(jobs)} workers={a.workers}")
    t0 = time.time(); done = 0
    from multiprocessing import Pool
    with Pool(a.workers) as pool:
        for task, seed, st, rt in pool.imap_unordered(job, jobs):
            done += 1
            L(f"{done}/{len(jobs)} {task} seed={seed} {st} {rt:.1f}s elapsed={time.time()-t0:.0f}s")
    L(f"DONE {key} in {time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()

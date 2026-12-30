"""analyze.py -- aggregate results/raw/*.json into per-seed CSV, summary CSV, contrasts, plots."""
import os, sys, json, glob, csv
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
cfg = json.load(open(os.path.join(ROOT, "config.json")))
CRIT = cfg["criteria"]; B = cfg["bootstrap"]["resamples"]; MARGIN = cfg["equivalence_margin_pp"] / 100
ARMS = ["peaked", "random", "open", "det"]
TASKS = cfg["full"]["tasks"]
OUT = os.environ.get("SG_OUT", os.path.join(ROOT, "results")); PLOTS = os.environ.get("SG_PLOTS", os.path.join(ROOT, "plots")); os.makedirs(PLOTS, exist_ok=True)
rng = np.random.default_rng(cfg["bootstrap"]["seed"])

def boot_ci(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) == 0: return (np.nan, np.nan, np.nan, 0)
    if len(x) == 1: return (x[0], np.nan, np.nan, 1)
    idx = rng.integers(0, len(x), size=(B, len(x)))
    m = x[idx].mean(1)
    return (x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5), len(x))

raw = {}
errors = []
for f in sorted(glob.glob(os.path.join(OUT, os.environ.get("SG_RAW", "raw"), "*.json"))):
    r = json.load(open(f)); raw[(r["task"], r["seed"])] = r
    for k, v in r["errors"].items(): errors.append((r["task"], r["seed"], k, v.splitlines()[-1]))

def metrics(task, a):
    c = a["curve"]
    hw = np.cumsum([x["hid_writes"] for x in c]); tw = np.cumsum([x["hid_writes"] + x["out_writes"] for x in c])
    ev = [(i, x["epoch"], x["acc"]) for i, x in enumerate(c) if x.get("acc") is not None]
    crit = CRIT[task]; reach = next(((i, e) for i, e, acc in ev if acc >= crit), None)
    accs = np.array([acc for _, _, acc in ev])
    gross = sum(x["hid_writes"] + x["out_writes"] for x in c); l1 = sum(x["l1_change"] for x in c)
    he = sum(x["hid_elig"] for x in c); ho = sum(x["hid_open_elig"] for x in c)
    oe = sum(x["out_elig"] for x in c); oo = sum(x["out_open_elig"] for x in c)
    return dict(final_acc=a["final_acc"], last_curve_acc=accs[-1], reached=int(reach is not None),
                epoch_to_crit=(reach[1] if reach else np.nan),
                hid_writes_to_crit=(hw[reach[0]] if reach else np.nan),
                total_writes_to_crit=(tw[reach[0]] if reach else np.nan),
                hid_writes_total=hw[-1], total_writes=tw[-1],
                hid_events_total=sum(x["hid_events"] for x in c),
                stability_sd_last10=float(np.std(accs[-10:])),
                osc_index=(1 - l1 / gross) if gross else np.nan,
                failure=int(a["final_acc"] < crit),
                hid_gate_rate=(ho / he if he else np.nan), out_gate_rate=(oo / oe if oe else np.nan),
                hid_elig_total=he, out_elig_total=oe)

rows = []
for (task, seed), r in sorted(raw.items()):
    for arm in ARMS:
        if arm in r["arms"]:
            rows.append(dict(task=task, seed=seed, arm=arm, **metrics(task, r["arms"][arm])))
keys = list(rows[0].keys())
with open(os.path.join(OUT, "per_seed.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)

def get(task, arm, k):
    return {r["seed"]: r[k] for r in rows if r["task"] == task and r["arm"] == arm}

# ---- summary per task x arm ----
summ = []
for task in TASKS:
    for arm in ARMS:
        fa = get(task, arm, "final_acc")
        if not fa: continue
        m, lo, hi, n = boot_ci(list(fa.values()))
        d = dict(task=task, arm=arm, n_seeds=n, final_acc_mean=m, final_acc_lo=lo, final_acc_hi=hi)
        for k in ["reached", "failure", "epoch_to_crit", "hid_writes_to_crit", "total_writes_to_crit",
                  "hid_writes_total", "total_writes", "stability_sd_last10", "osc_index", "hid_gate_rate", "out_gate_rate"]:
            v = np.array(list(get(task, arm, k).values()), float)
            d[k + ("_rate" if k in ("reached", "failure") else "_mean")] = np.nanmean(v) if np.any(~np.isnan(v)) else np.nan
            if k in ("hid_writes_to_crit", "total_writes_to_crit", "epoch_to_crit"):
                d[k + "_median"] = np.nanmedian(v) if np.any(~np.isnan(v)) else np.nan
        summ.append(d)
with open(os.path.join(OUT, "summary.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(summ[0].keys())); w.writeheader(); w.writerows(summ)

# ---- paired contrasts ----
def verdict(m, lo, hi):
    if np.isnan(lo): return "n/a"
    if lo > 0: return "peaked better"
    if hi < 0: return "peaked worse"
    if lo >= -MARGIN and hi <= MARGIN: return "equivalent (+/-2pp)"
    return "inconclusive"
con = []
for task in TASKS:
    for other in ["random", "open", "det"]:
        for k, transform in [("final_acc", None), ("hid_writes_to_crit", "log10"), ("total_writes_to_crit", "log10"),
                             ("total_writes", "log10"), ("hid_writes_total", "log10"), ("stability_sd_last10", None),
                             ("reached", None), ("osc_index", None)]:
            a = get(task, "peaked", k); b = get(task, other, k)
            seeds = sorted(set(a) & set(b))
            dd = []
            for s in seeds:
                x, y = a[s], b[s]
                if np.isnan(x) or np.isnan(y): continue
                if transform == "log10":
                    if x <= 0 or y <= 0: continue
                    x, y = np.log10(x), np.log10(y)
                dd.append(x - y)
            m, lo, hi, n = boot_ci(dd)
            con.append(dict(task=task, contrast=f"peaked-{other}", metric=k + ("(log10)" if transform else ""),
                            n_pairs=n, mean_diff=m, ci_lo=lo, ci_hi=hi,
                            verdict=verdict(m, lo, hi) if k == "final_acc" else ""))
with open(os.path.join(OUT, "contrasts.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(con[0].keys())); w.writeheader(); w.writerows(con)

# ---- rate matching quality ----
rm = []
for (task, seed), r in sorted(raw.items()):
    if "peaked" not in r["arms"] or "random" not in r["arms"]: continue
    q = r["q_matched"]
    for arm in ["random", "det"]:
        if arm not in r["arms"]: continue
        c = r["arms"][arm]["curve"]
        for l in ("hid", "out"):
            real = np.array([x[f"{l}_open_elig"] / x[f"{l}_elig"] if x[f"{l}_elig"] else np.nan for x in c])
            tgt = np.array(q[l][:len(real)])
            rm.append(dict(task=task, seed=seed, arm=arm, layer=l,
                           mean_abs_rate_err=float(np.nanmean(np.abs(real - tgt))),
                           overall_rate_arm=metrics(task, r["arms"][arm])[f"{l}_gate_rate"],
                           overall_rate_peaked=metrics(task, r["arms"]["peaked"])[f"{l}_gate_rate"]))
with open(os.path.join(OUT, "rate_matching.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rm[0].keys())); w.writeheader(); w.writerows(rm)

# ---- plots ----
COL = dict(peaked="tab:red", random="tab:blue", open="tab:gray", det="tab:green")
def curves(task, arm):
    out = []
    for (t, s), r in raw.items():
        if t != task or arm not in r["arms"]: continue
        c = r["arms"][arm]["curve"]
        tw = np.cumsum([x["hid_writes"] + x["out_writes"] for x in c])
        ev = [(x["epoch"], x["acc"], tw[i]) for i, x in enumerate(c) if x.get("acc") is not None]
        out.append(np.array(ev, float))
    return out
n = len(TASKS); fig, axs = plt.subplots(2, 3, figsize=(15, 8.5)); axs = axs.ravel()
fig2, axs2 = plt.subplots(2, 3, figsize=(15, 8.5)); axs2 = axs2.ravel()
for i, task in enumerate(TASKS):
    for arm in ARMS:
        cs = curves(task, arm)
        if not cs: continue
        L = min(len(c) for c in cs); A = np.stack([c[:L] for c in cs])
        ep = A[0, :, 0]; m = A[:, :, 1].mean(0); se = A[:, :, 1].std(0, ddof=1) / np.sqrt(len(A)) if len(A) > 1 else 0 * m
        axs[i].plot(ep, m, color=COL[arm], label=f"{arm} (n={len(A)})"); axs[i].fill_between(ep, m - 1.96 * se, m + 1.96 * se, color=COL[arm], alpha=0.15)
        axs2[i].plot(np.median(A[:, :, 2], 0), m, color=COL[arm], marker=".", ms=3, label=arm)
    for ax in (axs[i], axs2[i]):
        ax.axhline(CRIT[task], ls=":", color="k", lw=0.8); ax.set_title(task); ax.set_ylabel("held-out accuracy")
    axs[i].set_xlabel("epoch"); axs2[i].set_xlabel("cumulative applied weight writes (median over seeds)"); axs2[i].set_xscale("log")
    axs[i].legend(fontsize=7); axs2[i].legend(fontsize=7)
fig.suptitle("Learning curves: mean ± 95% normal band over seeds (dotted = criterion)"); fig.tight_layout()
fig.savefig(os.path.join(PLOTS, "learning_curves.png"), dpi=110)
fig2.suptitle("Accuracy vs applied ±1 weight writes (hardware-energy proxy)"); fig2.tight_layout()
fig2.savefig(os.path.join(PLOTS, "accuracy_vs_applied_updates.png"), dpi=110)

fig, ax = plt.subplots(figsize=(8, 5)); y = 0; labels = []
for task in TASKS:
    for other in ["random", "open", "det"]:
        c = [x for x in con if x["task"] == task and x["contrast"] == f"peaked-{other}" and x["metric"] == "final_acc"]
        if not c or np.isnan(c[0]["mean_diff"]): continue
        c = c[0]; ax.errorbar(100 * c["mean_diff"], y, xerr=[[100 * (c["mean_diff"] - c["ci_lo"])], [100 * (c["ci_hi"] - c["mean_diff"])]],
                              fmt="o", color=COL[other]); labels.append(f"{task}: peaked−{other}"); y += 1
ax.axvline(0, color="k", lw=0.8); ax.axvspan(-100 * MARGIN, 100 * MARGIN, color="0.9")
ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels, fontsize=7); ax.invert_yaxis()
ax.set_xlabel("paired difference in final held-out accuracy (pp), 95% bootstrap CI"); fig.tight_layout()
fig.savefig(os.path.join(PLOTS, "paired_final_accuracy_forest.png"), dpi=110)

fig, axs = plt.subplots(1, 2, figsize=(11, 4.5))
for j, l in enumerate(("hid", "out")):
    for task in TASKS:
        pts = [(x["overall_rate_peaked"], x["overall_rate_arm"]) for x in rm if x["task"] == task and x["arm"] == "random" and x["layer"] == l]
        if pts: p = np.array(pts); axs[j].scatter(p[:, 0], p[:, 1], s=12, label=task)
    axs[j].plot([0, 1], [0, 1], "k:", lw=0.8); axs[j].set_xlabel("peaked realised gate rate (among eligible)"); axs[j].set_ylabel("random-gate realised rate")
    axs[j].set_title(f"{l} layer"); axs[j].set_xscale("log"); axs[j].set_yscale("log"); axs[j].legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "rate_matching.png"), dpi=110)

# ---- print headline ----
print(f"jobs={len(raw)} rows={len(rows)} errors={len(errors)}")
for e in errors[:10]: print("ERR", e)
for task in TASKS:
    print(f"== {task} (crit {CRIT[task]})")
    for d in summ:
        if d["task"] == task:
            print(f"  {d['arm']:7s} n={d['n_seeds']:2d} final={d['final_acc_mean']:.3f} [{d['final_acc_lo']:.3f},{d['final_acc_hi']:.3f}] reach={d['reached_rate']:.2f} fail={d['failure_rate']:.2f} "
                  f"hidW2crit_med={d['hid_writes_to_crit_median']:.3g} totW2crit_med={d['total_writes_to_crit_median']:.3g} totW={d['total_writes_mean']:.3g} sd10={d['stability_sd_last10_mean']:.3f} osc={d['osc_index_mean']:.3f} hrate={d['hid_gate_rate_mean']:.3f} orate={d['out_gate_rate_mean']:.3f}")
    for c in con:
        if c["task"] == task and c["metric"] in ("final_acc", "total_writes_to_crit(log10)", "hid_writes_to_crit(log10)", "reached", "stability_sd_last10"):
            print(f"  {c['contrast']:14s} {c['metric']:28s} n={c['n_pairs']:2d} {c['mean_diff']:+.4f} [{c['ci_lo']:+.4f},{c['ci_hi']:+.4f}] {c['verdict']}")
for task in TASKS:
    for arm in ["random", "det"]:
        for l in ("hid", "out"):
            v = [x for x in rm if x["task"] == task and x["arm"] == arm and x["layer"] == l]
            if v:
                print(f"RATE {task:9s} {arm:6s} {l}: mean|per-epoch err|={np.mean([x['mean_abs_rate_err'] for x in v]):.4f} "
                      f"overall arm/peaked ratio={np.nanmean([x['overall_rate_arm']/x['overall_rate_peaked'] for x in v if x['overall_rate_peaked']]):.3f}")

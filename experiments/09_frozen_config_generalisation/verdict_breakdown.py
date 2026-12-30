"""Exp09 addendum (30 Dec 2026, IST): per-cell verdict breakdown against each baseline.

Reads the locked analysis output results/paired_vs_baselines.csv (written by analyze9.py, unchanged)
and writes results/verdict_breakdown.csv with better / equivalent / inconclusive / worse counts and
the preregistered non-inferiority count (cell CI upper < +0.01, the G1 cell rule), split into
inconclusive cells that are and are not non-inferior. Scope: per-rank frozen configurations.
"""
import csv, collections, json, sys
M = 0.01
rows = list(csv.DictReader(open("results/paired_vs_baselines.csv")))
agg = collections.OrderedDict()
for r in rows:
    k = (r["method"], r["baseline"])
    a = agg.setdefault(k, dict(better=0, equivalent=0, inconclusive=0, worse=0, noninferior=0, inconclusive_noninferior=0, inconclusive_not_noninferior=0, cells=0))
    lo, hi = float(r["diff_lo"]), float(r["diff_hi"])
    v = "better" if hi < -M else "worse" if lo > M else "equivalent" if (lo > -M and hi < M) else "inconclusive"
    assert v == r["verdict"], r
    a[v] += 1; a["cells"] += 1
    if hi < M: a["noninferior"] += 1
    if v == "inconclusive": a["inconclusive_noninferior" if hi < M else "inconclusive_not_noninferior"] += 1
with open("results/verdict_breakdown.csv", "w", newline="") as f:
    w = csv.writer(f); keys = ["better","equivalent","inconclusive","worse","noninferior","inconclusive_noninferior","inconclusive_not_noninferior","cells"]
    w.writerow(["method","baseline"] + keys)
    for (m, b), a in agg.items(): w.writerow([m, b] + [a[x] for x in keys])
V = json.load(open("results/verdicts.json"))["hypotheses"]["primary_perrank"]
for m in ("sq_k1x","shared_k1x","dual_k1x","shared_k2x","dual_k2x"):
    a = agg[(m, "fq_nlms")]
    g1 = V.get(m, {}).get("G1", {}).get("cells_noninferior")
    print(f"{m:11s} vs fq_nlms  B/E/I/W {a['better']}/{a['equivalent']}/{a['inconclusive']}/{a['worse']}  NI {a['noninferior']}  (verdicts.json G1 {g1})  inconclusive NI/not {a['inconclusive_noninferior']}/{a['inconclusive_not_noninferior']}")

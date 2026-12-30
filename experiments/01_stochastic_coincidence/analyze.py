import csv, json
from pathlib import Path
import numpy as np

out = Path("/workspace/snn_exp/results_run1")
rows = list(csv.DictReader((out / "results_by_seed.csv").open()))
summary = list(csv.DictReader((out / "summary.csv").open()))

def cond(r, c):
    return (float(r["jitter_ms"]), float(r["dropout"]), float(r["gain_mismatch"])) == c

clean = (0., 0., 0.)
stress = (3., .02, .15)
print((out / "manifest.json").read_text())
print(",".join(summary[0].keys()))
with (out / "summary.csv").open() as f:
    for i, line in enumerate(f):
        if i == 0: continue
for r in summary:
    if (cond(r, clean) or cond(r, stress)) and r["deadline_ms"] in ("16", "32"):
        print(",".join(r.values()))

print("\nAll requested condition overview:")
for r in summary:
  if cond(r, clean) or cond(r, stress):
    print(r["jitter_ms"], r["deadline_ms"], r["method"], "recall", round(float(r["recall"]),6), "fpr", round(float(r["fpr"]),6))

def arr(c, d, method, metric):
    vals = sorted([r for r in rows if cond(r, c) and r["deadline_ms"] == str(d) and r["method"] == method], key=lambda r: int(r["seed"]))
    return np.array([float(r[metric]) for r in vals])

boot = np.random.default_rng(1996).integers(0, 12, (3000, 12))
print("\nSupplementary sampled minus expected:")
for name, c in (("clean", clean), ("stress", stress)):
  for d in (8,16,32,64):
    parts = [name, str(d)]
    for metric in ("recall","fpr"):
      diff = arr(c,d,"sampled_peak",metric)-arr(c,d,"expected_peak",metric)
      ci = np.quantile(diff[boot].mean(axis=1), [.025,.975])
      parts += [metric, f"{diff.mean():.6f}", f"[{ci[0]:.6f}, {ci[1]:.6f}]", f"pos/neg/zero={(diff>1e-12).sum()}/{(diff< -1e-12).sum()}/{(np.abs(diff)<=1e-12).sum()}"]
    print(*parts)

print("\nAll scenarios sampled vs expected counts:")
lookup = {(r["jitter_ms"],r["dropout"],r["gain_mismatch"],r["deadline_ms"],r["method"]):r for r in summary}
counts = {}
for r in summary:
  if r["method"] != "sampled_peak": continue
  e = lookup[(r["jitter_ms"],r["dropout"],r["gain_mismatch"],r["deadline_ms"],"expected_peak")]
  dr = float(r["recall"])-float(e["recall"])
  df = float(r["fpr"])-float(e["fpr"])
  k = ("higher recall" if dr>1e-12 else "lower recall" if dr< -1e-12 else "equal recall",
       "higher fpr" if df>1e-12 else "lower fpr" if df< -1e-12 else "equal fpr")
  counts[k] = counts.get(k,0)+1
print(counts)

print("\nFlags vs hard window: mean recall up and mean fpr up")
for r in summary:
 if float(r["delta_recall"]) > 0 and float(r["delta_fpr"]) > 0:
   print(r["jitter_ms"],r["dropout"],r["gain_mismatch"],r["deadline_ms"],r["method"],
         "recall",f'{float(r["recall"]):.6f}',"fpr",f'{float(r["fpr"]):.6f}',
         "dr",f'{float(r["delta_recall"]):.6f}',"df",f'{float(r["delta_fpr"]):.6f}')

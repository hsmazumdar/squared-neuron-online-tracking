import csv, json, math, sys
from pathlib import Path
from zipfile import ZipFile

out = Path(sys.argv[1])
seeds = int(sys.argv[2])
size = int(sys.argv[3])
for name in ("results_by_seed.csv", "summary.csv", "manifest.json", "results_to_share.zip"):
    p = out / name
    assert p.is_file() and p.stat().st_size > 0, name
    print(name, p.stat().st_size, "bytes")

rows = list(csv.DictReader((out / "results_by_seed.csv").open(encoding="utf-8")))
summary = list(csv.DictReader((out / "summary.csv").open(encoding="utf-8")))
manifest = json.loads((out / "manifest.json").read_text())
print("rows", len(rows), "summary", len(summary))
assert len(rows) == 12 * 4 * 4 * seeds
assert len(summary) == 192
assert manifest["test_seeds"] == list(range(2000, 2000 + seeds))
assert manifest["trials_per_scenario_per_seed"] == size
keys = set()
for r in rows:
    tp, fp, fn, tn = (int(r[k]) for k in ("tp", "fp", "fn", "tn"))
    assert tp + fn == size // 2 and fp + tn == size // 2, r
    assert math.isclose(float(r["recall"]), tp / (tp + fn))
    assert math.isclose(float(r["fpr"]), fp / (fp + tn))
    keys.add(tuple(r[k] for k in ("seed", "jitter_ms", "dropout", "gain_mismatch", "method", "deadline_ms")))
assert len(keys) == len(rows)
with ZipFile(out / "results_to_share.zip") as z:
    assert z.testzip() is None
    assert z.namelist() == ["results_by_seed.csv", "summary.csv", "manifest.json", "stochastic_neuron_experiment.py"]
    for i in z.infolist():
        assert i.file_size > 0
        src = Path(i.filename) if i.filename.endswith(".py") else out / i.filename
        assert z.read(i.filename) == src.read_bytes()
        print("zip:", i.filename, i.file_size)
print("verified", {k: manifest[k] for k in ("python", "numpy", "platform", "trials_per_scenario_per_seed", "test_seeds")})

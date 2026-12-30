"""Reproducible software pilot inspired by the 1995 stochastic neuron slides."""
import argparse
import csv
import json
import platform
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np

DEADLINES = (8, 16, 32, 64)
METHODS = ("hard_window", "two_sigmoids", "expected_peak", "sampled_peak")
SCENARIOS = [(j, d, m) for j in (0, 1, 3) for d in (0., .02)
             for m in (0., .15)]
MATCH_WIDTH = 0.55
TARGET_FPR = 0.05


def original_probability(x, n=16):
    """Assume random(N) draws an integer uniformly from 0 through N-1.
    The slide uses a strict greater-than comparison.
    """
    return np.clip(n - 1 - np.floor(np.abs(x)), 0, n) / n


def self_check():
    n = 16
    x = np.linspace(-20, 20, 321)
    exact = (np.arange(n)[None, :] > np.abs(x[:, None])).mean(axis=1)
    np.testing.assert_allclose(original_probability(x), exact)
    # Static XOR sanity check. The summed input is centered at one.
    z = np.array([0, 1, 1, 2]) - 1
    np.testing.assert_array_equal(original_probability(n * z) > .5,
                                  [False, True, True, False])


def features(rng, size, jitter, drop, mismatch):
    """Generate two synthetic input spike streams. Bin width is 1 ms."""
    labels = np.repeat([False, True], size // 2)
    rng.shuffle(labels)
    # Class is defined before corruption. Negative examples include true
    # no-event and single-channel cases as well as asynchronous pairs.
    kind = rng.integers(0, 4, labels.size)
    start = rng.integers(2, 7, labels.size)
    lag = np.where(labels, rng.integers(0, 3, labels.size),
                   rng.integers(6, 17, labels.size))
    first = np.stack((start, start + lag), axis=1)
    first = np.where(rng.random(labels.size)[:, None] < .5,
                     first[:, ::-1], first)
    live = np.column_stack((labels | (kind != 0),
                            labels | (kind >= 2)))
    shape = (labels.size, DEADLINES[-1], 2)
    spikes = (rng.random(shape) < .006).astype(np.float32)
    rows = np.arange(labels.size)
    for channel in range(2):
        for offset in (0, 2, 4):
            when = first[:, channel] + offset
            when = when + rng.integers(-jitter, jitter + 1, labels.size)
            valid = live[:, channel] & (rng.random(labels.size) >= drop)
            valid &= (when >= 0) & (when < shape[1])
            spikes[rows[valid], when[valid], channel] = 1.
    # Shared causal frontend. Its activity gate prevents silence from
    # looking like a perfect match. Gains are fixed within each trial.
    gain = rng.uniform(1 - mismatch, 1 + mismatch, (labels.size, 2))
    state = np.zeros_like(gain)
    difference = np.empty(shape[:2])
    gate = np.empty(shape[:2], dtype=bool)
    for t in range(shape[1]):
        state = np.exp(-1 / 4) * state + gain * spikes[:, t]
        difference[:, t] = state[:, 0] - state[:, 1]
        gate[:, t] = state.min(axis=1) >= .55
    return labels, difference, gate


def scores(difference, gate, rng):
    """All variants share a causal frontend and the same decision deadlines."""
    hard = (np.abs(difference) < MATCH_WIDTH) & gate
    # Difference of two monotonic nonlinear units with opposite thresholds.
    left = 1 / (1 + np.exp(-8 * (difference + MATCH_WIDTH)))
    right = 1 / (1 + np.exp(-8 * (difference - MATCH_WIDTH)))
    expected = original_probability(16 * difference / MATCH_WIDTH) * gate
    spike = rng.random(expected.shape) < expected
    return {name: np.cumsum(output, axis=1)[:, np.array(DEADLINES) - 1]
            for name, output in zip(METHODS, (hard, (left-right)*gate,
                                              expected, spike))}


def screen(seed, size):
    for index, (jitter, drop, mismatch) in enumerate(SCENARIOS):
        data_rng, spike_rng = [np.random.default_rng(s) for s in
                              np.random.SeedSequence([seed, index]).spawn(2)]
        labels, difference, gate = features(data_rng, size, jitter, drop, mismatch)
        yield index, labels, scores(difference, gate, spike_rng)


def calibrate(size):
    negatives = defaultdict(list)
    for _, labels, output in screen(1995, size):
        for method in METHODS:
            negatives[method].append(output[method][~labels])
    return {method: np.quantile(np.concatenate(parts), 1 - TARGET_FPR,
                                axis=0, method="higher")
            for method, parts in negatives.items()}


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(output, size, seeds):
    self_check()
    output.mkdir(parents=True, exist_ok=False)
    thresholds = calibrate(size)
    rows = []
    for seed in range(2000, 2000 + seeds):
        print(f"Test seed {seed}", flush=True)
        for index, labels, outputs in screen(seed, size):
            jitter, drop, mismatch = SCENARIOS[index]
            for method, counts in outputs.items():
                predictions = counts > thresholds[method]
                for column, deadline in enumerate(DEADLINES):
                    pred = predictions[:, column]
                    tp = int(np.sum(pred & labels))
                    fp = int(np.sum(pred & ~labels))
                    positives = int(labels.sum())
                    negatives = labels.size - positives
                    rows.append(dict(seed=seed, jitter_ms=jitter, dropout=drop,
                                     gain_mismatch=mismatch, method=method,
                                     deadline_ms=deadline,
                                     threshold=float(thresholds[method][column]),
                                     tp=tp, fp=fp, fn=positives-tp, tn=negatives-fp,
                                     recall=tp/positives, fpr=fp/negatives))
    write_csv(output / "results_by_seed.csv", rows)
    grouped = defaultdict(dict)
    for row in rows:
        key = tuple(row[k] for k in ("jitter_ms", "dropout", "gain_mismatch",
                                     "deadline_ms"))
        grouped[key][row["seed"], row["method"]] = row
    summary = []
    bootstrap = np.random.default_rng(1996).integers(0, seeds, (3000, seeds))
    for key, group in sorted(grouped.items()):
        baseline = np.array([[group[s, "hard_window"][m] for m in ("recall", "fpr")]
                             for s in range(2000, 2000 + seeds)])
        for method in METHODS:
            values = np.array([[group[s, method][m] for m in ("recall", "fpr")]
                               for s in range(2000, 2000 + seeds)])
            difference = values - baseline
            intervals = np.quantile(difference[bootstrap].mean(axis=1),
                                    [.025, .975], axis=0)
            summary.append(dict(jitter_ms=key[0], dropout=key[1], gain_mismatch=key[2],
                                deadline_ms=key[3], method=method,
                                recall=values[:, 0].mean(), fpr=values[:, 1].mean(),
                                delta_recall=difference[:, 0].mean(),
                                recall_ci_low=intervals[0, 0],
                                recall_ci_high=intervals[1, 0],
                                delta_fpr=difference[:, 1].mean(),
                                fpr_ci_low=intervals[0, 1],
                                fpr_ci_high=intervals[1, 1]))
    write_csv(output / "summary.csv", summary)
    manifest = dict(python=platform.python_version(), numpy=np.__version__,
                    platform=platform.platform(), trials_per_scenario_per_seed=size,
                    calibration_seed=1995, test_seeds=list(range(2000, 2000 + seeds)),
                    deadlines_ms=DEADLINES, scenarios=SCENARIOS, target_fpr=TARGET_FPR,
                    match_width=MATCH_WIDTH,
                    thresholds={k: v.tolist() for k, v in thresholds.items()})
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2),
                                          encoding="utf-8")
    with ZipFile(output / "results_to_share.zip", "w", ZIP_DEFLATED) as archive:
        for name in ("results_by_seed.csv", "summary.csv", "manifest.json"):
            archive.write(output / name, name)
        archive.write(Path(__file__), Path(__file__).name)
    print(f"Complete. Share {output / 'results_to_share.zip'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="New output folder")
    parser.add_argument("--smoke", action="store_true", help="Tiny validation run")
    args = parser.parse_args()
    run(args.out, 80 if args.smoke else 1200, 2 if args.smoke else 12)

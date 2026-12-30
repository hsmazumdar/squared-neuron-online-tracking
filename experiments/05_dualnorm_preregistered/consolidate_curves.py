#!/usr/bin/env python3
"""Consolidate the error/angle curves of the SELECTED configs (eval seeds) into results/selected_curves.npz, so the bulky per-task
curves_*.npz (all configs) can be dropped to keep the folder small. Re-running the sweep regenerates them."""
import os, glob, csv, json
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import oadapt5 as O
CFG = O.CFG
sel = {(r["scenario"], int(r["rank"]), float(r["noise"]), r["method"]): int(r["cfg_index"]) for r in csv.DictReader(open("results/selected_hparams.csv"))}
out = {}
for sc in CFG["scenarios"]:
    for rk in CFG["ranks"]:
        for nz in CFG["noise_levels"]:
            for s in CFG["eval_seeds"]:
                z = np.load(f"results/raw/curves_{O.task_tag(sc, rk, s, nz)}.npz")
                for (sc_, rk_, nz_, u), i in sel.items():
                    if (sc_, rk_, nz_) != (sc, rk, nz): continue
                    for pre in ("E", "A"):
                        k = f"{pre}|{u}|{i}"
                        if k in z: out[f"{pre}|{sc}|{rk}|{s}|{nz}|{u}"] = z[k]
np.savez_compressed("results/selected_curves.npz", **out)
print(len(out), "curves ->", os.path.getsize("results/selected_curves.npz"), "bytes")

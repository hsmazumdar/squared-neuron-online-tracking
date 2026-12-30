"""Task loaders (all from the repo's own data code / files)."""
import os, numpy as np
from gated_core import REPO, g663
sys_path_ok = True
from datasets import get_dataset   # repo sena2026/sim/datasets.py

MNIST = os.path.join(REPO, "sena2026", "data", "mnist_bin_t0.3_tr1200_te400_s2026.npz")

def load_task(name, seed):
    if name == "logic663":
        X, Y = g663.patterns64()
        return dict(name=name, X=X, Y=Y)
    if name == "mnist16":
        z = np.load(MNIST)
        return dict(name=name, Xtr=z["Xtr"].astype(np.int64), Xte=z["Xte"].astype(np.int64),
                    Ytr=z["Ytr"].astype(np.int64), ytr=z["ytr"].astype(int), yte=z["yte"].astype(int),
                    n_in=784, n_out=10)
    return get_dataset(name, seed=seed)

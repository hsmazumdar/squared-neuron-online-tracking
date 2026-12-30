"""Fidelity test: gate='peaked' must be bit-exact with the unmodified repo classes."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np
from gated_core import (StochasticNet, StochasticConfig, GatedStochasticNet, GatedNet663, Gate, g663)
from tasks import load_task

def check_stoch(task, hid, epochs=3, seed=5):
    d = load_task(task, seed)
    cfg = StochasticConfig(layer_sizes=(d["n_in"], hid, d["n_out"]), epochs=epochs, seed=seed)
    a = StochasticNet(cfg); b = GatedStochasticNet(cfg, Gate("peaked"))
    a.fit(d["Xtr"], d["Ytr"], recal_every=4)
    b.fit(d["Xtr"], d["Ytr"], recal_every=4)
    ok = all(np.array_equal(x, y) for x, y in zip(a.weights, b.weights))
    print(f"[fidelity] {task}: peaked==repo weights after {epochs} epochs: {ok}")
    return ok

def check_663(seed=3, epochs=5):
    X, Y = g663.patterns64()
    a = g663.Net663(seed, N=12); b = GatedNet663(seed, Gate("peaked"), N=12)
    for ep in range(1, epochs + 1):
        order = np.random.default_rng(ep).permutation(64)
        for n in order:
            a.train_sample(X[n], Y[n], lr_passes=2); b.train_sample(X[n], Y[n], lr_passes=2)
    ok = all(np.array_equal(getattr(a, k), getattr(b, k)) for k in ("w_ij", "w_jk", "w_ik"))
    print(f"[fidelity] logic663: peaked==repo weights after {epochs} epochs: {ok}")
    return ok

if __name__ == "__main__":
    oks = [check_663(), check_stoch("symmetry", 24), check_stoch("xor2d", 32), check_stoch("digits", 128, epochs=1), check_stoch("mnist16", 16, epochs=1)]
    assert all(oks), "FIDELITY FAILURE"
    print("ALL FIDELITY CHECKS PASSED")

"""
gated_core.py -- gate-swappable copies of SENA's training updates.

Source (unchanged, imported): hsmazumdar/SENA-stochastic-FPGA-learning
commit dae893375621d92294f11b033bf8128899e03460
  * sena2026/sim/stochastic_core.py      : StochasticNet (forward, calibrate, fit schedule)
  * papilio_logic_learn_AiOiXi/host/golden_logic663_skip.py : Net663 (AiOiXi golden twin)

Only the *training update* methods are re-implemented here, copied line-for-line
from the repo, with ONE change: the two reverse-characteristic tests
    p = |x_k| <= r1   (output-layer gate on the back-propagated signal)
    a = |x_j| <= r2   (hidden-layer learning gate)
are routed through a Gate object.  Forward rule, calibration, the
back-signal threshold b, integer +/-1 update arithmetic, clipping and every
draw from the network's own RNG are unchanged.  For non-peaked gates the
r1/r2 draws are still taken from the network RNG (and ignored) so that the
network's random stream stays aligned across paired arms.
With gate='peaked' the classes are bit-exact with the repo classes
(verified in tests/test_fidelity.py).
"""
from __future__ import annotations
import sys, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "repo")
sys.path.insert(0, os.path.join(REPO, "sena2026", "sim"))
sys.path.insert(0, os.path.join(REPO, "papilio_logic_learn_AiOiXi", "host"))
from stochastic_core import StochasticNet, StochasticConfig  # noqa: E402
import golden_logic663_skip as g663                            # noqa: E402

LAYERS = ("out", "hid")


class Gate:
    """kind: peaked | open | random | det.
    random: Bernoulli(q[layer][epoch]) among eligible events (rate-matched
            to the peaked arm of the same seed, per epoch).
    det   : deterministic window |x| <= theta[layer]; theta re-set at each
            epoch start to the quantile of |x| over the previous epoch's
            eligible events so the open fraction tracks q[layer][epoch].
    """

    def __init__(self, kind, q=None, seed=0, theta0=None):
        self.kind = kind
        self.q = q
        self.rng = np.random.default_rng([int(seed), 7771])
        self.theta = dict(theta0 or {})
        self.epoch = 0
        self.prev_absx = {l: [] for l in LAYERS}
        self.reset_counts()

    def reset_counts(self):
        self.c = {f"{l}_{k}": 0 for l in LAYERS for k in ("elig", "open_elig", "n", "open")}
        self.absx = {l: [] for l in LAYERS}

    def start_epoch(self, e):
        self.epoch = e
        if self.kind == "det" and e > 0:
            for l in LAYERS:
                xs = np.concatenate(self.prev_absx[l]) if self.prev_absx[l] else np.zeros(0)
                if len(xs):
                    qq = float(self.q[l][min(e, len(self.q[l]) - 1)])
                    self.theta[l] = float(np.quantile(xs, min(max(qq, 0.0), 1.0)))
        self.reset_counts()

    def end_epoch(self):
        self.prev_absx = self.absx
        return dict(self.c)

    def __call__(self, layer, absx, r, elig):
        if self.kind == "peaked":
            g = (absx <= r).astype(np.int64)
        elif self.kind == "open":
            g = np.ones_like(absx, dtype=np.int64)
        elif self.kind == "random":
            qq = float(self.q[layer][min(self.epoch, len(self.q[layer]) - 1)])
            g = (self.rng.random(absx.shape) < qq).astype(np.int64)
        elif self.kind == "det":
            g = (absx <= self.theta[layer]).astype(np.int64)
        else:
            raise ValueError(self.kind)
        e = elig.astype(bool)
        c = self.c
        c[f"{layer}_n"] += g.size
        c[f"{layer}_open"] += int(g.sum())
        c[f"{layer}_elig"] += int(e.sum())
        c[f"{layer}_open_elig"] += int(g[e].sum())
        if self.kind == "det":
            self.absx[layer].append(np.asarray(absx)[e].astype(float))
        return g


class GatedStochasticNet(StochasticNet):
    """StochasticNet whose train_epoch routes the R(x) tests through a Gate."""

    def __init__(self, cfg, gate: Gate):
        super().__init__(cfg)
        self.gate = gate
        self.reset_upd()

    def reset_upd(self):
        self.upd = dict(out_events=0, out_writes=0, hid_events=0, hid_writes=0,
                        samples=0)

    def train_epoch(self, X, Y, recalibrate=True):
        # ---- copied from stochastic_core.StochasticNet.train_epoch @ dae8933 ----
        cfg = self.cfg
        if not self._calibrated or recalibrate:
            self.calibrate(X)
        n_out_range = max(2, int(self.N_fwd[-1]))
        n_hid_range = max(2, int(self.N_fwd[-2]))
        idx = self._np.permutation(len(X))
        for n in idx:
            x_in = X[n:n + 1]
            target = Y[n]
            acts, pres = self.forward(x_in, stochastic=True)
            yk = acts[-1][0]
            xk = pres[-1][0]
            d = target - yk
            y_hidden = acts[-2][0]
            yb_hidden = np.append(y_hidden, 1)
            Wk = self.weights[-1]
            r1 = self.rng.randint(0, n_out_range, size=xk.shape)
            p = self.gate("out", np.abs(xk), r1, d != 0)          # <-- gate hook
            sign_in = np.where(yb_hidden > 0, 1, -1)
            Wk += np.outer(d, sign_in)
            gate = (d != 0) & (p != 0)
            contrib = (np.sign(d) * gate)[:, None] * Wk[:, :-1]
            back = contrib.sum(axis=0)
            xj = pres[-2][0]
            r2 = self.rng.randint(0, n_hid_range, size=xj.shape)
            back_rms = float(np.sqrt(np.mean(back.astype(float) ** 2))) + 1e-6
            self.N_back = 0.99 * self.N_back + 0.01 * (0.8 * back_rms)
            nb = max(1, int(self.N_back))
            r3 = self.rng.randint(0, nb, size=back.shape)
            b = (np.abs(back) > r3).astype(np.int64)
            a = self.gate("hid", np.abs(xj), r2, b != 0)          # <-- gate hook
            dj = a & b
            x_bits = np.append(x_in[0], 1)
            sign_i = np.where(x_bits > 0, 1, -1)
            dir_j = np.where(back > 0, 1, -1)
            Wj = self.weights[-2]
            update = (dj * dir_j)[:, None] * sign_i[None, :]
            Wj += update
            self._quantise()
            # ---- bookkeeping (no effect on learning) ----
            ne = int(np.count_nonzero(d))
            self.upd["out_events"] += ne
            self.upd["out_writes"] += ne * yb_hidden.size
            nh = int(dj.sum())
            self.upd["hid_events"] += nh
            self.upd["hid_writes"] += nh * x_bits.size
            self.upd["samples"] += 1


class GatedNet663(g663.Net663):
    """AiOiXi golden twin with the reverse gates routed through a Gate."""

    def __init__(self, seed, gate: Gate, N=12):
        super().__init__(seed, N=N)
        self.gate = gate
        self.reset_upd()

    def reset_upd(self):
        self.upd = dict(out_events=0, out_writes=0, hid_events=0, hid_writes=0,
                        samples=0)

    def train_sample(self, x, t, lr_passes=2):
        # ---- copied from golden_logic663_skip.Net663.train_sample @ dae8933 ----
        N_OUT, N_HID = g663.N_OUT, g663.N_HID
        x = np.asarray(x, np.int64)
        t = np.asarray(t, np.int64)
        for _ in range(lr_passes):
            h, y, pre_h, pre_o = self.forward(x, stochastic=True)
            d = t - y
            yb = np.append(h, 1)
            sign_h = np.where(yb > 0, 1, -1)
            sign_x = np.where(x > 0, 1, -1)
            for k in range(N_OUT):
                if d[k] == 0:
                    continue
                self.w_jk[k] += d[k] * sign_h
                self.w_ik[k] += d[k] * sign_x
            r1 = self.rng.integers(0, max(2, self.N), size=N_OUT)
            p = self.gate("out", np.abs(pre_o), r1, d != 0)       # <-- gate hook
            gate = (d != 0) & (p != 0)
            contrib = (np.sign(d) * gate)[:, None] * self.w_jk[:N_OUT, :N_HID]
            back = contrib.sum(axis=0)
            r2 = self.rng.integers(0, max(2, self.N), size=N_HID)
            back_rms = float(np.sqrt(np.mean(back.astype(float) ** 2))) + 1e-6
            self.N_back = 0.99 * self.N_back + 0.01 * (0.8 * back_rms)
            nb = max(1, int(self.N_back))
            r3 = self.rng.integers(0, nb, size=N_HID)
            b = (np.abs(back) > r3).astype(np.int64)
            a = self.gate("hid", np.abs(pre_h), r2, b != 0)       # <-- gate hook
            dj = a & b
            sign_i = np.where(np.append(x, 1) > 0, 1, -1)
            dir_j = np.where(back > 0, 1, -1)
            for j in range(N_HID):
                if dj[j]:
                    self.w_ij[j] += dir_j[j] * sign_i
            np.clip(self.w_ij, -self.clip, self.clip, out=self.w_ij)
            np.clip(self.w_jk, -self.clip, self.clip, out=self.w_jk)
            np.clip(self.w_ik, -self.clip, self.clip, out=self.w_ik)
            ne = int(np.count_nonzero(d))
            self.upd["out_events"] += ne
            self.upd["out_writes"] += ne * (yb.size + x.size)
            nh = int(dj.sum())
            self.upd["hid_events"] += nh
            self.upd["hid_writes"] += nh * sign_i.size
            self.upd["samples"] += 1

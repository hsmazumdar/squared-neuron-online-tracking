#!/usr/bin/env python3
"""Bit-exact fixed-point reference for the Papilio Pro squared-input NLMS cores.

Three algorithms (float definitions: /workspace/snn_online_v4/oadapt4.py, exp04):
  sq   : original squared NLMS (run_squared): single normaliser gn = 1+||x||^2+sum p2^2+||x||^2 sum s^2
  dual : dual-normalised squared NLMS = exp04 'tworate' with P=1 (run_tworate): coefficients c,v,a use
         gc = 1+||x||^2+sum p2^2 and mu_a; projections W use gw = gc+||x||^2 sum s^2 and mu_w
  fq   : full-quadratic NLMS on phi=[1,x,x_i x_j (i<=j)] (153 features) (run_fq)
  shared_sep (ALGO_ID 4, added 30 Dec 2026 IST): exp08 shared-denominator control (oadapt8.run_family mode='shared'):
         ONE normaliser G = sq's gn, separate steps: c,v,a += mu_a e/G (1,x,p^2); W_j += mu_w e/G s_j x.
         One RECIP per update; the reciprocal r and exponent E are reused for both steps. mu_a = mu_w gives sq bit-exactly.
The 1e-8 'eps' of the float code is dropped: every normaliser is >= 1.0 so eps is below one LSB.

Number format (all registers): signed WD-bit two's complement, F = WD-8 fraction bits (range +-128).
Accumulator: AW = 2*WD+8 bits, fraction 2F.  Every stored value = sat_WD(round_half_up(acc >> sh)).
Reciprocal (RECIP op, cost documented in README): G = acc (>= 1.0), L = msb index, mantissa M (Q1.16,
floor), r0 = LUT64[(M>>10)&63] = floor(2^23/(129+2 idx)) (Q0.16), one Newton step
t = (M r0)>>16, r1 = (r0 (2^17 - t))>>16, E = L-2F (clamped >= 0); stored r = r1 << (FR-16), FR = WD-2.
1/G = r * 2^-(FR+E); the step is stored with shift FR+E (ST with useE).

Two implementations are kept and cross-checked bit-exactly:
  * Program/ISA interpreter (Python ints) - identical microprogram to the RTL ROM; generates test vectors
  * Direct numpy int64 model (vectorised per sample, with an overflow guard) - used for long streams
"""
import os, sys, math, json
import numpy as np

D = 16
IU = np.triu_indices(D)
OP_END, OP_MAC, OP_LDA, OP_ST, OP_RECIP = 0, 1, 2, 3, 4

class Cfg:
    def __init__(self, WD=32, F=None):
        self.WD = WD; self.F = WD - 8 if F is None else F; self.FR = WD - 2; self.AW = 2 * WD + 8
        self.MAX = (1 << (WD - 1)) - 1; self.MIN = -(1 << (WD - 1))
    def q(self, x):   # float -> fixed (round half up, saturate)
        v = np.floor(np.asarray(x, float) * (1 << self.F) + 0.5)
        return np.clip(v, self.MIN, self.MAX).astype(np.int64)
    def f(self, v): return np.asarray(v, float) / (1 << self.F)

LUT = [(1 << 23) // (129 + 2 * i) for i in range(64)]

def recip(G, cfg):
    """G: python int, acc value (fraction 2F), must be >= 1.0. returns (r, E)."""
    assert G >= (1 << (2 * cfg.F)), "normaliser below 1.0"
    L = G.bit_length() - 1
    M = G >> (L - 16) if L >= 16 else G << (16 - L)
    idx = (M >> 10) & 63; r0 = LUT[idx]
    t = (M * r0) >> 16; r1 = (r0 * ((2 << 16) - t)) >> 16
    E = max(L - 2 * cfg.F, 0)
    return r1 << (cfg.FR - 16), E

# ------------------------------------------------------------------ register map
R_X, R_Y, R_ONE, R_MU, R_MUW, R_YHAT, R_E, R_XX, R_SS, R_ME, R_ST, R_MEW, R_SW, R_RC, R_RW = 0, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29
BASE = 32

def regmap(algo, k=2):
    m = {}
    if algo in ("sq", "dual", "shared_sep"):
        m["c"] = BASE; m["v"] = BASE + 1; m["a"] = BASE + 1 + D; m["W"] = m["a"] + k
        m["p"] = m["W"] + k * D; m["p2"] = m["p"] + k; m["s"] = m["p2"] + k; m["u"] = m["s"] + k
        m["state"] = (BASE, m["p"])            # [lo, hi): c, v, a, W
        m["n_regs"] = m["u"] + k
    else:
        m["th"] = BASE; m["phi"] = BASE + 1 + D + len(IU[0])
        m["state"] = (BASE, m["phi"]); m["n_regs"] = m["phi"] + len(IU[0])
    return m

# ------------------------------------------------------------------ program builder
class Prog:
    def __init__(self): self.ins = []
    def mac(self, a, b, clr=False, neg=False): self.ins.append((OP_MAC, int(clr), int(neg), 0, 0, a, b, 0))
    def lda(self, a, clr=False, neg=False): self.ins.append((OP_LDA, int(clr), int(neg), 0, 0, a, 0, 0))
    def st(self, d, imm=0, useE=False): self.ins.append((OP_ST, 0, 0, int(useE), imm, 0, 0, d))
    def recip(self, d): self.ins.append((OP_RECIP, 0, 0, 0, 0, 0, 0, d))
    def end(self): self.ins.append((OP_END, 0, 0, 0, 0, 0, 0, 0))
    def encode(self):
        out = []
        for op, clr, neg, ue, imm, a, b, d in self.ins:
            assert -16 <= imm < 16 and max(a, b, d) < 512
            w = (op << 37) | (clr << 36) | (neg << 35) | (ue << 34) | ((imm & 31) << 29) | (a << 20) | (b << 11) | (d << 2)
            out.append(f"{w:010x}")
        return out
    def counts(self):
        c = {}
        for i in self.ins: c[i[0]] = c.get(i[0], 0) + 1
        return c

def build(algo, cfg, k=2):
    m = regmap(algo, k); P = Prog(); x = lambda i: R_X + i
    sh_st = cfg.FR - cfg.F
    if algo in ("sq", "dual", "shared_sep"):
        c, v, a, W, p, p2, s, u = m["c"], m["v"], m["a"], m["W"], m["p"], m["p2"], m["s"], m["u"]
        for j in range(k):                                  # p_j = w_j . x
            for i in range(D): P.mac(W + j * D + i, x(i), clr=(i == 0))
            P.st(p + j)
        for j in range(k): P.mac(p + j, p + j, clr=True); P.st(p2 + j)
        P.lda(c, clr=True)
        for i in range(D): P.mac(v + i, x(i))
        for j in range(k): P.mac(a + j, p2 + j)
        P.st(R_YHAT)
        P.lda(R_Y, clr=True); P.lda(R_YHAT, neg=True); P.st(R_E)
        for i in range(D): P.mac(x(i), x(i), clr=(i == 0))
        P.st(R_XX)
        for j in range(k): P.mac(a + j, p + j, clr=True); P.st(s + j, imm=-1)       # s = 2 a p
        for j in range(k): P.mac(s + j, s + j, clr=(j == 0))
        P.st(R_SS)
        def gc_acc():
            P.lda(R_ONE, clr=True); P.lda(R_XX)
            for j in range(k): P.mac(p2 + j, p2 + j)
        if algo == "sq":
            gc_acc(); P.mac(R_SS, R_XX); P.recip(R_RC)
            P.mac(R_MU, R_E, clr=True); P.st(R_ME); P.mac(R_ME, R_RC, clr=True); P.st(R_ST, imm=sh_st, useE=True)
            stw = R_ST
        elif algo == "shared_sep":          # one shared denominator G, one RECIP; E stays latched for both steps
            gc_acc(); P.mac(R_SS, R_XX); P.recip(R_RC)
            P.mac(R_MU, R_E, clr=True); P.st(R_ME); P.mac(R_ME, R_RC, clr=True); P.st(R_ST, imm=sh_st, useE=True)
            P.mac(R_MUW, R_E, clr=True); P.st(R_MEW); P.mac(R_MEW, R_RC, clr=True); P.st(R_SW, imm=sh_st, useE=True)
            stw = R_SW
        else:
            gc_acc(); P.recip(R_RC)
            P.mac(R_MU, R_E, clr=True); P.st(R_ME); P.mac(R_ME, R_RC, clr=True); P.st(R_ST, imm=sh_st, useE=True)
            gc_acc(); P.mac(R_SS, R_XX); P.recip(R_RW)
            P.mac(R_MUW, R_E, clr=True); P.st(R_MEW); P.mac(R_MEW, R_RW, clr=True); P.st(R_SW, imm=sh_st, useE=True)
            stw = R_SW
        P.lda(c, clr=True); P.lda(R_ST); P.st(c)
        for i in range(D): P.lda(v + i, clr=True); P.mac(R_ST, x(i)); P.st(v + i)
        for j in range(k): P.lda(a + j, clr=True); P.mac(R_ST, p2 + j); P.st(a + j)
        for j in range(k):
            P.mac(stw, s + j, clr=True); P.st(u + j)
            for i in range(D): P.lda(W + j * D + i, clr=True); P.mac(u + j, x(i)); P.st(W + j * D + i)
    else:
        th, phi = m["th"], m["phi"]; nq = len(IU[0])
        for q in range(nq): P.mac(x(IU[0][q]), x(IU[1][q]), clr=True); P.st(phi + q)
        P.lda(th, clr=True)
        for i in range(D): P.mac(th + 1 + i, x(i))
        for q in range(nq): P.mac(th + 1 + D + q, phi + q)
        P.st(R_YHAT)
        P.lda(R_Y, clr=True); P.lda(R_YHAT, neg=True); P.st(R_E)
        P.lda(R_ONE, clr=True)
        for i in range(D): P.mac(x(i), x(i))
        for q in range(nq): P.mac(phi + q, phi + q)
        P.recip(R_RC)
        P.mac(R_MU, R_E, clr=True); P.st(R_ME); P.mac(R_ME, R_RC, clr=True); P.st(R_ST, imm=sh_st, useE=True)
        P.lda(th, clr=True); P.lda(R_ST); P.st(th)
        for i in range(D): P.lda(th + 1 + i, clr=True); P.mac(R_ST, x(i)); P.st(th + 1 + i)
        for q in range(nq): P.lda(th + 1 + D + q, clr=True); P.mac(R_ST, phi + q); P.st(th + 1 + D + q)
    P.end()
    return P, m

# ------------------------------------------------------------------ ISA interpreter (Python ints)
class Machine:
    def __init__(self, prog, cfg, n_regs=512):
        self.P = prog; self.cfg = cfg; self.R = [0] * n_regs; self.acc = 0; self.E = 0; self.nsat = 0
    def sat(self, v):
        c = self.cfg
        if v > c.MAX: self.nsat += 1; return c.MAX
        if v < c.MIN: self.nsat += 1; return c.MIN
        return v
    def run(self):
        c = self.cfg; R = self.R; lim = 1 << (c.AW - 1)
        for op, clr, neg, ue, imm, a, b, d in self.P.ins:
            if op == OP_END: break
            if op == OP_MAC or op == OP_LDA:
                t = R[a] * R[b] if op == OP_MAC else R[a] << c.F
                self.acc = (0 if clr else self.acc) + (-t if neg else t)
                assert -lim <= self.acc < lim, "accumulator overflow"
            elif op == OP_ST:
                sh = c.F + imm + (self.E if ue else 0)
                R[d] = self.sat((self.acc + (1 << (sh - 1))) >> sh)
            elif op == OP_RECIP:
                r, self.E = recip(self.acc, c); R[d] = r
        return R[R_YHAT]

def cycle_model(prog):
    """closed-form cycles per sample of the RTL multi-cycle FSM (validated in simulation)."""
    n = prog.counts(); n_recip = n.get(OP_RECIP, 0); n_other = sum(n.values()) - n_recip - 1
    return 4 * n_other + 7 * n_recip + 3   # MAC/LDA/ST 4, RECIP 7, END 3 cycles (counted while busy)

# ------------------------------------------------------------------ direct numpy int64 model
LIM = float(2 ** 62)
def _g(*terms):
    s = sum(float(np.sum(np.abs(np.asarray(t, float)))) for t in terms)
    if s >= LIM: raise OverflowError("int64 guard")

class Direct:
    """direct fixed-point model; state as int64 arrays. step(x_q, y_q) -> yhat_q"""
    def __init__(self, algo, cfg, init, mu, mu_w=None, k=2):
        self.algo, self.cfg, self.k = algo, cfg, k; self.mu = int(cfg.q(mu)); self.muw = None if mu_w is None else int(cfg.q(mu_w))
        self.s = {n: np.array(v, np.int64) for n, v in init.items()}; self.nsat = 0
        self.one = 1 << cfg.F
    def sat(self, v):
        c = self.cfg; v = np.asarray(v, np.int64); o = np.clip(v, c.MIN, c.MAX); self.nsat += int(np.sum(o != v)); return o
    def rs(self, acc, sh): return self.sat((np.asarray(acc, np.int64) + (1 << (sh - 1))) >> sh)
    def step(self, x, y):
        c = self.cfg; F = c.F; S = self.s; FR = c.FR
        x = np.asarray(x, np.int64)
        if self.algo in ("sq", "dual", "shared_sep"):
            W, a, v, cc = S["W"], S["a"], S["v"], int(S["c"])
            _g(np.abs(W) @ np.abs(x)); p = self.rs(W @ x, F); p2 = self.rs(p * p, F)
            _g(cc << F, v * x, a * p2); yh = int(self.rs((cc << F) + v @ x + a @ p2, F))
            e = int(self.rs((int(y) << F) - (yh << F), F))
            xx = int(self.rs(x @ x, F)); s = self.rs(a * p, F - 1); ss = int(self.rs(s @ s, F))
            gc = (self.one << F) + (xx << F) + int(p2 @ p2)
            def step_of(mu, G):
                r, E = recip(G, c); me = int(self.rs(mu * e, F)); return int(self.rs(me * r, FR + E))
            if self.algo == "sq":
                sa = sw = step_of(self.mu, gc + ss * xx)
            elif self.algo == "shared_sep":
                sa = step_of(self.mu, gc + ss * xx); sw = step_of(self.muw, gc + ss * xx)   # same G -> same (r, E)
            else:
                sa = step_of(self.mu, gc); sw = step_of(self.muw, gc + ss * xx)
            S["c"] = self.sat(cc + sa)          # == rs((c<<F)+(st<<F), F)
            S["v"] = self.sat(v + ((sa * x + (1 << (F - 1))) >> F))
            S["a"] = self.sat(a + ((sa * p2 + (1 << (F - 1))) >> F))
            u = self.rs(sw * s, F)
            S["W"] = self.sat(W + ((u[:, None] * x[None, :] + (1 << (F - 1))) >> F))
        else:
            th = S["th"]; phi = self.rs(x[IU[0]] * x[IU[1]], F); ph = np.concatenate([[0], x, phi])
            _g(th[1:] * ph[1:], int(th[0]) << F); yh = int(self.rs((int(th[0]) << F) + th[1:] @ ph[1:], F))
            e = int(self.rs((int(y) << F) - (yh << F), F))
            G = (self.one << F) + int(x @ x) + int(phi @ phi)
            r, E = recip(G, c); me = int(self.rs(self.mu * e, F)); st = int(self.rs(me * r, FR + E))
            upd = (st * ph + (1 << (F - 1))) >> F; upd[0] = st
            S["th"] = self.sat(th + upd)
        return yh
    def state_vec(self):
        S = self.s
        if self.algo == "fq": return S["th"].copy()
        return np.concatenate([[int(S["c"])], S["v"], S["a"], S["W"].ravel()]).astype(np.int64)

def load_machine(M, algo, cfg, init, mu, mu_w=None, k=2):
    m = regmap(algo, k); R = M.R
    R[R_ONE] = 1 << cfg.F; R[R_MU] = int(cfg.q(mu)); R[R_MUW] = int(cfg.q(mu_w if mu_w is not None else 0.0))
    for n, val in init_regs(algo, init, m).items(): R[n] = int(val)
    return m

def init_regs(algo, init, m):
    out = {}
    if algo == "fq":
        for i, v in enumerate(init["th"]): out[m["th"] + i] = v
    else:
        out[m["c"]] = int(init["c"])
        for i, v in enumerate(init["v"]): out[m["v"] + i] = v
        for i, v in enumerate(init["a"]): out[m["a"] + i] = v
        for i, v in enumerate(np.asarray(init["W"]).ravel()): out[m["W"] + i] = v
    return out

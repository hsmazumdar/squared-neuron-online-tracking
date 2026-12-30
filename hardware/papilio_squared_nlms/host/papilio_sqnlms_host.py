#!/usr/bin/env python3
"""papilio_sqnlms_host.py - replay bit-exact test vectors on the Papilio Pro and compare.

Workflow adapted from H. S. Mazumdar, SENA-stochastic-FPGA-learning, papilio_calibration_C1/host
(UART query / cycle-counter readout / software-vs-board comparison).

usage:  python papilio_sqnlms_host.py --port COM10 --vectors vectors/rotate_fast_sq_wd24/vectors.json
        [--n 2048] [--power-idle-w 0.xx --power-active-w 0.yy] [--out board_result_sq.json]
Requires: pip install pyserial numpy
"""
import argparse, json, time, struct, sys
import numpy as np
try:
    import serial
except ImportError:
    raise SystemExit("pip install pyserial")

F_CLK_HZ = 32_000_000

def w32(v): return struct.pack("<i", int(v))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", required=True); ap.add_argument("--vectors", required=True)
    ap.add_argument("--n", type=int, default=0, help="samples to replay (0 = all)")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--power-idle-w", type=float, default=None, help="measured board supply power, idle (W)")
    ap.add_argument("--power-active-w", type=float, default=None, help="measured board supply power while streaming (W)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    V = json.load(open(a.vectors)); N = len(V["x"]) if a.n <= 0 else min(a.n, len(V["x"]))
    ser = serial.Serial(a.port, a.baud, timeout=5); time.sleep(0.2); ser.reset_input_buffer()
    ser.write(b"V"); r = ser.read(5)
    if len(r) != 5 or r[0] != 0xA6: raise SystemExit(f"no/invalid version reply: {r!r}")
    print(f"board: algo_id={r[2]} WD={r[3]} F={r[4]}  vectors: algo={V['algo']} WD={V['WD']} F={V['F']}")
    if r[3] != V["WD"] or r[4] != V["F"]: raise SystemExit("bitstream word length does not match vectors")
    init = {int(k): v for k, v in V["init_regs"].items()}
    t0 = time.perf_counter()
    for addr in range(512):
        ser.write(b"W" + struct.pack("<H", addr) + w32(init.get(addr, 0)))
        if ser.read(1) != b"w": raise SystemExit(f"write ack missing at reg {addr}")
    t_init = time.perf_counter() - t0
    yh, cyc, bad = [], [], 0
    t0 = time.perf_counter()
    for t in range(N):
        ser.write(b"S" + b"".join(w32(v) for v in V["x"][t]) + w32(V["y"][t]))
        r = ser.read(9)
        if len(r) != 9 or r[0] != 0x44: raise SystemExit(f"bad reply at sample {t}: {r!r}")
        y, c = struct.unpack("<iI", r[1:9]); yh.append(y); cyc.append(c)
        if y != V["yhat"][t]:
            bad += 1
            if bad <= 5: print(f"  MISMATCH t={t} board={y} model={V['yhat'][t]}")
        if t % 256 == 0: print(f"  sample {t}/{N}  cycles={c}")
    t_stream = time.perf_counter() - t0
    st_bad = None
    if N == len(V["x"]):
        st_bad = 0
        for i, ev in enumerate(V["final_state"]):
            ser.write(b"R" + struct.pack("<H", V["state_lo"] + i)); r = ser.read(4)
            if struct.unpack("<i", r)[0] != ev: st_bad += 1
    sc = 2.0 ** -V["F"]; yc = np.array(V["y_clean"][:N])
    nrmse = float(np.sqrt(np.mean((np.array(yh) * sc - yc) ** 2)))
    cyc = np.array(cyc)
    res = dict(algo=V["algo"], WD=V["WD"], F=V["F"], scenario=V["scenario"], seed=V["seed"], samples=N,
               yhat_mismatches=bad, final_state_mismatches=st_bad,
               cycles_per_update_min=int(cyc.min()), cycles_per_update_max=int(cyc.max()),
               cycles_model=V["cycles_model"], core_us_per_update=float(cyc.mean() / F_CLK_HZ * 1e6),
               board_nrmse_vs_clean=nrmse, uart_wall_s_init=t_init, uart_wall_s_stream=t_stream,
               uart_wall_ms_per_sample=t_stream / N * 1e3)
    if a.power_idle_w is not None and a.power_active_w is not None:
        dP = a.power_active_w - a.power_idle_w
        res.update(power_idle_w=a.power_idle_w, power_active_w=a.power_active_w,
                   note_energy=("energy/update = (P_active - P_idle) * core time per update is only an upper-level "
                                "estimate: during streaming the core is busy a small fraction of the time; report the "
                                "raw powers and duty cycle alongside it"),
                   duty_cycle=float(cyc.mean() / F_CLK_HZ / (t_stream / N)),
                   est_dynamic_energy_per_update_J=float(dP * (t_stream / N)))
    print(json.dumps(res, indent=1))
    if a.out: json.dump(res, open(a.out, "w"), indent=1)
    ok = bad == 0 and (st_bad in (0, None)) and cyc.min() == cyc.max() == V["cycles_model"]
    print("BIT-EXACT PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()

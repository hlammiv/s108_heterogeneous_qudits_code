"""Control-error sensitivity of compiled SNAP-displacement circuits (round 23).

For stored circuits (recompile_joint/circuits/<piece>/L<N>.json) we perturb the controls and measure the increase of
the infidelity I = 1 - |Tr(T^dag P U P)|^2/d^2 on NC = 64 Fock levels (agrees with 120 to <1e-6 for these circuits):
  snap   : every SNAP phase on each of its 35 levels gets an independent N(0, s^2) error (rad)
  amp    : every displacement alpha -> alpha (1 + e), e ~ N(0, s^2)  (relative amplitude error)
  phase  : every displacement alpha -> alpha exp(i f), f ~ N(0, s^2)  (rad)
  scale  : systematic: all alpha -> alpha (1 + s)
Random models are averaged over NDRAW draws.  For small s the excess infidelity is quadratic, dI = c N s^2 per circuit
of N layers; we fit c (per layer) and report the error s* for which the excess per layer equals 3.8e-6, the hardware
error per layer that gives E <= 1e-2 per single-plaquette Trotter step (Sec. hardware).
Output: analysis/control_sensitivity.csv and .out.  Run from s108_qudits: python3 analysis/control_sensitivity.py"""
import csv, json, pathlib
import numpy as np
from scipy.linalg import expm

ROOT = pathlib.Path(__file__).resolve().parents[1]
CIRC = ROOT / "recompile_joint" / "circuits"
NC, D, NDRAW, PTARGET = 64, 27, 16, 3.8e-6
CASES = [("uconj", 20), ("uconj", 24), ("inv27", 30), ("MP", 24), ("MP", 44)]
SIG = {"snap": [1e-4, 3e-4, 1e-3, 3e-3, 1e-2], "amp": [1e-5, 3e-5, 1e-4, 3e-4, 1e-3],
       "phase": [1e-5, 3e-5, 1e-4, 3e-4, 1e-3], "scale": [1e-5, 3e-5, 1e-4, 3e-4, 1e-3]}
a = np.diag(np.sqrt(np.arange(1, NC)), 1).astype(complex); ad = a.conj().T


def infid(gates, T, rng=None, model=None, s=0.0):
    U = np.eye(NC, dtype=complex)
    for g in gates:
        if g["type"] == "snap":
            ph = np.zeros(NC); m = min(NC, len(g["phases"])); ph[:m] = g["phases"][:m]
            if model == "snap": ph[:m] += s * rng.standard_normal(m)
            U = np.exp(1j * ph)[:, None] * U
        else:
            x = complex(g["amplitude"]["re"], g["amplitude"]["im"])
            if model == "amp": x *= 1 + s * rng.standard_normal()
            elif model == "phase": x *= np.exp(1j * s * rng.standard_normal())
            elif model == "scale": x *= 1 + s
            U = expm(x * ad - np.conj(x) * a) @ U
    return 1 - abs(np.trace(T.conj().T @ U[:D, :D])) ** 2 / D ** 2


rows, summ = [], []
for piece, L in CASES:
    gates = json.load(open(CIRC / piece / f"L{L}.json"))["gates"]
    t = json.load(open(CIRC / piece / f"target_{piece}.json")); T = np.array(t["real"]) + 1j * np.array(t["imag"])
    I0 = infid(gates, T); rng = np.random.default_rng(1)
    for model, sigs in SIG.items():
        cs = []
        for s in sigs:
            vals = [infid(gates, T, rng, model, s) for _ in range(1 if model == "scale" else NDRAW)]
            dI = float(np.mean(vals)) - I0
            rows.append(dict(piece=piece, N=L, model=model, sigma=s, I0=I0, dI=dI, c=dI / (L * s * s)))
            if 1e-2 * 1 > dI > 30 * max(I0, 1e-12) * 0 and dI > 0: cs.append(dI / (L * s * s))
        # quadratic regime: use the points with dI <= 1e-2 and dI >= 1e-9 (above the numerical floor)
        sel = [r for r in rows if r["piece"] == piece and r["N"] == L and r["model"] == model and 1e-9 <= r["dI"] <= 1e-2]
        c = float(np.median([r["c"] for r in sel])) if sel else float("nan")
        summ.append((piece, L, model, I0, c, np.sqrt(PTARGET / c)))
        print(f"{piece:6} N={L:3d} {model:6} I0={I0:.2e}  dI/(N s^2) = {c:9.3g}   s* = {np.sqrt(PTARGET / c):.2e}", flush=True)
with open(ROOT / "analysis" / "control_sensitivity.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

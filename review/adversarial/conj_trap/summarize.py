"""Task 1 summary: per (target, L) F_his (stored, dim 35), his leakage, and the same circuit re-evaluated at dim 120
(SNAP phase 0 above level 34), plus #basis states with |V[sigma(a),a]|>0.98. usage: python -I summarize.py > task1_summary.txt"""
import json, pathlib, re
import numpy as np
from scipy.linalg import expm
HERE = pathlib.Path(__file__).resolve().parent
def tgt(name):
    t = json.load(open(HERE / "targets" / f"{name}.json")); return np.array(t["real"]) + 1j * np.array(t["imag"])
def V_of(d, dim):
    V = np.eye(dim, dtype=complex); a = np.diag(np.sqrt(np.arange(1, dim)), 1)
    for g in d["gates"]:
        if g["type"] == "snap":
            ph = np.zeros(dim); ph[:len(g["phases"])] = g["phases"]; V = np.exp(1j * ph)[:, None] * V
        else:
            xi = g["amplitude"]["re"] + 1j * g["amplitude"]["im"]; V = expm(xi * a.T - np.conj(xi) * a) @ V
    return V
rows = {}
for f in sorted((HERE / "circuits").glob("*.json")):
    m = re.match(r"(.+)_L(\d+)_s(\d+)\.json", f.name); name, L, s = m.group(1), int(m.group(2)), int(m.group(3))
    d = json.load(open(f)); T = tgt(name); sig = np.argmax(abs(T), 0)
    out = []
    for dim in (35, 120):
        V = V_of(d, dim); out += [(abs(np.trace(T.conj().T @ V[:27, :27])) / 27) ** 2, np.linalg.norm(V[27:, :27]) ** 2]
    V = V_of(d, 35); ngood = int(np.sum(abs(V[sig, np.arange(27)]) > 0.98))
    rows.setdefault((name, L), []).append((s, d["metadata"]["fidelity"], d["metadata"]["leakage"], *out, ngood))
print(f"{'target':9s} {'L':>3s} {'n':>3s} {'F_best':>9s} {'F_min':>9s} {'F_median':>9s} {'F_seed0':>9s} {'leak_s0':>8s} {'F120_best':>9s}  #seeds F>0.86")
for (name, L), r in sorted(rows.items()):
    F = np.array([x[1] for x in r]); s0 = [x for x in r if x[0] == 0][0]
    print(f"{name:9s} {L:3d} {len(r):3d} {F.max():9.6f} {F.min():9.6f} {np.median(F):9.6f} {s0[1]:9.6f} {s0[2]:8.2e} {max(x[5] for x in r):9.6f}  {int(np.sum(F > 0.86))}")
print("\nper seed: target L seed F_his(35) leak_his(35) F(120) leak(120) #|amp|>0.98")
for (name, L), r in sorted(rows.items()):
    for x in sorted(r): print(f"{name:9s} {L:3d} s{x[0]:<3d} {x[1]:.6f} {x[2]:.3e} {x[5]:.6f} {x[6]:.3e} {x[7]:2d}")

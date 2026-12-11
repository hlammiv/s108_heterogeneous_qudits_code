"""U_conj^-1 for free: invert each compiled circuit of the archive's "Calcolo coniugata" folder
(reverse the gate list, negate SNAP phases and displacement amplitudes) and score it against the
"calcolo inversa della coniugata" target. Writes plots/data-style rows to analysis/conj_inverse_from_circuits.csv.
Run: python3 -I analysis/conj_inverse_from_circuits.py "denis_data/Data and codes" """
import csv, json, pathlib, sys
import numpy as np
from scipy.linalg import expm

root = pathlib.Path(sys.argv[1])
src = root / "Calcolo_inversa" / "Calcolo coniugata"
tgt_dir = root / "Calcolo_inversa" / "calcolo inversa della coniugata"
t = json.loads(next(p for p in sorted(tgt_dir.rglob("target_*.json")) if ".ipynb_checkpoints" not in p.parts).read_text())
Uinv = np.array(t["real"]) + 1j * np.array(t["imag"]); N = Uinv.shape[0]
ts = json.loads(next(p for p in sorted(src.rglob("target_*.json")) if ".ipynb_checkpoints" not in p.parts).read_text())
Uc = np.array(ts["real"]) + 1j * np.array(ts["imag"])
print("targets are mutual inverses (up to phase):", abs(abs(np.trace(Uinv @ Uc)) - N) < 1e-8)

def mat(g, n, A):
    if g["type"] == "snap": return np.diag(np.exp(1j * np.asarray(g["phases"])))
    x = complex(g["amplitude"]["re"], g["amplitude"]["im"]); return expm(x * A.conj().T - np.conj(x) * A)

rows = []
for cf in sorted(src.rglob("circuit_*.json")):
    if ".ipynb_checkpoints" in cf.parts: continue
    c = json.loads(cf.read_text()); m = c["metadata"]
    if m.get("N") != N: continue
    n = c["gates"][0]["dim"]; A = np.diag(np.sqrt(np.arange(1, n)), 1).astype(complex)
    V = np.eye(n, dtype=complex)
    for g in reversed(c["gates"]):               # inverse circuit: reversed order, each gate inverted
        V = mat(g, n, A).conj().T @ V
    F = (abs(np.trace(Uinv.conj().T @ V[:N, :N])) / N) ** 2
    rows.append((m["n_layers"], F, float(np.linalg.norm(V[N:, :N]) ** 2), str(cf.parent.relative_to(root))))
rows.sort()
with open(pathlib.Path(__file__).resolve().parent / "conj_inverse_from_circuits.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["series", "n_gates", "fidelity", "leakage", "source"])
    for n, F, L, s in rows: w.writerow(["inv_conj", n, F, L, s])
for n, F, L, s in rows: print(f"  n={n:4d}  F={F:.6f}  leakage={L:.2e}   from {s}")

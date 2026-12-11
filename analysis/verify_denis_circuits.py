"""Recompute every compiled SNAP+D circuit in Denis's 'Data and codes' archive against its stored target.

For each folder holding circuit_*.json and target_*.json: rebuild the N_phys circuit from the stored gates,
take the N x N computational block V, and compute F = (|Tr(U^dag V)|/N)^2 (the compiler's definition) and the
leakage ||V_phys[N:, :N]||^2. Circuits whose metadata N differs from the folder's target are leftovers of earlier runs and are skipped
(the target file is always called target_su27.json, whatever its N). Writes analysis/denis_circuits.csv.
Run: python3 -I analysis/verify_denis_circuits.py "denis_data/Data and codes"
"""
import csv, json, pathlib, sys
import numpy as np
from scipy.linalg import expm

root = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(__file__).resolve().parent / "denis_circuits.csv"


def amp(a):
    if isinstance(a, dict): return complex(a.get("real", a.get("re")), a.get("imag", a.get("im")))
    if isinstance(a, (list, tuple)): return complex(a[0], a[1])
    if isinstance(a, str): return complex(a.replace(" ", ""))
    return complex(a)


def circuit(gates):
    n = gates[0]["dim"]
    A = np.diag(np.sqrt(np.arange(1, n)), 1).astype(complex)
    V = np.eye(n, dtype=complex)
    for g in gates:
        if g["type"] == "snap":
            V = np.exp(1j * np.asarray(g["phases"]))[:, None] * V
        else:
            x = amp(g["amplitude"]); V = expm(x * A.conj().T - np.conj(x) * A) @ V
    return V


rows = []
for cf in sorted(root.rglob("circuit_*.json")):
    if ".ipynb_checkpoints" in cf.parts: continue
    tf = sorted(cf.parent.glob("target_*.json"))
    rel = cf.parent.relative_to(root)
    if not tf:
        rows.append(dict(folder=str(rel), circuit=cf.name, status="no target")); continue
    c = json.loads(cf.read_text()); t = json.loads(tf[0].read_text())
    U = np.array(t["real"]) + 1j * np.array(t["imag"]); N = U.shape[0]
    if c.get("metadata", {}).get("N") not in (None, N):
        rows.append(dict(folder=str(rel), circuit=cf.name, target=tf[0].name, N=c["metadata"]["N"], status="stale (target has other N)")); continue
    Vp = circuit(c["gates"]); V = Vp[:N, :N]
    F = (abs(np.trace(U.conj().T @ V)) / N) ** 2
    m = c.get("metadata", {})
    rows.append(dict(folder=str(rel), circuit=cf.name, target=tf[0].name, N=N, N_phys=Vp.shape[0],
                     n_layers=m.get("n_layers"), F_recomputed=F, F_stored=m.get("fidelity"),
                     leakage=float(np.linalg.norm(Vp[N:, :N]) ** 2), unitary_target=bool(np.allclose(U @ U.conj().T, np.eye(N), atol=1e-8)),
                     status="ok" if m.get("fidelity") is None or abs(F - m["fidelity"]) < 1e-6 else "MISMATCH"))
keys = ["folder", "circuit", "target", "N", "N_phys", "n_layers", "F_recomputed", "F_stored", "leakage", "unitary_target", "status"]
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); [w.writerow(r) for r in rows]
from collections import Counter
print(len(rows), "circuits;", Counter(r["status"] for r in rows)); print("wrote", out)

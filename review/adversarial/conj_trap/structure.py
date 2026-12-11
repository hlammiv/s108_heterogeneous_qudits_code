"""Task 3: for plateau circuits, count basis states a with |V[sigma(a),a]| ~ 1, in his model (dim = his N_phys).
Reads archive circuits as data (run with python -I). usage: python -I structure.py [extra circuit JSON ...]"""
import json, pathlib, sys
import numpy as np
from scipy.linalg import expm
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]
ARCH = ROOT / "denis_data" / "Data and codes" / "Calcolo_inversa"
def tgt(name):
    t = json.load(open(HERE / "targets" / f"{name}.json")); return np.array(t["real"]) + 1j * np.array(t["imag"])
def circ(path):
    d = json.load(open(path)); V = None
    for g in d["gates"]:
        if g["type"] == "snap":
            M = np.diag(np.exp(1j * np.array(g["phases"])))
        else:
            n = g["dim"]; a = np.diag(np.sqrt(np.arange(1, n)), 1); xi = g["amplitude"]["re"] + 1j * g["amplitude"]["im"]
            M = expm(xi * a.T - np.conj(xi) * a)
        V = M if V is None else M @ V
    return V, d["metadata"]
def report(label, path, T):
    V, m = circ(path); N = 27; sig = np.argmax(abs(T), 0)
    amp = abs(V[sig, np.arange(N)])
    leak = np.sum(abs(V[N:, :N]) ** 2, 0)
    good = np.sum(amp > 0.98); F = (abs(np.trace(T.conj().T @ V[:N, :N])) / N) ** 2
    bad = np.where(amp <= 0.98)[0]
    # where do the bad inputs go?
    dest = {int(a): [(int(i), round(float(abs(V[i, a]) ** 2), 3)) for i in np.argsort(-abs(V[:, a]))[:3]] for a in bad}
    print(f"{label:42s} L={int(m['n_layers']):3d} dim={V.shape[0]} F={F:.6f} (25/27)^2={(25/27)**2:.6f} "
          f"#|amp|>0.98: {good:2d}  min/median amp {amp.min():.3f}/{np.median(amp):.4f}  leak_sum={leak.sum():.3f}")
    print(f"{'':42s} bad inputs a -> sigma(a): {[(int(a), int(sig[a])) for a in bad]}; top |V[i,a]|^2: {dest}")
    tr_good = np.sum(V[sig, np.arange(N)][amp > 0.98]); print(f"{'':42s} sorted amps: {np.round(np.sort(amp), 3).tolist()}")
for sub, name in (("Calcolo coniugata", "conj"), ("calcolo inversa della coniugata", "inv_conj")):
    for L in ("20", "30", "40", "60", "70"):
        p = ARCH / sub / L / "circuit_su27.json"
        if p.exists(): report(f"archive {sub}/{L}", p, tgt(name))
for p in sys.argv[1:]:
    report("ours " + pathlib.Path(p).name, p, tgt(pathlib.Path(p).name.split("_L")[0]))

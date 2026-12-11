"""Independently verify every circuit in recompile_fft/circuits: rebuild the N_phys unitary from the gate
list (own SNAP/displacement code, scipy expm), take the N x N block, recompute F = (|Tr(U^dag V)|/N)^2
against the corrected target in targets/, and the leakage ||V[N:, :N]||^2.  Writes results.csv and
comparison.csv (vs Denis's plotted values in plots/data/fft_*.csv at the same depth).
Run: python3 -I recompile_fft/verify.py"""
import csv, json, pathlib
import numpy as np
from scipy.linalg import expm

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
DENIS = ROOT / "denis_data" / "Data and codes"
SERIES = {"fft_z3": ("fft_delta27", "fft_z3", "Calcolo_FFT_27/FFT_Z3"), "tw27": ("fft_delta27", "twiddle", "Calcolo_FFT_27/Twiddle Delta27"),
          "dft27": ("fft_delta27", "dft", "Calcolo_FFT_27/dft delta 27"), "phi27": ("fft_delta27", "phase", None),
          "tw54": ("fft_delta54", "twiddle", "Calcolo_FFT_54/twiddle_54_ft"), "H_bhi": ("fft_delta54", "dft", "Calcolo_FFT_54/dft (on ququart: Hadamard)"),
          "U": ("fft_sigma108", "twiddle_U", "Calcolo_FFT_108/twiddle_108_u_gate"), "V": ("fft_sigma108", "twiddle_V", "Calcolo_FFT_108/twiddle_108_v_gate"),
          "Vbar": ("fft_sigma108", "twiddle_Vinv", "Calcolo_FFT_108/twiddle_108_v_inverse_gate"), "H_blo": ("fft_sigma108", "dft", "Calcolo_FFT_108/dft ququart gate hadamard")}


def unitary(gates):
    n = gates[0]["dim"]
    A = np.diag(np.sqrt(np.arange(1, n)), 1).astype(complex)
    V = np.eye(n, dtype=complex)
    for g in gates:
        if g["type"] == "snap":
            V = np.exp(1j * np.asarray(g["phases"]))[:, None] * V
        else:
            x = complex(g["amplitude"]["re"], g["amplitude"]["im"])
            V = expm(x * A.conj().T - np.conj(x) * A) @ V
    return V


def fid(U, Vp):
    N = U.shape[0]; V = Vp[:N, :N]
    return (abs(np.trace(U.conj().T @ V)) / N) ** 2, float(np.linalg.norm(Vp[N:, :N]) ** 2)


def target(name):
    t = json.load(open(HERE / "targets" / f"{name}.json")); return np.array(t["real"]) + 1j * np.array(t["imag"])


plotted = {}
for f in (ROOT / "plots" / "data").glob("fft_*.csv"):
    for r in csv.DictReader(l for l in open(f) if not l.startswith("#")):
        plotted[(f.stem, r["series"], int(r["n_gates"]))] = float(r["fidelity"])

# Denis's own circuits (JSON data only), keyed by (folder, n_layers), for F against the corrected target
denis_circ = {}
for name, (_, _, folder) in SERIES.items():
    if not folder: continue
    for cf in (DENIS / folder).rglob("circuit_*.json"):
        if ".ipynb_checkpoints" in cf.parts: continue
        c = json.loads(cf.read_text()); m = c.get("metadata", {})
        if m.get("N") != target(name).shape[0]: continue
        denis_circ.setdefault((name, m["n_layers"]), c["gates"])

rows = []
for cf in sorted((HERE / "circuits").glob("*/L*.json")):
    name = cf.parent.name; c = json.loads(cf.read_text()); m = c["metadata"]; U = target(name)
    Vp = unitary(c["gates"]); F, leak = fid(U, Vp)
    L = m["n_layers"]; plot, series, _ = SERIES[name]
    dF = None
    if (name, L) in denis_circ:
        dF = fid(U, unitary(denis_circ[(name, L)]))[0]
    rows.append(dict(series=f"{plot}/{series}", n_gates=L, fidelity=F, target_name=name, F_compiler=m.get("fidelity"),
                     leakage=leak, N=U.shape[0], N_phys=Vp.shape[0], wall_sec=m.get("wall_sec"),
                     denis_plotted_F=plotted.get((plot, series, L)), denis_circuit_F_vs_corrected_target=dF,
                     check="ok" if m.get("fidelity") is None or abs(F - m["fidelity"]) < 1e-8 else "MISMATCH"))
rows.sort(key=lambda r: (r["series"], r["n_gates"]))
keys = list(rows[0].keys())
with open(HERE / "results.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
for r in rows:
    d = r["denis_plotted_F"]; dc = r["denis_circuit_F_vs_corrected_target"]
    print(f"{r['series']:28s} {r['target_name']:6s} L={r['n_gates']:4d}  F={r['fidelity']:.6f}  1-F={1-r['fidelity']:.2e}  leak={r['leakage']:.1e}  "
          f"Denis_plotted={'%.6f' % d if d is not None else '   -    '}  Denis_circ_vs_corr={'%.4f' % dc if dc is not None else '  -   '}  {r['check']}")
print(len(rows), "circuits;", sum(r["check"] == "ok" for r in rows), "ok")

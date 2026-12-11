"""Independent check of an optimized circuit (params .npy from any compiler mode in this folder).
usage: python verify_params.py PIECE L PARAMS.npy [PIECE L PARAMS.npy ...]
Exports the params to Denis's gate-list JSON (circuit_io.to_denis_json), rebuilds the cavity unitary with
analysis/resources/derive_costs.circuit_matrix (its own eigen-decomposed displacement, self-tested against expm) at 120 and
200 levels, and compares with the target derive_costs builds from the group tables (analysis/s108.py), not targets.py.
Reports per block: F = |Tr(T^dag V)|^2/27^2, leakage out of the 27 levels, unitarity of the 27x27 block
(singular values), and max |V - e^{i phi} T| entry."""
import io, json, runpy, sys, contextlib
from pathlib import Path
import numpy as np
from circuit_io import to_denis_json

HERE = Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):
    DC = runpy.run_path(str(HERE.parent / "analysis/resources/derive_costs.py"), run_name="verify")
NAME = {"MP": "MP", "MQ": "MQ", "MR": "MR", "inv27": "INV27", "FFT_Z3": "FFT_Z3", "cuconj": "CUCONJ", "uconj": "UCONJ",
        "DFT27": "DFT27", "T27": "T27", "LV": "LV", "LVB": "LVB", "LU": "LU", "tw54": "T54"}

args = sys.argv[1:]
for i in range(0, len(args), 3):
    piece, L, f = args[i], int(args[i + 1]), args[i + 2]
    p = np.load(f); nb = 4 if piece == "cuconj" else 1
    js = json.loads(json.dumps(to_denis_json(p, nb, L, {})))            # round-trip through the JSON format
    gl = js["gates_b"] if nb > 1 else [js["gates"]]
    Ts = DC["CUCONJ_BLOCKS"] if piece == "cuconj" else [DC["PIECES"][NAME[piece]]]
    for n in (120, 200):
        Vs = [DC["circuit_matrix"](g, n=n, cols=27) for g in gl]
        ov = sum(np.trace(T.conj().T @ V[:27]) for T, V in zip(Ts, Vs)) / (27 * nb); ph = np.angle(ov)
        leak = max(1 - np.linalg.norm(V[:27]) ** 2 / 27 for V in Vs)
        sv = np.concatenate([np.linalg.svd(V[:27], compute_uv=False) for V in Vs])
        dev = max(np.abs(V[:27] - np.exp(1j * ph) * T).max() for T, V in zip(Ts, Vs))
        print(f"{piece:7s} L={L:3d} n={n:3d}  1-F={1 - abs(ov) ** 2:.3e}  leak={leak:.1e}  "
              f"sv(27x27) in [{sv.min():.8f}, {sv.max():.8f}]  max|V-e^(i phi)T|={dev:.1e}   {Path(f).name}", flush=True)

"""Build the corrected FFT stage targets (the `fixed` config of analysis/uf_assembly_check.py) and
export them in Denis's target JSON format (real/imag/metadata.N) to recompile_fft/targets/.

Run from s108_qudits:  python3 -I recompile_fft/make_targets.py
Register a = 9p+3q+r on |a>_27, b = 2*b_hi + b_lo on |b>_4.  F = DFT_3 with w^{+jk}, V = F/i.
All 27-dim stages are exported as bare 27x27 unitaries, as Denis compiled them (his targets are 27x27;
the control on b is applied outside the single-mode gate).
"""
import itertools, json, pathlib, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
from s108 import w, F, V   # noqa: E402

OUT = ROOT / "recompile_fft" / "targets"
DENIS = ROOT / "denis_data" / "Data and codes"
I3 = np.eye(3)
PQR = list(itertools.product(range(3), repeat=3))


def perm27(fn):
    P = np.zeros((27, 27), complex)
    for p, q, r in PQR:
        p2, q2, r2 = fn(p, q, r)
        P[9 * (p2 % 3) + 3 * (q2 % 3) + r2 % 3, 9 * p + 3 * q + r] = 1
    return P


def block27(sl, M9):
    U = np.eye(27, dtype=complex); U[sl, sl] = M9; return U


def kron(*a):
    out = np.eye(1)
    for x in a: out = np.kron(out, x)
    return out


def denis(folder):
    f = sorted((DENIS / folder).glob("*/target_su27.json"))[0]
    m = json.loads(f.read_text()); return np.array(m["real"]) + 1j * np.array(m["imag"])


Hd = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
T = {
    # name: (matrix, description, Denis folder whose stored target it replaces/reproduces)
    "fft_z3": (-kron(F, F, I3), "FFT_Z3 = -(F x F) on (p,q) [Denis's target, correct]", "Calcolo_FFT_27/FFT_Z3"),
    "tw27": (perm27(lambda p, q, r: (p, q + p * r, r)), "T_D27 corrected: q -> q + p r", "Calcolo_FFT_27/Twiddle Delta27"),
    "dft27": (kron(I3, I3, F), "DFT_D27 corrected: F on r", "Calcolo_FFT_27/dft delta 27"),
    "phi27": (np.diag([w ** (2 * p * q * r) for p, q, r in PQR]), "Phi_D27 = diag w^{2pqr} (pure SNAP)", None),
    "tw54": (perm27(lambda p, q, r: (p, -q, -r if p == 0 else r)), "T_D54 corrected: q -> -q, r -> -r iff p=0", "Calcolo_FFT_54/twiddle_54_ft"),
    "U": (block27(slice(0, 9), perm27(lambda p, q, r: (p, r, -q))[0:9, 0:9]), "Lambda(U) block corrected: (q,r) -> (r,-q) iff p=0", "Calcolo_FFT_108/twiddle_108_u_gate"),
    "V": (block27(slice(9, 18), np.kron(1j * V, I3)), "Lambda(V) block corrected: iV = F on q iff p=1", "Calcolo_FFT_108/twiddle_108_v_gate"),
    "Vbar": (block27(slice(18, 27), np.kron(1j * V.conj(), I3)), "Lambda(Vbar) block corrected: i conj(V) = -conj(F) on q iff p=2", "Calcolo_FFT_108/twiddle_108_v_inverse_gate"),
    "H_bhi": (np.kron(Hd, np.eye(2)), "H on b_hi (Delta54 DFT) [Denis's target, correct]", "Calcolo_FFT_54/dft (on ququart: Hadamard)"),
    "H_blo": (np.kron(np.eye(2), Hd), "H on b_lo (Sigma108 DFT) [Denis's target, correct]", "Calcolo_FFT_108/dft ququart gate hadamard"),
}
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (U, desc, folder) in T.items():
        N = U.shape[0]
        assert np.allclose(U @ U.conj().T, np.eye(N))
        same = None
        if folder:
            D = denis(folder)
            same = bool(D.shape == U.shape and np.allclose(D, U))
            ov = (abs(np.trace(D.conj().T @ U)) / N) ** 2 if D.shape == U.shape else float("nan")
        print(f"{name:6s} N={N:2d}  equal to Denis's stored target: {same}  F(Denis target, ours)={ov if folder else float('nan'):.4f}  {desc}")
        json.dump({"metadata": {"N": N, "name": name, "desc": desc, "replaces": folder, "equal_to_denis": same},
                   "real": U.real.tolist(), "imag": U.imag.tolist()}, open(OUT / f"{name}.json", "w"))

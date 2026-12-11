"""Is each of Denis's stored stage targets the corrected target under a relabeling?
Tries every digit order of (p,q,r) (6) x trit sign flip per digit (8) as a basis permutation P on |a>_27,
combined with X, X^T, X^*, X^dag of the corrected target X, up to a global phase:  D == e^{i phi} P f(X) P^T.
Also compares spectra mod a global phase (a necessary condition for equality under ANY basis change).
Run: python3 -I recompile_fft/relabel_check.py"""
import itertools, json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_targets import T, denis

def relabel(perm, signs):
    P = np.zeros((27, 27))
    for d in itertools.product(range(3), repeat=3):
        e = [(signs[i] * d[perm[i]]) % 3 for i in range(3)]
        P[9 * e[0] + 3 * e[1] + e[2], 9 * d[0] + 3 * d[1] + d[2]] = 1
    return P

def eq_phase(A, B):
    k = np.argmax(np.abs(B)); 
    if abs(A.flat[k]) < 1e-9: return False
    ph = A.flat[k] / B.flat[k]
    return abs(abs(ph) - 1) < 1e-9 and np.allclose(A, ph * B, atol=1e-9)

def spec_match(A, B):
    ea, eb = np.sort_complex(np.round(np.linalg.eigvals(A), 8)), np.linalg.eigvals(B)
    for ph in np.exp(1j * np.angle(ea[0] / eb)):          # try aligning A's first eigenvalue to each of B's
        if np.allclose(np.sort_complex(np.round(ph * eb, 8)), ea, atol=1e-6): return True
    return False

fs = {"X": lambda X: X, "X^T": lambda X: X.T, "X^*": lambda X: X.conj(), "X^dag": lambda X: X.conj().T}
for name in ["tw27", "dft27", "tw54", "U", "V", "Vbar", "fft_z3"]:
    X, desc, folder = T[name]; D = denis(folder)
    hits = [(perm, s, fn) for perm in itertools.permutations(range(3)) for s in itertools.product((1, -1), repeat=3)
            for fn, f in fs.items() if eq_phase(D, (P := relabel(perm, s)) @ f(X) @ P.T)]
    sp = {fn: spec_match(D, f(X)) for fn, f in fs.items()}
    print(f"{name:6s} relabelings giving Denis's target: {len(hits):3d} {hits[:3]}   spectrum equal mod phase: {sp['X']} (conj: {sp['X^*']})")

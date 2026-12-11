"""Targets for recompile_joint (compile side).  Built from analysis/s108.py matrices.

Each piece is a list of 27x27 blocks: one block = single-mode gate on |a>_27; four blocks = joint
gate sum_b |b><b| (x) U_b (shared displacements, b-dependent SNAPs).
Register a = 9p+3q+r labels h = w^p C^q E^r.

  uconj  : h -> V h V^-1                (P_sigma)
  cuconj : U_b = P_sigma^b, b = 0..3     (joint, 108)
  inv27  : h -> h^-1                     ((p,q,r) -> (2p+qr, 2q, 2r))
  LV     : Lambda(V) block, iV = F on q iff p = 1
  LVB    : Lambda(Vbar) block, i conj(V) = -conj(F) on q iff p = 2
  tw54   : T_D54: q -> -q, r -> -r iff p = 0
  LU     : Lambda(U) block: (q,r) -> (r,-q) iff p = 0
  MP, MQ, MR : left multiplication h -> w h, C h, E h (the U_x pieces controlled by p, q, r)
               = (p+1,q,r), (p,q+1,r), (p+q,q,r+1)
  DFT27  : I3 (x) I3 (x) F3 (F3 on r);  FFT_Z3: -F3 (x) F3 (x) I3;  T27: (p,q,r) -> (p, q+pr, r)
           (the corrected U_F stages, = analysis/resources/derive_costs.py PIECES)
python targets.py  checks them against the closed forms and the earlier target files.
"""
import itertools, json, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "analysis"))
from s108 import w, C, E, F, V, mp  # noqa: E402
I3 = np.eye(3)

PQR = list(itertools.product(range(3), repeat=3))
lab = lambda p, q, r: 9 * (p % 3) + 3 * (q % 3) + r % 3
H27 = [w ** p * mp(C, q) @ mp(E, r) for p, q, r in PQR]


def idx(M):
    m = [a for a in range(27) if np.allclose(H27[a], M)]
    assert len(m) == 1
    return m[0]


def perm(sig):
    P = np.zeros((27, 27), complex); P[sig, np.arange(27)] = 1; return P


def block27(sl, M9):
    U = np.eye(27, dtype=complex); U[sl, sl] = M9; return U


Vi = np.linalg.inv(V)
SIG_CONJ = [idx(V @ H27[a] @ Vi) for a in range(27)]
SIG_INV = [idx(np.linalg.inv(H27[a])) for a in range(27)]
P_CONJ = perm(SIG_CONJ)


def perm27(fn):
    return perm([lab(*fn(p, q, r)) for p, q, r in PQR])


TARGETS = {
    "uconj": [P_CONJ],
    "cuconj": [mp(P_CONJ, b) for b in range(4)],
    "inv27": [perm(SIG_INV)],
    "LV": [block27(slice(9, 18), np.kron(1j * V, np.eye(3)))],
    "LVB": [block27(slice(18, 27), np.kron(1j * V.conj(), np.eye(3)))],
    "tw54": [perm27(lambda p, q, r: (p, -q, -r if p == 0 else r))],
    "LU": [block27(slice(0, 9), perm27(lambda p, q, r: (p, r, -q))[0:9, 0:9])],
    "MP": [perm27(lambda p, q, r: (p + 1, q, r))],
    "MQ": [perm27(lambda p, q, r: (p, q + 1, r))],
    "MR": [perm27(lambda p, q, r: (p + q, q, r + 1))],
    # round 19: joint SNAP on two d=27 cavities, MP controlled by the value of digit p of a second |a>_27:
    # control levels with p = v get MP, the other 18 get the identity (shared displacements on the target cavity)
    "CMP": [perm27(lambda p, q, r: (p + 1, q, r)), np.eye(27, dtype=complex)],
    "DFT27": [np.kron(np.kron(I3, I3), F)],
    "FFT_Z3": [-np.kron(np.kron(F, F), I3)],
    "T27": [perm27(lambda p, q, r: (p, q + p * r, r))],
    # round 13: the |b>_4 pieces (run with SNAP_D=4): U^-1_{d=4} b -> -b, X4 b -> b+1, X4^2 b -> b+2, H on b_hi, H on b_lo
    "INV4": [np.eye(4)[[0, 3, 2, 1]]],
    "X4": [np.roll(np.eye(4), 1, axis=0)],
    "X4SQ": [np.roll(np.eye(4), 2, axis=0)],
    "Hbhi": [np.kron(np.array([[1, 1], [1, -1]]) / np.sqrt(2), np.eye(2))],
    "Hblo": [np.kron(np.eye(2), np.array([[1, 1], [1, -1]]) / np.sqrt(2))],
}

if __name__ == "__main__":
    load = lambda f: (lambda t: np.array(t["real"]) + 1j * np.array(t["imag"]))(json.load(open(ROOT / f)))
    same = lambda A, B: A.shape == B.shape and np.allclose(A, B)
    print("conj closed form w^{p+2qr} C^{2r} E^q:", SIG_CONJ == [lab(p + 2 * q * r, 2 * r, q) for p, q, r in PQR])
    print("inv  closed form w^{2p+qr} C^{2q} E^{2r}:", SIG_INV == [lab(2 * p + q * r, 2 * q, 2 * r) for p, q, r in PQR])
    sys.path.insert(0, str(ROOT / "compile_joint"))
    import targets as cj  # compile_joint/targets.py
    print("uconj == compile_joint uconj():", same(TARGETS["uconj"][0], cj.uconj()))
    print("cuconj == compile_joint controlled_uconj():", all(same(a, b) for a, b in zip(TARGETS["cuconj"], cj.controlled_uconj())))
    print("uconj == conj_trap/targets/inv_conj.json:", same(TARGETS["uconj"][0], load("review/adversarial/conj_trap/targets/inv_conj.json")))
    print("inv27 == recompile/target_inv.json:", same(TARGETS["inv27"][0], load("recompile/target_inv.json")))
    for k, f in (("LV", "V"), ("LVB", "Vbar"), ("tw54", "tw54"), ("LU", "U")):
        print(f"{k} == recompile_fft/targets/{f}.json:", same(TARGETS[k][0], load(f"recompile_fft/targets/{f}.json")))
    for k, M, nm in (("MP", w * np.eye(3), "w"), ("MQ", C, "C"), ("MR", E, "E")):
        print(f"{k} == left mult. by {nm}:", [idx(M @ H27[a]) for a in range(27)] == list(np.argmax(abs(TARGETS[k][0]), axis=0)))
    upto = lambda A, B: A.shape == B.shape and abs(abs(np.trace(A.conj().T @ B)) - len(A)) < 1e-8   # equal up to global phase
    DEN = ROOT / "denis_data" / "Data and codes"
    arch = {"MP": "Calcolo Multiplication gate/controlled by p", "MQ": "Calcolo Multiplication gate/controlle by q",
            "MR": "Calcolo Multiplication gate/controlled by r", "FFT_Z3": "Calcolo_FFT_27/FFT_Z3",
            "T27": "Calcolo_FFT_27/Twiddle Delta27", "DFT27": "Calcolo_FFT_27/dft delta 27"}
    for k, fo in arch.items():
        rel = sorted({upto(TARGETS[k][0], load(str(f.relative_to(ROOT)))) for f in (DEN / fo).rglob("target_*.json") if ".ipynb_checkpoints" not in f.parts})
        print(f"{k} == archive {fo}/*/target_*.json (up to phase):", rel)
    for k, f in (("DFT27", "dft27"), ("FFT_Z3", "fft_z3"), ("T27", "tw27")):
        print(f"{k} == recompile_fft/targets/{f}.json (up to phase):", upto(TARGETS[k][0], load(f"recompile_fft/targets/{f}.json")))
    print("  (archive T27/DFT27 targets are the uncorrected stages, see recompile_fft/; False expected there)")
    print("iV == F:", np.allclose(1j * V, F), "  i conj(V) == -conj(F):", np.allclose(1j * V.conj(), -F.conj()))
    for k, T in TARGETS.items():
        assert all(np.allclose(U @ U.conj().T, np.eye(len(U))) for U in T), k

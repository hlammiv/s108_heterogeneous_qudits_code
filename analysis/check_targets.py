"""Compare Denis's stored target unitaries with gates built from the group (analysis/s108.py).
Prints, for each archive gate, whether its target is a permutation and whether it equals our construction.
Run: python3 analysis/check_targets.py "denis_data/Data and codes" """
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from s108 import ELEMS, LABELS, index, V  # noqa: E402

root = pathlib.Path(sys.argv[1]).resolve()
D27 = [ELEMS[4 * a] for a in range(27)]
def perm_matrix(f, n):
    P = np.zeros((n, n)); [P.__setitem__((f(i), i), 1) for i in range(n)]; return P
lab27 = lambda M: LABELS[index(M)][0]
OURS = {
    "U_conj (h -> V h V^-1)": perm_matrix(lambda a: lab27(V @ D27[a] @ np.linalg.inv(V)), 27),
    "U_conj^-1": perm_matrix(lambda a: lab27(np.linalg.inv(V) @ D27[a] @ V), 27),
    "h -> h^-1 on Delta(27)": perm_matrix(lambda a: lab27(np.linalg.inv(D27[a])), 27),
    "s -> -s on Z4": perm_matrix(lambda b: (-b) % 4, 4),
    "s -> s+2 on Z4 (cdab)": perm_matrix(lambda b: (b + 2) % 4, 4),
    "(01)(23) on Z4 (badc)": perm_matrix(lambda b: b ^ 1, 4),
    "H on ququart (4x4 DFT)": np.array([[np.exp(2j*np.pi*j*k/4) for k in range(4)] for j in range(4)]) / 2,
}
seen = {}
for tf in sorted(root.rglob("target_*.json")):
    if ".ipynb_checkpoints" in tf.parts: continue
    gate = "/".join(tf.relative_to(root).parts[:2])
    t = json.loads(tf.read_text()); U = np.array(t["real"]) + 1j * np.array(t["imag"])
    seen.setdefault(gate, []).append(U)
for gate, Us in seen.items():
    U = Us[0]; same = all(np.allclose(U, X) for X in Us)
    absU = np.abs(U); isperm = np.allclose(absU.sum(0), 1) and np.allclose(np.sort(absU, 0)[-1], 1)
    hits = [k for k, M in OURS.items() if M.shape == U.shape and abs(abs(np.trace(M.conj().T @ U)) - U.shape[0]) < 1e-6]
    print(f"{gate:62s} N={U.shape[0]:2d} targets identical across depths: {same!s:5s} "
          f"monomial: {isperm!s:5s} equals (up to phase): {hits or '-'}")

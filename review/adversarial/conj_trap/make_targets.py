"""Build the two U_conj targets from analysis/s108.py, and check them against the coauthor's archive targets.
Run with: python3 -I make_targets.py   (archive JSON read as data only)
Writes targets/inv_conj.json (h -> V h V^-1, archive 'calcolo inversa della coniugata', = paper U_conj)
and targets/conj.json (h -> V^-1 h V, archive 'Calcolo coniugata'), in the coauthor's target JSON format."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "analysis"))
from s108 import ELEMS, LABELS, index, V  # noqa: E402
ARCH = ROOT / "denis_data" / "Data and codes" / "Calcolo_inversa"
D27 = [ELEMS[4 * a] for a in range(27)]
lab27 = lambda M: LABELS[index(M)][0]
def perm_matrix(f, n):
    P = np.zeros((n, n)); [P.__setitem__((f(i), i), 1) for i in range(n)]; return P
Vi = np.linalg.inv(V)
ours = {"inv_conj": perm_matrix(lambda a: lab27(V @ D27[a] @ Vi), 27),
        "conj": perm_matrix(lambda a: lab27(Vi @ D27[a] @ V), 27)}
# paper closed form: a=9p+3q+r -> omega^{p+2qr} C^{2r} E^q, i.e. label (p+2qr, 2r, q) mod 3
cf = perm_matrix(lambda a: 9 * ((a // 9 + 2 * ((a // 3) % 3) * (a % 3)) % 3) + 3 * ((2 * (a % 3)) % 3) + (a // 3) % 3, 27)
print("inv_conj == paper closed form:", np.allclose(cf, ours["inv_conj"]))
arch = {"inv_conj": ARCH / "calcolo inversa della coniugata" / "30" / "target_su27.json",
        "conj": ARCH / "Calcolo coniugata" / "30" / "target_su27.json"}
for name, M in ours.items():
    t = json.loads(arch[name].read_text()); U = np.array(t["real"]) + 1j * np.array(t["imag"])
    ov = abs(np.trace(M.T @ U)) / 27
    print(f"{name}: |Tr(ours^T archive)|/27 = {ov:.12f}; archive det = {np.linalg.det(U):.6f}")
    # store the archive matrix itself (exact target he used, incl. any SU phase)
    json.dump({"metadata": {"N": 27, "source": str(arch[name].relative_to(ROOT))},
               "real": U.real.tolist(), "imag": U.imag.tolist()}, open(HERE / "targets" / f"{name}.json", "w"))
print("conj == inv_conj^T:", np.allclose(ours["conj"], ours["inv_conj"].T))

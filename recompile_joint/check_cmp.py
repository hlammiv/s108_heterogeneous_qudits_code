"""Controlled piece L_omega controlled by the digit p (target CMP in targets.py): one joint circuit with shared
displacements and two SNAP phase sets, block 0 = L_omega (the nine control levels with p = v), block 1 = identity
(the other 18).  Supports Sec. VI of the paper ('In this case the controlled piece needs two more layers ...').

  python3 -I recompile_joint/check_cmp.py                 # evaluate circuits/CMP/L*.json at 120 Fock levels
  python3 -I recompile_joint/check_cmp.py --export DIR..  # first write circuits/CMP/L*.json from LM results (*_lm_params.npy)

The circuits were compiled on lenore (results_cmp -> results_cmp_lm, results_cmp_lm2, LM stage at 64 levels).
Prints, per depth, the infidelity of each block and of the uncontrolled L_omega (circuits/MP) at 120 levels."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "1")
import glob, json, pathlib, re, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from targets import TARGETS  # noqa: E402
from circuit_io import evaluate, evaluate_gates, to_denis_json  # noqa: E402

OUT = HERE / "circuits" / "CMP"
T = TARGETS["CMP"]

if "--export" in sys.argv:
    OUT.mkdir(exist_ok=True)
    for d in sys.argv[sys.argv.index("--export") + 1:]:
        for f in sorted(glob.glob(os.path.join(d, "CMP_L*_lm.json"))):
            r = json.load(open(f)); L = r["L"]; p = np.load(f.replace(".json", "_params.npy"))
            meta = {"target": "CMP", "source": "recompile_joint", "candidate": f"{os.path.basename(d)}:{os.path.basename(f)[:-5]}",
                    "stage": "lm", "N_loss": r["N_loss"], "fidelity_dim": 120}
            json.dump(to_denis_json(p, 2, L, meta), open(OUT / f"L{L}.json", "w"))

def block_infid(gates, Tb, L):
    F, leak, _ = evaluate_gates(gates, [Tb], L, 120)
    return 1 - F, leak

print(f"{'N':>3} {'I(ctrl block)':>14} {'I(identity block)':>18} {'I(uncontrolled MP)':>19}")
for f in sorted(OUT.glob("L*.json"), key=lambda x: int(x.stem[1:])):
    d = json.load(open(f)); L = d["metadata"]["n_layers"]
    i0, _ = block_infid(d["gates_b"][0], T[0], L); i1, _ = block_infid(d["gates_b"][1], T[1], L)
    mp = HERE / "circuits" / "MP" / f"L{L}.json"
    imp = block_infid(json.load(open(mp))["gates"], TARGETS["MP"][0], L)[0] if mp.exists() else float("nan")
    print(f"{L:>3} {i0:>14.2e} {i1:>18.2e} {imp:>19.2e}")

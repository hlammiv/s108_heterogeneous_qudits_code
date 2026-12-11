"""Compile a U_conj target with the coauthor's GuardLevelCompiler, his settings, only the seed varied.
usage: JAX_ENABLE_X64=1 python -I run_one.py TARGET L SEED   -> circuits/TARGET_L{L}_s{SEED}.json (his circuit format)
Settings = his run_su27.py: n_guard=8, lam_leak=2.0, lam_amp=0.02, iters_per_layer=150, final_adam_iters=2000,
lbfgs_iters=3000, verbose=True (verbose only prints). sd_compiler.py is an unmodified copy of his compiler."""
import os
os.environ["JAX_ENABLE_X64"] = "1"
import json, pathlib, sys, time
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sd_compiler import GuardLevelCompiler, SnapGate, circuit_matrix, gate_fidelity

name, L, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
t = json.load(open(HERE / "targets" / f"{name}.json"))
U = np.array(t["real"]) + 1j * np.array(t["imag"]); N = U.shape[0]
comp = GuardLevelCompiler(n_guard=8, lam_leak=2.0, lam_amp=0.02, n_layers=L, iters_per_layer=150,
                          final_adam_iters=2000, lbfgs_iters=3000, seed=seed, verbose=True)
t0 = time.time()
gates, info = comp.compile(U)
wall = time.time() - t0
Vp = circuit_matrix(gates); F = gate_fidelity(U, Vp[:N, :N])
out = {"metadata": {**{k: (float(v) if hasattr(v, "item") else v) for k, v in info.items()},
                    "N": N, "N_phys": Vp.shape[0], "seed": seed, "target": name, "wall_sec": wall},
       "gates": []}
for g in gates:
    if isinstance(g, SnapGate):
        out["gates"].append({"type": "snap", "phases": g.phases.tolist(), "dim": len(g.phases)})
    else:
        a = g.amplitude
        out["gates"].append({"type": "disp", "amplitude": {"re": a.real, "im": a.imag, "abs": abs(a), "arg": float(np.angle(a))}, "dim": g.dim})
d = HERE / "circuits"; d.mkdir(exist_ok=True)
json.dump(out, open(d / f"{name}_L{L}_s{seed}.json", "w"), indent=1)
print(f"DONE {name} L={L} seed={seed} F={F:.12f} leak={info['leakage']:.3e} wall={wall:.0f}s", flush=True)

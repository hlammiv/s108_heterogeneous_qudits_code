"""Compile one corrected FFT stage target at depth L with Denis's exact settings.
usage: JAX_ENABLE_X64=1 python run_one.py TARGET L      (TARGET = name of targets/TARGET.json)
Settings = his run_su27.py: GuardLevelCompiler(n_guard=8, lam_leak=2.0, lam_amp=0.02, n_layers=L,
iters_per_layer=150, final_adam_iters=2000, lbfgs_iters=3000, verbose=True, seed=SEED). His scripts do not pass a
seed, so the compiler default seed=0 is used (the SEED=42 in his metadata is only a label); same here.
Writes circuits/TARGET/L{L}.json in his circuit JSON format."""
import os
os.environ["JAX_ENABLE_X64"] = "1"
import json, pathlib, sys, time
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sd_compiler import GuardLevelCompiler, SnapGate, DisplacementGate, circuit_matrix, gate_fidelity

name, L, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
t = json.load(open(HERE / "targets" / f"{name}.json"))
U = np.array(t["real"]) + 1j * np.array(t["imag"]); N = U.shape[0]
comp = GuardLevelCompiler(n_guard=8, lam_leak=2.0, lam_amp=0.02, n_layers=L, iters_per_layer=150,
                          final_adam_iters=2000, lbfgs_iters=3000, verbose=True, seed=SEED)
t0 = time.time()
gates, info = comp.compile(U)
wall = time.time() - t0
Vp = circuit_matrix(gates); F = gate_fidelity(U, Vp[:N, :N])
out = {"metadata": {**{k: (float(v) if hasattr(v, "item") else v) for k, v in info.items()},
                    "N": N, "N_phys": Vp.shape[0], "seed": SEED, "target": name, "wall_sec": wall},
       "gates": []}
for g in gates:
    if isinstance(g, SnapGate):
        out["gates"].append({"type": "snap", "phases": g.phases.tolist(), "dim": len(g.phases)})
    else:
        a = g.amplitude
        out["gates"].append({"type": "disp", "amplitude": {"re": a.real, "im": a.imag, "abs": abs(a), "arg": float(np.angle(a))}, "dim": g.dim})
d = HERE / "circuits_seeds" / name; d.mkdir(parents=True, exist_ok=True)
json.dump(out, open(d / f"L{L}_s{SEED}.json", "w"), indent=1)
print(f"DONE {name} L={L} seed={SEED} F={F:.12f} stored={info['fidelity']:.12f} leak={info['leakage']:.2e} wall={wall:.0f}s", flush=True)

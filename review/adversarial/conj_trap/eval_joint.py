"""Task 2: evaluate compile_joint uconj/cuconj circuits in the coauthor's model.
Converts compile_joint params (real r, SNAP phases on N_a levels) to his gate list (SnapGate, DisplacementGate(dim)),
then F_his = (|Tr(U^dag V[:27,:27])|/27)^2 (joint: |sum_b Tr|/108, squared) and his leakage ||V[27:,:27]||_F^2
at dims 35 (=27+8, his GuardLevelCompiler n_guard=8; SNAP phases above level 34 dropped), native N_a, and 120.
Then re-polishes the dim-35 circuit with his phase-3 objective (pure F^2 infidelity, L-BFGS-B 3000 its) in dim 35,
and re-checks that result at dim 120 (phases 0 above 34).
usage: JAX_ENABLE_X64=1 python -I eval_joint.py  -> eval_joint.txt"""
import os
os.environ["JAX_ENABLE_X64"] = "1"
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from sd_compiler import SnapGate, DisplacementGate, circuit_matrix, GuardLevelCompiler
import jax.numpy as jnp
from scipy.optimize import minimize
t = json.load(open(HERE / "targets" / "inv_conj.json")); P = np.array(t["real"]) + 1j * np.array(t["imag"])
TB = [np.linalg.matrix_power(P, b) for b in range(4)]
CJ = ROOT / "compile_joint"

def load(fn, nc):
    p = np.load(CJ / fn); meta = json.load(open(CJ / fn.replace("_params.npy", ".json")))
    L = meta["L"]; Na = meta["N_a"]
    disp = p[:L]; th = p[L:].reshape(L + 1, nc, Na)
    return disp, th, Na, meta

def gates_for(disp, th_b, dim):
    ph = lambda v: np.concatenate([v[:dim], np.zeros(max(0, dim - len(v)))])
    g = [SnapGate(ph(th_b[0]))]
    for l, r in enumerate(disp):
        g += [DisplacementGate(complex(r, 0.0), dim), SnapGate(ph(th_b[l + 1]))]
    return g

def evaluate(disp, th, targets, dim):
    tr = 0; leak = 0; nb = len(targets)
    for b, T in enumerate(targets):
        V = circuit_matrix(gates_for(disp, th[:, b], dim))
        tr += np.trace(T.conj().T @ V[:27, :27]); leak += np.linalg.norm(V[27:, :27]) ** 2
    return (abs(tr) / (27 * nb)) ** 2, leak / nb

def his_polish(disp, th, targets, L):
    """his phase-3 objective at N_phys=35 (complex xi as in his param layout), single-mode targets only."""
    comp = GuardLevelCompiler(n_guard=8, n_layers=L, verbose=False)
    circ, fg = comp._build_fns(27, 35, L, 0.0, 0.0, jnp.array(targets[0]))
    p0 = np.concatenate([th[0, 0, :35]] + [np.concatenate([[disp[l], 0.0], th[l + 1, 0, :35]]) for l in range(L)])
    f = lambda q: (lambda v, g: (float(v), np.array(g)))(*fg(jnp.array(q)))
    res = minimize(f, p0, jac=True, method="L-BFGS-B", options={"maxiter": 3000, "ftol": 1e-20, "gtol": 1e-12})
    q = res.x; lp = q[35:].reshape(L, 37)
    xi = lp[:, 0] + 1j * lp[:, 1]
    def gl(dim):
        ph = lambda v: np.concatenate([v, np.zeros(dim - 35)])
        g = [SnapGate(ph(q[:35]))]
        for l in range(L): g += [DisplacementGate(xi[l], dim), SnapGate(ph(lp[l, 2:]))]
        return g
    out = {}
    for dim in (35, 120):
        V = circuit_matrix(gl(dim)); T = targets[0]
        out[dim] = ((abs(np.trace(T.conj().T @ V[:27, :27])) / 27) ** 2, np.linalg.norm(V[27:, :27]) ** 2)
    return out, np.abs(xi).max()

lines = []
def say(s): print(s, flush=True); lines.append(s)
say(f"{'circuit':34s} {'N_a':>4s} {'F_his@35':>10s} {'leak@35':>9s} {'F_his@N_a':>10s} {'F_his@120':>10s} {'leak@120':>9s}  maxr")
for L in (20, 24, 30):
    best_g10 = max(((json.load(open(f))["F_check"], f.name) for f in (CJ / "results").glob(f"uconj_g10_k4_w1_L{L}_s*.json")))[1]
    for fn, nc, targets in ((f"results_polish/uconj_g20_L{L}_params.npy", 1, [P]),
                            ("results/" + best_g10.replace(".json", "_params.npy"), 1, [P]),
                            (f"results_polish/cuconj_g20_L{L}_params.npy", 4, TB)):
        disp, th, Na, meta = load(fn, nc)
        F35, l35 = evaluate(disp, th, targets, 35); FN, _ = evaluate(disp, th, targets, Na); F120, l120 = evaluate(disp, th, targets, 120)
        say(f"{fn.split('/')[-1].replace('_params.npy',''):34s} {Na:4d} {F35:10.6f} {l35:9.2e} {FN:10.6f} {F120:10.6f} {l120:9.2e}  {abs(disp).max():.3f}")
        if nc == 1 and "polish" in fn:
            out, mx = his_polish(disp, th, targets, L)
            say(f"   -> re-polished with his phase-3 L-BFGS at dim 35: F_his@35={out[35][0]:.6f} leak@35={out[35][1]:.2e} "
                f"| same circuit @120: F={out[120][0]:.6f} leak={out[120][1]:.2e}  max|xi|={mx:.3f}")
open(HERE / "eval_joint.txt", "w").write("\n".join(lines) + "\n")

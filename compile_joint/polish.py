"""Stage 2: re-polish the best stage-1 (g=10) solution in a larger Fock space.

usage: python polish.py TARGET L [--g2 20] [--k2 4] [--lam2 0.1] [--lbfgs 4000] [--top 1]

Takes the stage-1 result(s) results/TARGET_g10_k4_w1_L{L}_s*.json with the best F_check,
pads the SNAP phases with zeros on the new levels (N_a: 37 -> 27+g2), and runs L-BFGS
with the wall penalty moved to the top k2 levels of the larger space.  Re-evaluated with
+30 levels (F_check) as before.  Output: results_polish/TARGET_g{g2}_L{L}.json
"""
import argparse, glob, json, os, time
import numpy as np
import jax.numpy as jnp
from scipy.optimize import minimize as sp_minimize
from targets import uconj, controlled_uconj, random_controlled
from joint_snap_compiler import JointSnapVariationalCompiler

ap = argparse.ArgumentParser()
ap.add_argument("target"); ap.add_argument("L", type=int)
ap.add_argument("--g1", type=int, default=10)
ap.add_argument("--g2", type=int, default=20)
ap.add_argument("--k2", type=int, default=4)
ap.add_argument("--lam2", type=float, default=0.1)
ap.add_argument("--lbfgs", type=int, default=4000)
ap.add_argument("--top", type=int, default=1)
ap.add_argument("--outdir", default="results_polish")
a = ap.parse_args()
T = {"uconj": lambda: [uconj()], "cuconj": controlled_uconj, "crand": random_controlled,
     "uconj_rand": lambda: [random_controlled()[0]]}[a.target]()
nc = len(T)

cands = []
for f in glob.glob(f"results/{a.target}_g{a.g1}_k4_w1_L{a.L}_s*.json"):
    r = json.load(open(f)); cands.append((r["F_check"], f))
cands.sort(reverse=True)
t0 = time.time()
c1 = JointSnapVariationalCompiler(n_guard=a.g1, n_ctrl=nc, n_layers=a.L, verbose=False)
c2 = JointSnapVariationalCompiler(n_guard=a.g2, n_ctrl=nc, n_layers=a.L, k_wall=a.k2,
                                  lam_wall=a.lam2, verbose=False)
c2._build(T)

def fn(p):
    val, g = c2._loss_vg(jnp.array(p))
    return float(val), np.array(g, dtype=np.float64)

best = None
for F1, f in cands[:a.top]:
    p1 = np.load(f.replace(".json", "_params.npy"))
    disp, th = c1.unpack(p1)
    th2 = np.zeros((a.L + 1, nc, c2.N)); th2[:, :, :c1.N] = th
    p2 = np.concatenate([disp.ravel(), th2.ravel()])
    res = sp_minimize(fn, p2, jac=True, method="L-BFGS-B",
                      options={"maxiter": a.lbfgs, "maxfun": 2 * a.lbfgs, "ftol": 1e-16, "gtol": 1e-12})
    d = c2.diagnostics(res.x, T)
    print(f"  from {os.path.basename(f)} F_check {F1:.6f} -> F {d['F_trunc']:.6f} "
          f"F_check {d['F_check']:.6f} leak {d['leak_check']:.2e}", flush=True)
    if best is None or d["F_check"] > best[0]["F_check"]:
        best = (d, res.x, f, F1)
d, p, f, F1 = best
os.makedirs(a.outdir, exist_ok=True)
tag = f"{a.target}_g{a.g2}_L{a.L}"
np.save(f"{a.outdir}/{tag}_params.npy", p)
out = dict(d, target=a.target, L=a.L, g2=a.g2, k2=a.k2, lam2=a.lam2, N_a=c2.N,
           from_file=os.path.basename(f), F_check_stage1=F1, elapsed=time.time() - t0)
json.dump(out, open(f"{a.outdir}/{tag}.json", "w"), indent=1)
print(f"DONE polish {tag}: F_check {F1:.6f} -> {d['F_check']:.6f}  leak {d['leak_check']:.2e} "
      f"t={out['elapsed']:.0f}s", flush=True)

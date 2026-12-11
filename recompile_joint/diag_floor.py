"""Diagnostic: is the ~1e-5 plateau the optimizer, the wall penalty, or the 35-level SNAP restriction?
usage: python diag_floor.py PIECE L SRC MODE [--iters 20000]
  MODE a: same loss as grow48 (N = 48, lam_wall = 0.01), long L-BFGS, log stop reason and gradient norm
  MODE b: as a with lam_wall = 0
  MODE c: as a with SNAP phases on all 48 levels (phases 35..47 start at 0)
Writes results_diag/PIECE_L{L}_{MODE}.json (+ _params.npy) with the 1-F trajectory (every 250 iterations) at N = 48 and
the final F at 120 levels (phases zero above the SNAP range)."""
import argparse, json, os, time
import numpy as np
import dualcomp
from targets import TARGETS

ap = argparse.ArgumentParser()
ap.add_argument("piece"); ap.add_argument("L", type=int); ap.add_argument("src"); ap.add_argument("mode", choices="abc")
ap.add_argument("--iters", type=int, default=20000)
a = ap.parse_args()
T = TARGETS[a.piece]; nb = len(T); L = a.L; t0 = time.time()
p = np.load(a.src)
if a.mode == "c":
    th = p[L:].reshape(L + 1, nb, 35)
    p = np.concatenate([p[:L], np.concatenate([th, np.zeros((L + 1, nb, 13))], axis=2).ravel()])
    dualcomp.N_PHYS = 48
lam = 0.0 if a.mode == "b" else 0.01
c = dualcomp.DualCompiler(T, L, dims=[48], lam_wall=lam)
ev = dualcomp.DualCompiler(T, L, dims=[48, 120], lam_wall=0.0)
inf0 = (1 - np.array(ev.fids(p))).tolist()
traj, it = [], [0]


def cb(x):
    it[0] += 1
    if it[0] % 250 == 0:
        traj.append((it[0], float(1 - ev.fids(x)[0]), time.time() - t0)); print(traj[-1], flush=True)


f = lambda x: (lambda v, g: (float(v), np.array(g, dtype=np.float64)))(*c.vg(dualcomp.jnp.array(x)))
res = dualcomp.minimize(f, p, jac=True, method="L-BFGS-B", callback=cb,
                        options={"maxiter": a.iters, "maxfun": 2 * a.iters, "ftol": 1e-16, "gtol": 1e-12})
inf = (1 - np.array(ev.fids(res.x))).tolist()
out = dict(piece=a.piece, L=L, src=a.src, mode=a.mode, lam_wall=lam, snap_levels=48 if a.mode == "c" else 35,
           inf_start={"48": inf0[0], "120": inf0[1]}, inf_end={"48": inf[0], "120": inf[1]}, loss=float(res.fun),
           nit=int(res.nit), nfev=int(res.nfev), message=str(res.message), gradnorm=float(np.linalg.norm(res.jac)),
           traj=traj, elapsed=time.time() - t0)
os.makedirs("results_diag", exist_ok=True); tag = f"results_diag/{a.piece}_L{L}_{a.mode}"
np.save(tag + "_params.npy", res.x); json.dump(out, open(tag + ".json", "w"), indent=1)
print("DONE", json.dumps({k: out[k] for k in ("mode", "inf_start", "inf_end", "nit", "message", "gradnorm", "elapsed")}), flush=True)

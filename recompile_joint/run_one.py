"""Stage 1: one random restart.  usage: python run_one.py PIECE L SEED [--adam 1500] [--lbfgs 3000]
Writes results/PIECE_L{L}_s{SEED}.json (+ _params.npy)."""
import argparse, json, os, time
import numpy as np
from targets import TARGETS
from dualcomp import DualCompiler, evaluate

ap = argparse.ArgumentParser()
ap.add_argument("piece"); ap.add_argument("L", type=int); ap.add_argument("seed", type=int)
ap.add_argument("--adam", type=int, default=1500); ap.add_argument("--lbfgs", type=int, default=3000)
ap.add_argument("--dims", default="35,64"); ap.add_argument("--lam_wall", type=float, default=1.0)
ap.add_argument("--outdir", default="results")
a = ap.parse_args()
T = TARGETS[a.piece]; t0 = time.time()
c = DualCompiler(T, a.L, dims=[int(x) for x in a.dims.split(",")], lam_wall=a.lam_wall)
p, hist = c.adam(c.init(a.seed), a.adam)
fa = np.array(c.fids(p)).tolist()
p, fun = c.lbfgs(p, a.lbfgs)
res = dict(piece=a.piece, L=a.L, seed=a.seed, stage=1, loss=fun, F_adam=fa, F_dims=np.array(c.fids(p)).tolist(),
           dims=c.dims, lam_wall=a.lam_wall, adam=a.adam, lbfgs=a.lbfgs)
for N in (35, 120):
    F, lk, Fl = evaluate(p, T, a.L, N); res[f"F{N}"] = F; res[f"leak{N}"] = lk; res[f"Flin{N}"] = Fl
res["elapsed"] = time.time() - t0
os.makedirs(a.outdir, exist_ok=True); tag = f"{a.piece}_L{a.L}_s{a.seed}"
np.save(f"{a.outdir}/{tag}_params.npy", p); json.dump(res, open(f"{a.outdir}/{tag}.json", "w"), indent=1)
print(f"DONE {tag} F35={res['F35']:.6f} F120={res['F120']:.6f} leak35={res['leak35']:.2e} t={res['elapsed']:.0f}s", flush=True)

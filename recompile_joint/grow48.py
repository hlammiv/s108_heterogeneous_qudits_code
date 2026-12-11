"""Depth growth (TB-03): start from the best stored circuit of PIECE at L0 (results_p48), insert L-L0 near-identity
layers (D(eps) S(0)) at random positions, and re-optimize with the real-cavity loss (single N, as polish48.py).
usage: python grow48.py PIECE L0 L SEED [--N 48] [--lam_wall 0.01] [--lbfgs 6000]
Writes results_g48/PIECE_L{L}_g{L0}s{SEED}.json (+ _params.npy)."""
import argparse, json, os, time
import numpy as np
from targets import TARGETS
from dualcomp import DualCompiler, evaluate
from circuit_io import N_PHYS

ap = argparse.ArgumentParser()
ap.add_argument("piece"); ap.add_argument("L0", type=int); ap.add_argument("L", type=int); ap.add_argument("seed", type=int)
ap.add_argument("--N", type=int, default=48); ap.add_argument("--lam_wall", type=float, default=0.01)
ap.add_argument("--lbfgs", type=int, default=6000); ap.add_argument("--outdir", default="results_g48")
ap.add_argument("--src", default=None, help="params .npy to grow from (default results_p48/PIECE_L{L0}_p48)")
a = ap.parse_args()
T = TARGETS[a.piece]; nb = len(T); t0 = time.time(); rng = np.random.default_rng(a.seed)
p0 = np.load(a.src or f"results_p48/{a.piece}_L{a.L0}_p48_params.npy")
r = list(p0[:a.L0]); th = list(p0[a.L0:].reshape(a.L0 + 1, nb, N_PHYS))
for _ in range(a.L - a.L0):
    j = int(rng.integers(0, len(r) + 1))
    r.insert(j, rng.normal(0, 1e-3)); th.insert(j + 1, np.zeros((nb, N_PHYS)))
p = np.concatenate([np.array(r), np.array(th).ravel()])
F0 = evaluate(p, T, a.L, 120)[0]
c = DualCompiler(T, a.L, dims=[a.N], lam_wall=a.lam_wall)
p, fun = c.lbfgs(p, a.lbfgs)
res = dict(src=a.src, piece=a.piece, L=a.L, L0=a.L0, seed=a.seed, stage="grow", N_loss=a.N, lam_wall=a.lam_wall, F120_start=F0)
for N in (35, 120):
    F, lk, Fl = evaluate(p, T, a.L, N); res[f"F{N}"] = F; res[f"leak{N}"] = lk; res[f"Flin{N}"] = Fl
res["elapsed"] = time.time() - t0
os.makedirs(a.outdir, exist_ok=True); tag = f"{a.piece}_L{a.L}_g{a.L0}s{a.seed}"
np.save(f"{a.outdir}/{tag}_params.npy", p); json.dump(res, open(f"{a.outdir}/{tag}.json", "w"), indent=1)
print(f"DONE {tag} F120 {F0:.6f} -> {res['F120']:.6f} t={res['elapsed']:.0f}s", flush=True)

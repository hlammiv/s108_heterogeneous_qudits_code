"""Run one (target, L, guard) compilation and dump a JSON result.

usage: python run_one.py TARGET L GUARD [--restarts R] [--batch B] [--adam A]
                         [--lbfgs I] [--polish K] [--seed S] [--init_r X] [--lr X]
TARGET: uconj (single mode, d=27), cuconj (joint, 27x4), crand (joint, Haar U_b),
        uconj_rand (single mode, Haar U_0 of crand: reference for crand).
"""
import argparse, json, os, time
import numpy as np
from targets import uconj, controlled_uconj, random_controlled
from joint_snap_compiler import JointSnapVariationalCompiler

ap = argparse.ArgumentParser()
ap.add_argument("target"); ap.add_argument("L", type=int); ap.add_argument("guard", type=int)
ap.add_argument("--restarts", type=int, default=16)
ap.add_argument("--batch", type=int, default=8)
ap.add_argument("--adam", type=int, default=4000)
ap.add_argument("--lbfgs", type=int, default=4000)
ap.add_argument("--polish", type=int, default=3)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--init_r", type=float, default=0.6)
ap.add_argument("--lr", type=float, default=0.02)
ap.add_argument("--lam_wall", type=float, default=1.0)
ap.add_argument("--k_wall", type=int, default=2)
ap.add_argument("--outdir", default="results")
a = ap.parse_args()

if a.target == "uconj":
    T = [uconj()]
elif a.target == "cuconj":
    T = controlled_uconj()
elif a.target == "crand":
    T = random_controlled()
elif a.target == "uconj_rand":
    T = [random_controlled()[0]]
else:
    raise SystemExit("unknown target")

comp = JointSnapVariationalCompiler(
    d_a=27, n_guard=a.guard, n_ctrl=len(T), n_layers=a.L, adam_iters=a.adam,
    lbfgs_iters=a.lbfgs, lr=a.lr, n_restarts=a.restarts, batch=a.batch,
    n_polish=a.polish, init_r=a.init_r, lam_wall=a.lam_wall, k_wall=a.k_wall,
    seed=a.seed, verbose=True)
print(f"target={a.target} L={a.L} guard={a.guard} N_a={comp.N} n_params={comp.n_params}",
      flush=True)
res = comp.compile(T)
os.makedirs(a.outdir, exist_ok=True)
tag = f"{a.target}_g{a.guard}_k{a.k_wall}_w{a.lam_wall:g}_L{a.L}_s{a.seed}"
np.save(os.path.join(a.outdir, tag + "_params.npy"), res.pop("params"))
res.update(vars(a)); res["N_a"] = comp.N; res["n_params"] = comp.n_params
with open(os.path.join(a.outdir, tag + ".json"), "w") as f:
    json.dump(res, f, indent=1)
print(f"DONE {tag}: F={res['F']:.6f} F_check={res['F_check']:.6f} "
      f"leak_check={res['leak_check']:.2e} max_r={res['max_r']:.3f} t={res['elapsed']:.0f}s",
      flush=True)

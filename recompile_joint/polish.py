"""Stage 2: re-polish the best TOP stage-1 restarts of (PIECE, L) with L-BFGS in a larger check space.
usage: python polish.py PIECE L [--top 2] [--dims 35,90] [--lam_wall 0.01] [--lam_mid X] [--mid_from 33] [--lbfgs 5000] [--tag p]
Ranks stage-1 restarts by F35 - max(0, F35 - F120 - 1e-3) (penalizing truncation exploitation).
Writes results_polish/PIECE_L{L}_{tag}.json (+ _params.npy) for the best polished one, keeping its seed."""
import argparse, glob, json, os, time
import numpy as np
from targets import TARGETS
from dualcomp import DualCompiler, evaluate

ap = argparse.ArgumentParser()
ap.add_argument("piece"); ap.add_argument("L", type=int)
ap.add_argument("--top", type=int, default=2); ap.add_argument("--dims", default="35,90")
ap.add_argument("--lam_wall", type=float, default=0.01); ap.add_argument("--lam_mid", type=float, default=0.0)
ap.add_argument("--mid_from", type=int, default=33); ap.add_argument("--lbfgs", type=int, default=5000)
ap.add_argument("--tag", default="p"); ap.add_argument("--indir", default="results"); ap.add_argument("--outdir", default="results_polish")
a = ap.parse_args()
T = TARGETS[a.piece]; t0 = time.time()
score = lambda r: r["F35"] - max(0.0, r["F35"] - r["F120"] - 1e-3)
cands = sorted(((score(json.load(open(f))), f) for d in a.indir.split(",") for f in glob.glob(f"{d}/{a.piece}_L{a.L}_s*.json")), reverse=True)
c = DualCompiler(T, a.L, dims=[int(x) for x in a.dims.split(",")], lam_wall=a.lam_wall, lam_mid=a.lam_mid, mid_from=a.mid_from)
best = None
for s1, f in cands[:a.top]:
    p, fun = c.lbfgs(np.load(f.replace(".json", "_params.npy")), a.lbfgs)
    r = dict(json.load(open(f)))
    for N in (35, 120):
        F, lk, Fl = evaluate(p, T, a.L, N); r[f"F{N}"] = F; r[f"leak{N}"] = lk; r[f"Flin{N}"] = Fl
    print(f"  {os.path.basename(f)}: score {s1:.6f} -> F35 {r['F35']:.6f} F120 {r['F120']:.6f} leak35 {r['leak35']:.2e}", flush=True)
    if best is None or score(r) > score(best[0]): best = (r, p, s1)
r, p, s1 = best
r.update(stage=2, polish_tag=a.tag, polish_dims=c.dims, polish_lam_wall=a.lam_wall, polish_lam_mid=a.lam_mid,
         polish_mid_from=a.mid_from, polish_lbfgs=a.lbfgs, score_stage1=s1, elapsed_polish=time.time() - t0)
os.makedirs(a.outdir, exist_ok=True); tag = f"{a.piece}_L{a.L}_{a.tag}"
np.save(f"{a.outdir}/{tag}_params.npy", p); json.dump(r, open(f"{a.outdir}/{tag}.json", "w"), indent=1)
print(f"DONE {tag} seed={r['seed']} F35={r['F35']:.6f} F120={r['F120']:.6f} leak35={r['leak35']:.2e} t={time.time()-t0:.0f}s", flush=True)

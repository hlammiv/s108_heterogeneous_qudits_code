"""Stage 3 (TB-03, physical scoring): re-polish existing circuits with the loss scored in the real cavity only.
usage: python polish48.py PIECE L [--top 3] [--N 48] [--lam_wall 0.01] [--lbfgs 5000]
Candidates: every stored circuit of (PIECE, L) in results/, results_polish/, results_cj/, ranked by F120.
Loss: 1 - F(N) + lam_wall * population in the top 4 of N levels (no 35-level term; N = 48 agrees with 120 to ~1%
in 1-F, checked on MP L=60). SNAP phases still act on the 35 levels of Denis's model only (zero above).
Writes results_p48/PIECE_L{L}_p48.json (+ _params.npy): the candidate with the best F120 after polishing."""
import argparse, glob, json, os, time
import numpy as np
from targets import TARGETS
from dualcomp import DualCompiler, evaluate

ap = argparse.ArgumentParser()
ap.add_argument("piece"); ap.add_argument("L", type=int)
ap.add_argument("--top", type=int, default=3); ap.add_argument("--N", type=int, default=48)
ap.add_argument("--lam_wall", type=float, default=0.01); ap.add_argument("--lbfgs", type=int, default=5000)
ap.add_argument("--outdir", default="results_p48"); ap.add_argument("--dirs", default="results,results_polish,results_cj")
a = ap.parse_args()
T = TARGETS[a.piece]; t0 = time.time()
cands = []
for d in a.dirs.split(","):
    for f in glob.glob(f"{d}/{a.piece}_L{a.L}_*.json"):
        r = json.load(open(f))
        if "F120" in r and os.path.exists(f.replace(".json", "_params.npy")): cands.append((r["F120"], f))
cands.sort(reverse=True)
c = DualCompiler(T, a.L, dims=[a.N], lam_wall=a.lam_wall)
best = None
for F0, f in cands[:a.top]:
    p, fun = c.lbfgs(np.load(f.replace(".json", "_params.npy")), a.lbfgs)
    r = dict(src=f, F120_before=F0)
    for N in (35, 120):
        F, lk, Fl = evaluate(p, T, a.L, N); r[f"F{N}"] = F; r[f"leak{N}"] = lk; r[f"Flin{N}"] = Fl
    print(f"  {os.path.basename(f)}: F120 {F0:.6f} -> {r['F120']:.6f} (F35 {r['F35']:.6f})", flush=True)
    if best is None or r["F120"] > best[0]["F120"]: best = (r, p)
r, p = best
r.update(piece=a.piece, L=a.L, stage=3, N_loss=a.N, lam_wall=a.lam_wall, lbfgs=a.lbfgs, n_cands=len(cands),
         elapsed=time.time() - t0)
os.makedirs(a.outdir, exist_ok=True); tag = f"{a.piece}_L{a.L}_" + ("p48" if a.outdir == "results_p48" else "p48b")
np.save(f"{a.outdir}/{tag}_params.npy", p); json.dump(r, open(f"{a.outdir}/{tag}.json", "w"), indent=1)
print(f"DONE {tag} F120 {r['F120_before']:.6f} -> {r['F120']:.6f} F35={r['F35']:.6f} t={r['elapsed']:.0f}s", flush=True)

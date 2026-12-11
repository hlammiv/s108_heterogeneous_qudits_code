"""Pick the best circuit per (piece, L) and write circuits/PIECE/L{L}.json (Denis's format) + results.csv.

Candidates: stage-1 restarts (results/), stage-2 polishes (results_polish/), Denis's compiler seeds for LV/LVB, the earlier
compile_joint circuits cut to Denis's 35 levels for uconj/cuconj (results_cj/, written by import_cj.py), and the N = 48
optimizations (polish48.py -> results_p48/, results_p48b/; grow48.py -> results_g48/, results_g48b/, results_g48c/, results_g56/ (--N 56); run_one.py --dims 48 ->
results_s48/).  Every candidate is re-scored here (circuit_io.evaluate) at 35 and 120 levels (SNAP phases 0 on levels >= 35).
Selection: max F_his@120, the physical cavity (120 agrees with 200 levels to 1e-6; review/adversarial/table1/VERDICT.md).
metadata.fidelity / metadata.leakage = the 120-level values; F_his35 / leak35 are kept as diagnostics.
Run from s108_qudits:  python3 -I recompile_joint/export.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "1")
import csv, glob, json, pathlib, sys
from collections import defaultdict
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from targets import TARGETS  # noqa: E402
from circuit_io import evaluate, evaluate_gates, to_denis_json, N_PHYS  # noqa: E402

cands = defaultdict(list)     # (piece, L) -> [(label, params)]
nrest = defaultdict(int)
for f in glob.glob(str(HERE / "results" / "*_s*.json")):
    r = json.load(open(f)); cands[(r["piece"], r["L"])].append((f"s{r['seed']}", np.load(f.replace(".json", "_params.npy"))))
    nrest[(r["piece"], r["L"])] += 1
for f in glob.glob(str(HERE / "results_polish" / "*.json")):
    r = json.load(open(f)); cands[(r["piece"], r["L"])].append((f"s{r['seed']}+polish_{r['polish_tag']}", np.load(f.replace(".json", "_params.npy"))))
# Denis's own compiler, other seeds (recompile_fft/circuits_seeds/, seed 1): gate-list candidates, same scoring
SEEDS = {"LV": "V", "LVB": "Vbar"}
for piece, nm in SEEDS.items():
    for f in glob.glob(str(HERE.parent / "recompile_fft" / "circuits_seeds" / nm / "L*_s*.json")):
        d = json.load(open(f)); L = int(d["metadata"]["n_layers"])
        cands[(piece, L)].append((f"denis_seed:{nm}/{os.path.basename(f)}", d["gates"]))
ncj = defaultdict(int)
for f in glob.glob(str(HERE / "results_cj" / "*.json")):      # import_cj.py: compile_joint circuits cut to 35 levels
    r = json.load(open(f)); cands[(r["piece"], r["L"])].append((f"compile_joint:{r['seed']}", np.load(f.replace(".json", "_params.npy"))))
    ncj[(r["piece"], r["L"])] += 1
N48 = ("results_p48", "results_p48b", "results_g48", "results_g48b", "results_g48c", "results_g56", "results_lm", "results_lm2", "results_lm3", "results_lm4", "results_lm5", "results_lm6u", "results_lm7p", "results_lm8p", "results_lm9p", "results_lm10p", "results_lm11p", "results_s48")   # optimized with the single-N = 48 loss
n48 = defaultdict(int)
for dname in N48:
    for f in glob.glob(str(HERE / dname / "*.json")):
        r = json.load(open(f)); cands[(r["piece"], r["L"])].append((f"{dname}:{os.path.basename(f)[:-5]}", np.load(f.replace(".json", "_params.npy"))))
        n48[(r["piece"], r["L"])] += 1

def score_all(item):
    (piece, L), cl = item
    T = TARGETS[piece]; sc = []
    for lab, p in cl:
        ev = evaluate_gates if isinstance(p, list) else evaluate
        F35, l35, _ = ev(p, T, L, 35); F120, l120, Fl = ev(p, T, L, 120)
        sc.append((lab, p, F35, l35, F120, l120, Fl))
    return (piece, L), sc


if __name__ == "__main__":
    import multiprocessing as mp
    with mp.Pool(int(os.environ.get("NPROC", "16"))) as pool:
        scored = dict(pool.map(score_all, sorted(cands.items(), key=lambda x: (x[0][0], x[0][1]))))
    rows = []
    for (piece, L), sc in sorted(scored.items()):
        T = TARGETS[piece]
        best = max(sc, key=lambda s: s[4])                      # max F at 120 levels
        lab, p, F35, l35, F120, l120, Fl = best
        meta = dict(target=piece, source="recompile_joint", candidate=lab, fidelity=F120, leakage=l120, fidelity_dim=120,
                    F_his120=F120, leak120=l120, F_his35=F35, leak35=l35, restarts=nrest[(piece, L)],
                    compile_joint_candidates=ncj[(piece, L)], n48_candidates=n48[(piece, L)])
        d = HERE / "circuits" / piece; d.mkdir(parents=True, exist_ok=True)
        if isinstance(p, list):     # a gate list from Denis's compiler: stored as is (dim 35)
            out = {"metadata": dict(meta, n_layers=L, N=27, N_phys=35, n_ctrl=1), "gates": p}
        else:
            out = to_denis_json(p, len(T), L, meta)
        json.dump(out, open(d / f"L{L}.json", "w"), indent=1)
        rows.append(dict(piece=piece, L=L, F_his120=F120, leak120=l120, F_his35=F35, leak35=l35, F_linear_check=Fl,
                         restarts=nrest[(piece, L)], best_seed=lab, compile_joint_candidates=ncj[(piece, L)],
                         n48_candidates=n48[(piece, L)], n_candidates=len(sc)))
        print(f"{piece:7s} L={L:3d}  F120={F120:.6f} F35={F35:.6f} leak120={l120:.2e}  {lab:40s} of {len(sc)}", flush=True)

    # targets next to the circuits (Denis's target JSON format) for analysis/resources/derive_costs.py; the joint piece
    # is written as the 108x108 matrix sum_b |b><b| (x) U_b in the basis index 4a+b used there.
    for piece in {r["piece"] for r in rows}:
        T = TARGETS[piece]
        if len(T) > 1:
            M = np.zeros((108, 108), complex)
            for b in range(4): M[b::4, b::4] = T[b]
        else:
            M = T[0]
        json.dump({"metadata": {"N": M.shape[0], "name": piece, "basis": "4a+b" if len(T) > 1 else "a", "from": "recompile_joint/targets.py"},
                   "real": M.real.tolist(), "imag": M.imag.tolist()}, open(HERE / "circuits" / piece / f"target_{piece}.json", "w"))
    with open(HERE / "results.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)

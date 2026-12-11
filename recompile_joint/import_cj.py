"""Convert the earlier compile_joint uconj/cuconj circuits (stage-1 g10 restarts and g20 polishes) to this
folder's parameter layout, cut to Denis's 35 levels (SNAP phases above level 34 dropped), score them at 35/120,
and write them as extra stage-1 candidates results_cj/PIECE_L{L}_s{cj tag}.json (+ _params.npy), so that
polish.py can start from them too.   Run from s108_qudits:  python3 -I recompile_joint/import_cj.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "1")
import glob, json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from targets import TARGETS  # noqa: E402
from circuit_io import evaluate, N_PHYS  # noqa: E402
CJ = HERE.parent / "compile_joint"
GRID = list(range(4, 41, 2)) + [45, 50, 60]


def job(f):
    piece = "cuconj" if os.path.basename(f).startswith("cuconj") else "uconj"; nc = 4 if piece == "cuconj" else 1
    m = json.load(open(f)); L = m["L"]; Na = m["N_a"]
    if L not in GRID: return None
    p = np.load(f.replace(".json", "_params.npy")); p = np.concatenate([p[:L], p[L:].reshape(L + 1, nc, Na)[:, :, :N_PHYS].ravel()])
    tag = os.path.basename(f).replace(".json", "").replace(piece + "_", "cj_").replace(f"_L{L}", "")
    r = dict(piece=piece, L=L, seed=tag, stage="compile_joint", source=str(pathlib.Path(f).relative_to(HERE.parent)))
    for N in (35, 120):
        F, lk, Fl = evaluate(p, TARGETS[piece], L, N); r[f"F{N}"] = F; r[f"leak{N}"] = lk; r[f"Flin{N}"] = Fl
    out = HERE / "results_cj" / f"{piece}_L{L}_s{tag}"
    np.save(str(out) + "_params.npy", p); json.dump(r, open(str(out) + ".json", "w"), indent=1)
    return f"{piece} L={L} {tag} F35={r['F35']:.6f} F120={r['F120']:.6f}"


if __name__ == "__main__":
    import multiprocessing as mp
    (HERE / "results_cj").mkdir(exist_ok=True)
    fs = [f for pc in ("uconj", "cuconj") for f in glob.glob(str(CJ / "results" / f"{pc}_g10_k4_w1_L*_s*.json")) + glob.glob(str(CJ / "results_polish" / f"{pc}_g20_L*.json"))]
    with mp.Pool(16) as pool:
        out = [x for x in pool.map(job, fs) if x]
    print(len(out), "compile_joint circuits imported")

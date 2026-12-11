"""Threshold table: first depth with 1 - F <= 0.1 / 0.01 / 0.001 and the best 1 - F, ours (results.csv, F_his@120 = the
physical cavity, the selection metric of export.py; F_his@35 as a diagnostic) next to Denis's compiler (his rows are in
his own F_his@35 metric, his GuardLevelCompiler).
Run from s108_qudits:  python3 -I recompile_joint/thresholds.py  -> recompile_joint/thresholds.md"""
import csv, pathlib
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent
EPS = (0.1, 0.01, 0.001)


def thr(pts):
    pts = sorted(pts)
    out = [next((str(n) for n, F in pts if 1 - F <= e), "-") for e in EPS]
    n, F = min(pts, key=lambda x: (1 - x[1], x[0]))
    return out + [f"{1-F:.1e} ({n})", f"{pts[0][0]}-{pts[-1][0]}"]


ours = list(csv.DictReader(open(HERE / "results.csv")))
mine = lambda pc, k: [(int(r["L"]), float(r[k])) for r in ours if r["piece"] == pc]
rd = lambda f, s, col="fidelity", key="series", n="n_gates": [(int(r[n]), float(r[col])) for r in csv.DictReader(open(ROOT / f)) if r[key] == s]
import glob, json, sys  # noqa: E402
sys.path.insert(0, str(HERE))
from targets import TARGETS  # noqa: E402
from circuit_io import evaluate_gates  # noqa: E402
SEEDBEST = {}
for pc, nm, ser in (("LV", "V", "fft_sigma108/twiddle_V"), ("LVB", "Vbar", "fft_sigma108/twiddle_Vinv")):
    best = dict(rd("recompile_fft/results.csv", ser))
    for f in glob.glob(str(ROOT / "recompile_fft" / "circuits_seeds" / nm / "L*.json")):
        d = json.load(open(f)); L = int(d["metadata"]["n_layers"])
        best[L] = max(best.get(L, 0), evaluate_gates(d["gates"], TARGETS[pc], L, 35)[0])
    SEEDBEST[pc] = sorted(best.items())
DEN = {
    "uconj": [("archive (his runs, V^-1hV inverted), analysis/conj_inverse_from_circuits.csv", rd("analysis/conj_inverse_from_circuits.csv", "inv_conj")),
              ("his compiler re-run, seed 0, recompile/results.csv conj_a", rd("recompile/results.csv", "conj_a"))],
    "cuconj": [],
    "inv27": [("his compiler re-run, seed 0, correct target, recompile/results.csv inv_a", rd("recompile/results.csv", "inv_a"))],
    "LV": [("his compiler, seed 0, recompile_fft/results.csv", rd("recompile_fft/results.csv", "fft_sigma108/twiddle_V")),
           ("his compiler, best of seeds 0 and 1 (recompile_fft/circuits_seeds/)", SEEDBEST["LV"])],
    "LVB": [("his compiler, seed 0, recompile_fft/results.csv", rd("recompile_fft/results.csv", "fft_sigma108/twiddle_Vinv")),
            ("his compiler, best of seeds 0 and 1 (recompile_fft/circuits_seeds/)", SEEDBEST["LVB"])],
    "tw54": [("his compiler, seed 0, recompile_fft/results.csv", rd("recompile_fft/results.csv", "fft_delta54/twiddle"))],
    "LU": [("his compiler, seed 0, recompile_fft/results.csv", rd("recompile_fft/results.csv", "fft_sigma108/twiddle_U"))],
}
def archive(folder):   # Denis's archive circuits, F recomputed (analysis/denis_circuits.csv), depth folders directly under folder
    rows = [r for r in csv.DictReader(open(ROOT / "analysis" / "denis_circuits.csv")) if r["status"] == "ok"
            and r["folder"].startswith(folder + "/") and "/" not in r["folder"][len(folder) + 1:]]
    return [(int(r["n_layers"]), float(r["F_recomputed"])) for r in rows]


DEN.update({
    "MP": [("archive, analysis/denis_circuits.csv (controlled by p)", archive("Calcolo Multiplication gate/controlled by p"))],
    "MQ": [("archive, analysis/denis_circuits.csv (controlle by q)", archive("Calcolo Multiplication gate/controlle by q"))],
    "MR": [("archive, analysis/denis_circuits.csv (controlled by r)", archive("Calcolo Multiplication gate/controlled by r"))],
    "FFT_Z3": [("archive, analysis/denis_circuits.csv (Calcolo_FFT_27/FFT_Z3)", archive("Calcolo_FFT_27/FFT_Z3"))],
    "DFT27": [("his compiler, corrected target, recompile_fft/results.csv", rd("recompile_fft/results.csv", "fft_delta27/dft")),
              ("his compiler, corrected target, all recompile_fft/circuits/dft27/L*.json (incl. later L3-10 runs)",
               [(int(d["metadata"]["n_layers"]), evaluate_gates(d["gates"], TARGETS["DFT27"], 0, 35)[0])
                for d in (json.load(open(f)) for f in glob.glob(str(ROOT / "recompile_fft" / "circuits" / "dft27" / "L*.json")))])],
    "T27": [("his compiler, corrected target, recompile_fft/results.csv", rd("recompile_fft/results.csv", "fft_delta27/twiddle"))],
})
L = ["| piece | compiler / metric | 1-F<=0.1 | <=0.01 | <=0.001 | best 1-F (L) | depths compiled |", "|---|---|---|---|---|---|---|"]
for pc in ("uconj", "cuconj", "inv27", "LV", "LVB", "tw54", "LU", "MP", "MQ", "MR", "FFT_Z3", "T27", "DFT27"):
    if not mine(pc, "F_his120"): continue
    L.append(f"| {pc} | **ours, F_his@120** | " + " | ".join(thr(mine(pc, "F_his120"))) + " |")
    L.append(f"| {pc} | ours, F_his@35 (Denis's model, same circuits) | " + " | ".join(thr(mine(pc, "F_his35"))) + " |")
    for lab, pts in DEN[pc]:
        L.append(f"| {pc} | Denis (F@35): {lab} | " + " | ".join(thr(pts)) + " |")
    if not DEN[pc]: L.append(f"| {pc} | Denis: not compiled (joint piece) | - | - | - | - | - |")
(HERE / "thresholds.md").write_text("\n".join(L) + "\n"); print("\n".join(L))

"""Collect results/*.json -> fidelity_vs_depth.csv (series,n_gates,fidelity),
details.csv, and a depth table printed to stdout.

fidelity column = F = |Tr(P T^dag U P)|/D (linear, D = 27*n_ctrl):
  *_g10 series: evaluated with N_a + 30 Fock levels (F_check, physical);
  *_trunc27 series: evaluated in the hard-truncated 27-level model (as optimised).
  *_phys series: max over stage 1 (g10) and stage-2 polish (g20) of F_check.
"""
import glob, json, sys
from collections import defaultdict
import numpy as np

rows = defaultdict(dict)
det = []
for f in glob.glob("results/*.json"):
    r = json.load(open(f))
    phys = r["guard"] > 0
    series = r["target"] + ("_g%d" % r["guard"] if phys else "_trunc27")
    F = r["F_check"] if phys else r["F"]
    L = r["L"]
    if L not in rows[series] or F > rows[series][L]:
        rows[series][L] = F
    al = np.array(r["adam_losses"])
    det.append((series, L, r["F"], r["F_sq"], r["F_check"], r["leak_check"], r["max_r"],
                r["elapsed"], len(al), al.min(), np.median(al), al.max(), r["N_a"],
                r["n_params"]))

# stage-2 polished results: *_phys = best of (stage-1 F_check, polished F_check)
for f in glob.glob("results_polish/*.json"):
    r = json.load(open(f))
    s1 = r["target"] + "_g10"
    sp = r["target"] + "_phys"
    L = r["L"]
    rows[sp][L] = max(r["F_check"], rows[s1].get(L, 0))
    det.append((r["target"] + "_polish_g%d" % r["g2"], L, r["F_trunc"], r["F_trunc"] ** 2,
                r["F_check"], r["leak_check"], r["max_r"], r["elapsed"], 1,
                float("nan"), float("nan"), float("nan"), r["N_a"], 0))

order = ["uconj_trunc27", "cuconj_trunc27", "uconj_g10", "uconj_phys", "cuconj_g10",
         "cuconj_phys", "uconj_rand_g10", "uconj_rand_phys", "crand_g10", "crand_phys"]
series_list = [s for s in order if s in rows] + [s for s in rows if s not in order]
with open("fidelity_vs_depth.csv", "w") as f:
    f.write("series,n_gates,fidelity\n")
    for s in series_list:
        for L in sorted(rows[s]):
            f.write(f"{s},{L},{rows[s][L]:.10f}\n")
    # coauthor single-mode U_conj data (snap_displacement_calcolo_inversa_inversa.ipynb)
    for L, F in zip([7, 10, 20, 30, 40, 50, 60, 70, 80, 90],
                    [0.5478619609920745, 0.6885336375619495, 0.8475188606714482,
                     0.8456638405294359, 0.8554442683401451, 0.8566337399013041,
                     0.85728364299268, 0.991493874398547, 0.9987443357445549,
                     0.9996369794834236]):
        f.write(f"coauthor_uconj,{L},{F:.10f}\n")
det.sort()
with open("details.csv", "w") as f:
    f.write("series,n_gates,F_model,Fsq_model,F_check,leak_check,max_r,elapsed_s,"
            "n_restarts,adam_infidsq_min,adam_infidsq_median,adam_infidsq_max,N_a,n_params\n")
    for d in det:
        f.write(",".join(str(x) if not isinstance(x, float) else f"{x:.6g}" for x in d) + "\n")

print(f"{'series':16s} " + " ".join(f"{L:>8d}" for L in sorted({L for s in rows for L in rows[s]})))
allL = sorted({L for s in rows for L in rows[s]})
for s in series_list:
    print(f"{s:16s} " + " ".join(f"{1-rows[s][L]:8.1e}" if L in rows[s] else " " * 8 for L in allL))
print("\nsmallest L in grid with 1-F <= eps (best restart):")
for s in series_list:
    out = []
    for eps in (1e-1, 1e-2, 1e-3):
        Ls = [L for L in sorted(rows[s]) if 1 - rows[s][L] <= eps]
        out.append(str(Ls[0]) if Ls else ">%d" % max(rows[s]))
    print(f"  {s:16s} 0.1: {out[0]:>4s}   0.01: {out[1]:>4s}   0.001: {out[2]:>4s}")
print(f"\ntotal CPU-process wall time: {sum(d[7] for d in det)/3600:.2f} h over {len(det)} jobs")

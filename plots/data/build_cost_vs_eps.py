"""Layer cost versus the synthesis budget eps, from analysis/resources/derive_costs.py (exact DP, 120-level fidelities).
Writes plots/data/cost_vs_eps.csv: eps and the minimal number of SNAP-displacement layers for each primitive, one link
(U_F U_phase U_F^dag), one plaquette (6 U_-1 + 6 U_x + U_Tr) and one 2+1D site (1 plaquette + 2 links), with the sum of
(1 - F_i) over all compiled copies <= eps. Empty entries: eps below the floor sum_i min(1 - F_i).
Run from s108_qudits:  python3 plots/data/build_cost_vs_eps.py   (~2 min)"""
import contextlib, csv, io, pathlib, runpy
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(str(ROOT / "analysis/resources/derive_costs.py"), run_name="cost_vs_eps")
cost, P1, LINK, PRIM = G["cost"], G["P1"], G["LINK"], G["PRIM"]
specs = {nm: [(d["copies"], d["exact"], 1)] for nm, d in PRIM.items()}
specs.update(link=LINK(1), plaquette=P1(1), site=P1(1) + LINK(2), plaq4=P1(1) + LINK(4))
eps = np.logspace(-5, np.log10(0.3), 49)
rows = []
for e in eps:
    rows.append([f"{e:.6g}"] + [cost(s, e)[0] or "" for s in specs.values()])
out = ROOT / "plots/data/cost_vs_eps.csv"
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["eps"] + list(specs)); w.writerows(rows)
print("wrote", out)

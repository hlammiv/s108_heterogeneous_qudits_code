"""Layers per Trotter step versus the synthesis budget eps (prototype for the resource section).

Data: plots/data/cost_vs_eps.csv (plots/data/build_cost_vs_eps.py, from analysis/resources/derive_costs.py).
Output: figures/cost_vs_eps.pdf (+ .png).  Run: python3 plots/fig_cost_vs_eps.py
"""
import csv, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import matplotlib.pyplot as plt  # noqa: E402
from paper_style import COL_W, DATA, MARKERS, OI, save  # noqa: E402

SERIES = [("plaq4", r"single plaquette (1 plaquette + 4 links)"), ("site", r"per site of a 2+1D lattice (1 plaquette + 2 links)"), ("plaquette", r"plaquette term: $6\,\mathfrak{U}_{-1}+6\,\mathfrak{U}_\times+\mathfrak{U}_{\rm Tr}$"),
          ("link", r"one link: $\mathfrak{U}_F^\dagger\,\mathfrak{U}_{\rm phase}\,\mathfrak{U}_F$")]


def main():
    rows = list(csv.DictReader(open(DATA / "cost_vs_eps.csv")))
    fig, ax = plt.subplots(figsize=(COL_W, 2.5), constrained_layout=True)
    for k, (key, lab) in enumerate(SERIES):
        pts = [(float(r["eps"]), int(r[key])) for r in rows if r[key]]
        x, y = zip(*pts)
        ax.plot(x, y, marker=MARKERS[k], color=OI[k], ms=3, mfc="none", mew=0.8, lw=0.9, label=lab)
    ax.set_xscale("log"); ax.set_ylim(0, 4400); ax.invert_xaxis()   # headroom for the legend
    ax.set_xlabel(r"synthesis budget $\varepsilon=\sum_i(1-F_i)$")
    ax.set_ylabel("SNAP-displacement layers")
    ax.legend(fontsize=6.5, frameon=False, handletextpad=0.4, labelspacing=0.3, loc="upper left")
    save(fig, "cost_vs_eps")


if __name__ == "__main__":
    main()

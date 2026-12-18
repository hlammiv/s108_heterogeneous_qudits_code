"""Infidelity of the SNAP+displacement compilation of the inverse-gate pieces.

Data: plots/data/inverse_generalized.csv, written by plots/data/build_inv_mult_csvs.py (rerun that script, do not
edit the CSV by hand; columns: series, n_gates, fidelity, source, F120).
Output: figures/infid_inverse.pdf (+ .png preview).  Run: python3 plots/fig_inverse_generalized.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import matplotlib.pyplot as plt  # noqa: E402

from paper_style import COL_W, infidelity_plot, load_series, save  # noqa: E402

# (series key in the CSV, legend label, color index into OI/MARKERS).
# Color index = color of the same stage in the circuit figures.
SERIES = [
    ("conj_a", r"$\mathfrak{U}_{\rm conj}$ (uncontrolled)", 0),
    ("inv_a", r"$\mathfrak{U}_{-1}^{(27)}$", 1),
    ("inv_b", r"$\mathfrak{U}_{-1}^{(4)}$", 2),
    # joint b-controlled conjugation C U_conj = sum_b |b><b| (x) U_conj^b: one circuit, b-dependent SNAPs, F over all 108 states
    ("cuconj", r"$\mathrm{C}\mathfrak{U}_{\rm conj}$", 3),
]


def main():
    data = load_series("inverse_generalized")
    fig, ax = plt.subplots(figsize=(COL_W, 2.4), constrained_layout=True)
    infidelity_plot(ax, data, SERIES, legend_loc="upper right", ytop=10, ncol=2)
    ax.axhline(1e-3, ls=":", color="0.45", lw=0.8, zorder=0)  # reference I = 1e-3 used in the text (round 37)
    save(fig, "infid_inverse")


if __name__ == "__main__":
    main()

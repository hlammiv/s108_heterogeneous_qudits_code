"""Infidelity of the compiled multiplication gate, by controlling register.

Data: plots/data/multiplication.csv, written by plots/data/build_inv_mult_csvs.py (rerun that script, do not
edit the CSV by hand; columns: series, n_gates, fidelity, source, F120).
Output: figures/infid_multiplication.pdf (+ .png preview).  Run: python3 plots/fig_multiplication.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import matplotlib.pyplot as plt  # noqa: E402

from paper_style import COL_W, infidelity_plot, load_series, save  # noqa: E402

# (series key in the CSV, legend label); k-th entry -> OI[k], MARKERS[k]
SERIES = [
    ("ctrl_p", r"$\mathfrak{U}_\times$ controlled by $p$"),
    ("ctrl_q", r"$\mathfrak{U}_\times$ controlled by $q$"),
    ("ctrl_r", r"$\mathfrak{U}_\times$ controlled by $r$"),
    ("shift_cd_ab", r"$|b\rangle_4$ shift $+2$ ($X_4^2$)"),
    ("shift_p1", r"$|b\rangle_4$ shift $+1$ ($X_4$)"),
    ("inv_conj", r"$\mathfrak{U}_{\rm conj}^{-1}$"),
]


def main():
    data = load_series("multiplication")
    fig, ax = plt.subplots(figsize=(COL_W, 2.7), constrained_layout=True)
    infidelity_plot(ax, data, SERIES, legend_loc="lower center",
                    bbox_to_anchor=(0.5, 1.0), ncol=2, columnspacing=1.0)
    save(fig, "infid_multiplication")


if __name__ == "__main__":
    main()

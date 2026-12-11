"""Infidelity of the compiled Delta(27) FFT stages on the d=27 qudit.

Data: plots/data/fft_delta27.csv, written by plots/data/build_fft_csvs.py (best verified circuit per
depth for the corrected stage targets; columns: series, n_gates, fidelity, source, F120). Rerun that
script, not a hand edit, when new circuits come in.
Output: figures/infid_fft_delta27.pdf (+ .png preview).  Run: python3 plots/fig_fft_delta27.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import matplotlib.pyplot as plt  # noqa: E402

from paper_style import COL_W, infidelity_plot, load_series, save  # noqa: E402

# (series key in the CSV, legend label, color index into OI/MARKERS).
# Color index = color of the same stage in the circuit figures.
SERIES = [
    ("fft_z3", r"$\mathrm{FFT}_{\mathbb{Z}_3}$", 0),
    ("twiddle", r"$T_{\Delta(27)}$", 1),
    ("dft", r"$\mathrm{DFT}_{\Delta(27)}$", 2),
]


def main():
    data = load_series("fft_delta27")
    fig, ax = plt.subplots(figsize=(COL_W, 2.3), constrained_layout=True)
    infidelity_plot(ax, data, SERIES)
    save(fig, "infid_fft_delta27")


if __name__ == "__main__":
    main()

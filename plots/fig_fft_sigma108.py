"""Infidelity of the compiled Sigma(36x3) FFT stages.

Data: plots/data/fft_sigma108.csv, written by plots/data/build_fft_csvs.py (best verified circuit per
depth for the corrected stage targets; columns: series, n_gates, fidelity, source, F120). Rerun that
script, not a hand edit, when new circuits come in.
Output: figures/infid_fft_sigma108.pdf (+ .png preview).  Run: python3 plots/fig_fft_sigma108.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import matplotlib.pyplot as plt  # noqa: E402

from paper_style import COL_W, infidelity_plot, load_series, save  # noqa: E402

# (series key in the CSV, legend label, color index into OI/MARKERS).
# Color index = color of the same stage in the circuit figures.
SERIES = [
    ("dft", r"$\mathrm{DFT}_{\Sigma(36\times3)}$", 2),
# Twiddle pieces as in the circuit figure: Lambda(V), Lambda(Vbar) apply the blocks iV and i Vbar
# (the phase the corrected targets carry; see the text after the twiddle equations).
    ("twiddle_U", r"$\Lambda(U)$", 1),
    ("twiddle_V", r"$\Lambda(V)$, block $iV$", 3),
    ("twiddle_Vinv", r"$\Lambda(\bar V)$, block $i\bar V$", 5),
]


def main():
    data = load_series("fft_sigma108")
    fig, ax = plt.subplots(figsize=(COL_W, 2.3), constrained_layout=True)
    infidelity_plot(ax, data, SERIES)
    ax.axhline(1e-3, ls=":", color="0.45", lw=0.8, zorder=0)  # reference I = 1e-3 used in the text (round 37)
    save(fig, "infid_fft_sigma108")


if __name__ == "__main__":
    main()

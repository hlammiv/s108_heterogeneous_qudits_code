"""Draft for board card FG-05: Figs. infid_fft_delta27 and infid_fft_delta54 merged into one figure, two panels with a
shared infidelity axis ((a) Delta(27) stages, (b) Delta(54) stages), stage colors as in the circuit figures.
Data: plots/data/fft_delta27.csv, plots/data/fft_delta54.csv.  On accept this becomes plots/fig_fft_delta.py
writing figures/infid_fft_delta.pdf.  Run: python3 review/board/r26_plots/fig_fft_delta.py"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "plots"))
import matplotlib.pyplot as plt  # noqa: E402
from paper_style import COL_W, infidelity_plot, load_series  # noqa: E402

D27 = [("fft_z3", r"$\mathrm{FFT}_{\mathbb{Z}_3}$", 0), ("twiddle", r"$T_{\Delta(27)}$", 1), ("dft", r"$\mathrm{DFT}_{\Delta(27)}$", 2)]
D54 = [("twiddle", r"$T_{\Delta(54)}$", 1), ("dft", r"$\mathrm{DFT}_{\Delta(54)}$", 2)]

fig, (a, b) = plt.subplots(1, 2, figsize=(COL_W, 2.4), sharey=True, constrained_layout=True,
                           gridspec_kw=dict(width_ratios=[2, 1]))
infidelity_plot(a, load_series("fft_delta27"), D27, legend_loc="upper right", ytop=1e3)
infidelity_plot(b, load_series("fft_delta54"), D54, legend_loc="upper right", ytop=1e3)
b.set_ylabel(""); a.set_xlabel(""); b.set_xlabel(""); b.set_xticks([2, 6, 10, 14])
lo = min(1 - f for d in (load_series("fft_delta27"), load_series("fft_delta54")) for _, F in d.values() for f in F)
a.set_ylim(bottom=lo / 4)
fig.supxlabel(r"Number of layers $N$", fontsize=a.xaxis.label.get_size())
for ax, t in ((a, r"(a) $\Delta(27)$"), (b, r"(b) $\Delta(54)$")):
    ax.set_title(t, fontsize=ax.xaxis.label.get_size(), pad=3)
out = pathlib.Path(__file__).with_name("infid_fft_delta")
fig.savefig(out.with_suffix(".pdf")); fig.savefig(out.with_suffix(".png"), dpi=150)

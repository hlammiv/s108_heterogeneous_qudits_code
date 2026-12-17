"""Fig. infid_fft_delta: Delta(27) and Delta(54) FFT stages on one set of axes.  Stage colors as in the
circuit figures (FFT_Z3 blue, twiddle vermilion, DFT bluish green); open markers Delta(27), filled Delta(54).
Data: plots/data/fft_delta27.csv, plots/data/fft_delta54.csv.  Board FG-07.
Run: python3 plots/fig_fft_delta.py   (writes figures/infid_fft_delta.pdf)"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "plots"))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402
from paper_style import COL_W, OI, MARKERS, LEGEND_KW, load_series  # noqa: E402

SERIES = [  # (csv, key, label, stage color index, filled)
    ("fft_delta27", "fft_z3", r"$\mathrm{FFT}_{\mathbb{Z}_3\times\mathbb{Z}_3}$", 0, False),
    ("fft_delta27", "twiddle", r"$T_{\Delta(27)}$", 1, False),
    ("fft_delta27", "dft", r"$\mathrm{DFT}_{\Delta(27)}$", 2, False),
    ("fft_delta54", "twiddle", r"$T_{\Delta(54)}$", 1, True),
    ("fft_delta54", "dft", r"$\mathrm{DFT}_{\Delta(54)}$", 2, True),
]
fig, ax = plt.subplots(figsize=(COL_W, 2.5), constrained_layout=True)
for csv, key, label, c, filled in SERIES:
    x, F = load_series(csv)[key]
    ax.plot(x, [1 - f for f in F], ls="none", marker=MARKERS[c], color=OI[c], ms=3.5,
            mfc=OI[c] if filled else "none", mew=0.9, label=label)
ax.set_yscale("log"); ax.set_ylim(top=5)
fig.canvas.draw(); lo, hi = ax.get_ylim()
ax.set_yticks([t for t in ax.get_yticks() if t <= 1.0]); ax.set_ylim(lo, hi)
ax.xaxis.set_major_locator(MaxNLocator(integer=True))
ax.set_xlabel(r"Number of layers $N$"); ax.set_ylabel(r"Infidelity $\mathcal{I}$")
ax.legend(loc="upper right", ncol=1, **{**LEGEND_KW, "frameon": True, "facecolor": "white", "edgecolor": "none", "framealpha": 1})  # one column in the empty upper right (round 39)
out = ROOT / "figures" / "infid_fft_delta"
ax.axhline(1e-3, ls=":", color="0.45", lw=0.8, zorder=0)  # reference I = 1e-3 used in the text (round 37)
fig.savefig(out.with_suffix(".pdf")); fig.savefig(out.with_suffix(".png"), dpi=200)
print("wrote", out)

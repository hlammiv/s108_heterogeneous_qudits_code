"""Shared matplotlib style for all paper figures.

Follows the conventions of ~/Desktop/QC/ite_epoqs/code/itepoq/paper_style.py:
Computer Modern via matplotlib's bundled cmr10 + mathtext (NOT text.usetex),
9 pt text, Okabe-Ito palette, B/W-distinguishable marker cycle, figures drawn
at their final printed width (3.4 in = one revtex column, 6.8 in = two) so
they are included at width=\\linewidth with no rescaling.

Importing this module sets the rcParams.
"""
import csv
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["cmr10"],               # bundled Computer Modern text font
    "mathtext.fontset": "cm",              # Computer Modern math
    "axes.formatter.use_mathtext": True,   # tick labels in CM
    "axes.unicode_minus": False,
    "font.size": 9,
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.6,
})

# Okabe-Ito, in the paper's order (fifth entry gray, as in ite_epoqs).
OI = ["#0072B2", "#D55E00", "#009E73", "#E69F00", "0.35", "#CC79A7",
      "#000000"]
# Marker cycle: k-th series takes (OI[k], MARKERS[k]).
MARKERS = ["o", "s", "D", "^", "v", "P", "X"]

COL_W = 3.4        # single revtex column, inches
TEXT_W = 6.8       # full page width (figure*), inches

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "plots" / "data"
OUT = ROOT / "figures"


FLOOR = 1e-9   # load_series cuts each series after it first reaches 1 - F <= FLOOR


DEPTH_MAX = {"inverse_generalized": {"cuconj": 32, "conj_a": 36}, "multiplication": {"inv_conj": 36},
             "fft_delta27": {"fft_z3": 48}}


def load_series(name):
    """Read plots/data/<name>.csv -> {series: (n_gates list, fidelity list)}.

    Lines starting with '#' are comments. Series keep file order.
    If a series has any circuit from the current pipeline (source recompile_joint / recompile_fft: 120-level scoring,
    Levenberg-Marquardt refinement), its points from older optimizers (Denis archive, Denis's compiler) are dropped:
    they sit only at depths the current pipeline did not run and are out of date.  Series that exist only in the
    archive (e.g. inv_b, the DFTs on |b>_4) are kept as they are.
    """
    with open(DATA / f"{name}.csv") as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
    # compile_powers (X4, X4^2 on |b>_4) was rerun in round 13 and is scored at 120 levels like the others: counts as current
    current = lambda r: r.get("source", "recompile_joint").startswith(("recompile_joint", "recompile_fft", "compile_powers"))
    has_current = {r["series"] for r in rows if current(r)}
    # recompile_fft circuits (round 10, L-BFGS) were not Levenberg-Marquardt refined: keep them only inside the depth
    # range of the refined recompile_joint circuits of the same series (outside it they are out of date, like the archive)
    rj = {}
    for r in rows:
        if r.get("source", "").startswith("recompile_joint"):
            rj.setdefault(r["series"], []).append(int(r["n_gates"]))
    out = {}
    for r in rows:
        if r["series"] in has_current and not current(r):
            continue
        if r.get("source", "").startswith("recompile_fft") and r["series"] in rj and not (
                min(rj[r["series"]]) <= int(r["n_gates"]) <= max(rj[r["series"]])):
            continue
        x, y = out.setdefault(r["series"], ([], []))
        x.append(int(r["n_gates"]))
        y.append(float(r["fidelity"]))
    # Cut each series after its first point with 1 - F <= FLOOR: below that the values sit at the Levenberg-Marquardt
    # stopping tolerance (cost 1e-11, lm_polish.py) and carry no information.  The x axis autoscales to what is left.
    for k, (x, y) in out.items():
        pts = sorted(zip(x, y)); cut = next((i for i, (_, f) in enumerate(pts) if 1 - f <= FLOOR), len(pts) - 1)
        out[k] = ([p[0] for p in pts[:cut + 1]], [p[1] for p in pts[:cut + 1]])
    # Per-series depth cuts: deeper points plateau above FLOOR only because the optimizer ran out of time there; the
    # trend of the shallower points (fit of log10(1-F) vs L) reaches FLOOR by about this depth (round 13).  cuconj: the
    # joint 27x4 Levenberg-Marquardt crawls (~300 iterations in 90 min) and shelves at ~1e-7 past L32; cut at its best point.
    for k, lmax in DEPTH_MAX.get(name, {}).items():
        if k in out:
            x, y = out[k]; keep = [i for i, L in enumerate(x) if L <= lmax]
            out[k] = ([x[i] for i in keep], [y[i] for i in keep])
    return out


# one legend style for every figure, always inside the axes (Henry, round 19)
LEGEND_KW = dict(fontsize=6.5, frameon=False, handletextpad=0.4, labelspacing=0.3, borderaxespad=0.4)


def infidelity_plot(ax, data, series, legend_loc="best", ytop=None, **legend_kw):
    """Plot the infidelity I = 1-F vs number of layers on a log axis, legend inside the axes.

    series: list of (key, label) or (key, label, c) in drawing order. The
    k-th entry gets OI[c] / MARKERS[c] with c = k unless given; c is used to
    keep a series the same color as its stage in the circuit figures.
    Keys missing from `data` raise KeyError so a typo in a CSV is caught
    rather than silently dropped.
    """
    for k, entry in enumerate(series):
        key, label = entry[:2]
        k = entry[2] if len(entry) > 2 else k
        x, F = data[key]
        ax.plot(x, [1.0 - f for f in F], ls="none", marker=MARKERS[k],
                color=OI[k], ms=3.5, mfc="none", mew=0.9, label=label)
    ax.set_yscale("log")
    if ytop is not None:   # headroom so the legend sits above the data
        ax.set_ylim(top=ytop)
        ax.figure.canvas.draw()   # no tick labels above I = 1
        lo, hi = ax.get_ylim(); ax.set_yticks([t for t in ax.get_yticks() if t <= 1.0]); ax.set_ylim(lo, hi)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xlabel(r"Number of layers $N$")
    ax.set_ylabel(r"Infidelity $\mathcal{I}$")
    kw = dict(LEGEND_KW); kw.update(legend_kw)
    ax.legend(loc=legend_loc, **kw)


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=250)
    print(f"wrote figures/{name}.pdf")

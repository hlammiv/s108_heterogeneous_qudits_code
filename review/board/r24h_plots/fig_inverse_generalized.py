"""Draft for board card IF-02: shorter legend labels for Fig. infid_inverse (C U_conj for the joint b-controlled conjugation),
less headroom. Writes review/board/r24h_plots/infid_inverse.pdf; on accept this replaces plots/fig_inverse_generalized.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "plots"))
import matplotlib.pyplot as plt  # noqa: E402
import paper_style  # noqa: E402
from paper_style import COL_W, infidelity_plot, load_series  # noqa: E402

SERIES = [
    ("conj_a", r"$\mathfrak{U}_{\rm conj}$", 0),
    ("inv_a", r"$U^{-1}_{d=27}$", 1),
    ("inv_b", r"$U^{-1}_{d=4}$", 2),
    ("cuconj", r"$C\mathfrak{U}_{\rm conj}$", 3),   # joint sum_b |b><b| (x) U_conj^b, F over all 108 states
]
YTOP = float(sys.argv[1]) if len(sys.argv) > 1 else None
NCOL = int(sys.argv[2]) if len(sys.argv) > 2 else 2
data = load_series("inverse_generalized")
fig, ax = plt.subplots(figsize=(paper_style.COL_W, 2.4), constrained_layout=True)
infidelity_plot(ax, data, SERIES, legend_loc="upper right", ytop=YTOP, ncol=NCOL)
out = pathlib.Path(__file__).parent / "infid_inverse"
fig.savefig(out.with_suffix(".pdf")); fig.savefig(out.with_suffix(".png"), dpi=150)

"""Infidelity of the compiled trace gate (the X_7 write into |c>_7).

Data: plots/data/trace.csv (edit or append rows there when new synthesis
results come in; columns: series, n_gates, fidelity).
Output: figures/infid_trace.pdf (+ .png preview).  Run: python3 plots/fig_trace.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import matplotlib.pyplot as plt  # noqa: E402

from paper_style import COL_W, infidelity_plot, load_series, save  # noqa: E402

# (series key in the CSV, legend label); k-th entry -> OI[k], MARKERS[k]
SERIES = [
    ("trace", r"$X_7$ on $|c\rangle_7$ (trace gate)"),
]


def main():
    data = load_series("trace")
    fig, ax = plt.subplots(figsize=(COL_W, 2.3), constrained_layout=True)
    infidelity_plot(ax, data, SERIES)
    save(fig, "infid_trace")


if __name__ == "__main__":
    main()

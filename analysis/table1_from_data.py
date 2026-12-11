"""Rebuild Table I (SNAP+D gate counts at infidelity 0.1/0.01/0.001) from plots/data/*.csv.

For each piece: the first n_gates in the data with 1-F <= eps.  Each generalized gate is a sum of
pieces times a copy count.  COPIES marked '?' are not stated in the text and must come from Denis.
Run: python3 analysis/table1_from_data.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "plots"))
from paper_style import load_series  # noqa: E402

EPS = (0.1, 0.01, 0.001)
PAPER = {"U_-1": (88, 104, 145), "U_x": (154, 473, 702), "U_F": (221, 267, 313), "U_Tr": (145, 217, 289)}
# (csv, series, copies, note)
GATES = {
    "U_-1": [("inverse_generalized", "inv_a", 1, ""), (None, "C U_conj", 1, "no data; commented rows give 60/70/90"),
             ("inverse_generalized", "inv_b", 1, "")],
    "U_x": [("multiplication", s, "?", "") for s in ("ctrl_p", "ctrl_q", "ctrl_r", "shift_cd_ab", "shift_ba_dc", "inv_conj")],
    "U_F": [("fft_delta27", s, "?", "") for s in ("fft_z3", "twiddle", "dft")]
         + [("fft_delta54", s, "?", "") for s in ("dft", "twiddle")]
         + [("fft_sigma108", s, "?", "") for s in ("dft", "twiddle_U", "twiddle_V", "twiddle_Vinv")],
    "U_Tr": [("trace", "trace", "?", "X_7; text needs 72 compute + 72 uncompute + 1 SNAP")],
}
COMMENTED_CUCONJ = (60, 70, 90)


def first_n(csv, series):
    x, y = load_series(csv)[series]
    out = []
    for e in EPS:
        n = [xi for xi, yi in sorted(zip(x, y)) if 1 - yi <= e]
        out.append(n[0] if n else None)
    return out


for g, pieces in GATES.items():
    print(f"\n{g}   paper: {PAPER[g]}")
    tot = [0, 0, 0]
    for csv, s, k, note in pieces:
        n = COMMENTED_CUCONJ if csv is None else first_n(csv, s)
        kk = 1 if k == "?" else k
        tot = [t + kk * v for t, v in zip(tot, n)]
        print(f"   {s:14s} x{k}  {n}  {note}")
    print(f"   sum with all copies = 1: {tot}")
x = first_n("trace", "trace")
print("\nU_Tr check: paper row equals 36*L + 1 with L =", x, "->", [36 * L + 1 for L in x])
print("           the text's circuit (72 X_7 compute + 72 uncompute + 1 SNAP) gives", [144 * L + 1 for L in x])

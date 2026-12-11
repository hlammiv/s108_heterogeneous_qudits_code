"""Slack of the plaquette optimum, F35 vs F120 at the claimed chosen depths, F120 floors.
Run from s108_qudits after fid_scan.py:  python3 -I review/adversarial/table1/extra_checks.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from budget_dp import table, solve, combine, PRIM, PLAQ, LINK
t35, t120 = table(), table(metric="F120")
for e in (0.1, 0.01):
    cp, ex = combine(PLAQ)
    for n_target in (None,):
        tot, ch, inf = solve(cp, ex, e, t35)
        print(f"plaquette eps={e}: optimum {tot}, sum(1-F) = {inf:.10f}, slack {e - inf:.2e}")
# claimed chosen depths (derive_costs.out section 9/10), F35 vs F120
CH = {"CUCONJ": [12, 16, 20, 22, 24, 26, 32, 40], "INV27": [16, 22, 30, 36], "INV4": [4, 5, 6], "MP": [22, 30, 45],
      "MQ": [12, 14, 16, 18, 28], "MR": [16, 24, 36], "X4": [5, 7], "X4SQ": [6], "DFT27": [5, 7, 12], "FFT_Z3": [26, 30, 32, 34, 45],
      "H54": [4, 5, 6], "HS": [3, 4, 5], "LU": [6, 8, 10, 12, 18], "LV": [7, 9, 12, 16], "LVB": [5, 10, 12, 15], "T27": [7, 12, 13, 15, 18, 20],
      "T54": [8, 9, 13, 15]}
print("\nchosen (piece, L): F35, F120, F35-F120")
worst = []
for p, Ls in CH.items():
    a, b = dict(t35[p]), dict(t120[p])
    for L in Ls:
        print(f"  {p:7s} L={L:3d}  {a[L]:.6f}  {b[L]:.6f}  {a[L]-b[L]:+.2e}")
        worst.append((a[L] - b[L], p, L))
print("largest gaps among chosen:", sorted(worst, reverse=True)[:5])
print("\nbest 1-F per piece: F35 vs F120")
for p in CH:
    m35 = min((1 - F, L) for L, F in t35[p]); m120 = min((1 - F, L) for L, F in t120[p])
    print(f"  {p:7s} F35 {m35[0]:.2e} (L={m35[1]})   F120 {m120[0]:.2e} (L={m120[1]})")
for nm in ("U_-1", "U_x", "U_F"):
    cp, _ = PRIM[nm]
    f35 = sum(k * min(1 - F for _, F in t35[p]) for p, k in cp.items()); f120 = sum(k * min(1 - F for _, F in t120[p]) for p, k in cp.items())
    print(f"floor {nm}: F35 {f35:.2e}  F120 {f120:.2e}")

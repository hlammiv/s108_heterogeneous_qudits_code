"""Rebuild Denis's resource minimization (minimizzazione.ipynb) from the arrays typed in the notebook.

For each of 19 pieces keep the depths n with 1-F < 0.1; choose one depth per piece so that the weighted
infidelity sum_i w_i (1-F_i) is as large as possible but below the budget c; report sum_i w_i n_i.
Weights are the per-Trotter-step copy counts used in the notebook.
Run: python3 -I analysis/table1_from_minimization.py "denis_data/Data and codes/minimizzazione.ipynb" """
import json, re, sys, itertools
import numpy as np

nb = json.load(open(sys.argv[1]))
src = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
arr = lambda name: np.array([float(x) for x in re.search(rf"\b{name}\s*=\s*np\.array\(\[([^\]]*)\]", src).group(1).replace("\n", " ").split(",") if x.strip()])
NAMES = ["U_conj (a)", "U^-1 d=27", "U^-1 d=4", "U_x ctrl p", "U_x ctrl q", "U_x ctrl r", "FFT_Z3", "T_D27", "DFT_D27",
         "DFT_D54", "T_D54", "DFT_S108 (H on b)", "T_S108 U", "T_S108 V", "T_S108 Vinv", "trace X_7", "shift cdab", "shift badc",
         "U_conj^-1"]
W = [24, 6, 6, 12, 12, 12, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 24, 24, 72]
pieces = []
for i in range(1, 20):
    n, F = arr(f"a{i}"), arr(f"b{i}f")
    keep = (1 - F) < 0.1
    pieces.append((n[keep].astype(int), (1 - F)[keep]))
for nm, w, (n, e) in zip(NAMES, W, pieces):
    print(f"  {nm:18s} w={w:3d}  depths kept {list(n)}")

# The notebook's printed result for budget c = 0.1 (its brute-force search over all combinations):
IDX = [1, 2, 2, 2, 1, 2, 2, 1, 2, 1, 2, 2, 1, 0, 2, 1, 2, 2, 2]
ch = [(p[0][k], p[1][k]) for p, k in zip(pieces, IDX)]
val = sum(w * e for w, (_, e) in zip(W, ch))
print(f"\nnotebook choice (c=0.1): weighted infidelity {val:.11f}  (notebook printed 0.09998785171241298)")
for nm, w, (n, e) in zip(NAMES, W, ch):
    print(f"  {nm:18s} n={n:4d}  w*n={w*n:5d}  1-F={e:.2e}")
print("total gates sum w_i n_i =", sum(w * n for w, (n, _) in zip(W, ch)), "  (paper: 15063)")

# Minimum total gates subject to the same budget: DP over pieces on a discretized infidelity budget.
def min_gates(c, res=1e-7):
    B = int(c / res)
    INF = 10**12
    dp = np.full(B + 1, INF); dp[0] = 0; choice = [dict() for _ in pieces]
    back = []
    for (n, e), w in zip(pieces, W):
        new = np.full(B + 1, INF); arg = np.full(B + 1, -1)
        cost = [int(np.ceil(w * ei / res)) for ei in e]
        for k, (nk, ck) in enumerate(zip(n, cost)):
            if ck > B: continue
            cand = np.full(B + 1, INF); cand[ck:] = dp[:B + 1 - ck] + w * nk
            better = cand < new; new[better] = cand[better]; arg[better] = k
        back.append((arg, cost)); dp = new
    b = int(np.argmin(dp)); tot = dp[b]; picks = []
    for (arg, cost) in reversed(back):
        k = int(arg[b]); picks.append(k); b -= cost[k]
    return int(tot), picks[::-1]

tot, picks = min_gates(0.1)
print("\nminimum-gate choice under the same budget (sum w_i (1-F_i) < 0.1):", tot, "gates")
for nm, w, (n, e), k in zip(NAMES, W, pieces, picks):
    print(f"  {nm:18s} n={n[k]:4d}  w*n={w*n[k]:5d}")

# U_conj^-1 = (U_conj)^dagger: reverse the compiled U_conj circuit and invert each gate (S(-theta), D(-xi)).
# Same depth and same fidelity, so the U_conj^-1 piece can use the U_conj options.
pieces[18] = pieces[0]
tot2, picks2 = min_gates(0.1)
print("\nwith U_conj^-1 implemented as the inverse of the compiled U_conj circuit:", tot2, "gates")
for nm, w, (n, e), k in zip(NAMES, W, pieces, picks2):
    if nm.startswith("U_conj"): print(f"  {nm:18s} n={n[k]:4d}  w*n={w*n[k]:5d}  1-F={e[k]:.2e}")

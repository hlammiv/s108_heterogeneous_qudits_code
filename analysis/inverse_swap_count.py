"""Inverse gate: the permutation (a,b) -> (a',b') of g -> g^{-1}, decomposed into
transpositions X^{(2)}_{i,j} on |a> for each value of b (b-controlled), plus on |b>.
Also the principal-series route: h^{-1}, U_conj, t^{-1}.
Run: python3 analysis/inverse_swap_count.py"""
import numpy as np
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from s108 import ELEMS, LABELS, index, n_transpositions, cycles, V, mp

inv = [LABELS[index(np.linalg.inv(X))] for X in ELEMS]
bmap = {}
for (a, b), (a2, b2) in zip(LABELS, inv):
    bmap.setdefault(b, set()).add(b2)
assert all(len(s) == 1 for s in bmap.values()), "b' depends on a"
bperm = [bmap[b].pop() for b in range(4)]
print("b -> b':", bperm, " transpositions on |b>:", n_transpositions(bperm))
tot = n_transpositions(bperm)
for b in range(4):
    pa = [None] * 27
    for (a, bb), (a2, _) in zip(LABELS, inv):
        if bb == b:
            pa[a] = a2
    # a' as a function of a at fixed b: a permutation of 27 levels; count swaps
    n = n_transpositions(pa)
    tot += n
    print(f"b={b}: a -> a' permutation has {len(cycles(pa))} cycles, {n} transpositions (b-controlled)")
print("total X^(2) gates, swap route:", tot, "  (paper Sec. V A: 60)")

# principal-series route on Delta(27) elements h (b = 0 rows)
h_inv = [LABELS[index(np.linalg.inv(ELEMS[4 * a]))][0] for a in range(27)]
conj = [LABELS[index(V @ ELEMS[4 * a] @ np.linalg.inv(V))][0] for a in range(27)]
print("\nprincipal series:  h -> h^-1 :", n_transpositions(h_inv), "transpositions;",
      " U_conj:", n_transpositions(conj), "transpositions; cycle type of U_conj:",
      sorted(len(c) for c in cycles(conj)))
for k in range(1, 4):
    pk = list(range(27))
    for _ in range(k):
        pk = [conj[x] for x in pk]
    print(f"  U_conj^{k}: {n_transpositions(pk)} transpositions")
# paper closed form for U_conj: w^{p+2qr} C^{2r} E^q
ok = all(conj[9*p+3*q+r] == 9*((p+2*q*r) % 3) + 3*((2*r) % 3) + q % 3
         for p in range(3) for q in range(3) for r in range(3))
print("paper closed form U_conj(w^p C^q E^r) = w^{p+2qr} C^{2r} E^q holds:", ok)

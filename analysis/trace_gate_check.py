"""Trace gate: Re Tr g on every (a,b), the class table (Table II), and the number of
value-controlled X_7 gates needed to write the class into |c>_7 for each choice of
initial ancilla level.  Run: python3 analysis/trace_gate_check.py"""
import collections
import numpy as np
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from s108 import ELEMS, LABELS, check_relations

print("group relations:", check_relations())
vals = [round(np.trace(X).real * 2) / 2 for X in ELEMS]
order = [3, -1.5, -1, -0.5, 0, 1, 0.5]           # paper: c = 0..6  <->  H' = diag(3,-3/2,-1,-1/2,0,1,1/2)
cnt = collections.Counter(vals)
print("\nRe Tr g -> c, number of elements (paper Table II: 1,2,24,9,18,18,36):")
for c, v in enumerate(order):
    print(f"  c={c}  Re Tr = {v:5}   N = {cnt[v]}")
assert sum(cnt.values()) == 108 and set(cnt) == set(order)
cls = {lab: order.index(v) for lab, v in zip(LABELS, vals)}

# Gate count 1: one controlled X_7^k per (a,b) element whose class differs from c0.
# Gate count 2: if all four b give the same class for a given a, control on a alone (one gate).
print("\nvalue-controlled X_7 gates, by initial ancilla level c0:")
print("   c0   per-element(a,b)   with a-only controls when class independent of b")
for c0 in range(7):
    per_elem = sum(1 for lab in LABELS if cls[lab] != c0)
    merged = 0
    for a in range(27):
        cs = [cls[(a, b)] for b in range(4)]
        if len(set(cs)) == 1:
            merged += cs[0] != c0
        else:
            merged += sum(c != c0 for c in cs)
    print(f"   {c0}        {per_elem:3d}                {merged:3d}")
print("\npaper text: c0 = 6 with 72 gates;  Fig. caption: c0 = 2 with 35 gates")

# Column-initialized scheme: start the ancilla in c0, use one gate controlled by b alone to move each column
# to its majority class, then one (a,b)-controlled gate per minority cell.
print("\ncolumn-initialized scheme (b-controlled gates + (a,b)-controlled corrections):")
best = None
for c0 in range(7):
    nb = 0; ncorr = 0
    for b in range(4):
        col = [cls[(a, b)] for a in range(27)]
        maj = max(set(col), key=col.count)
        nb += maj != c0; ncorr += sum(c != maj for c in col)
    tot = nb + ncorr
    print(f"   c0={c0}: {nb} b-controlled + {ncorr} (a,b)-controlled = {tot}")
    best = min(best or (tot, c0), (tot, c0))
print(f"   best: {best[0]} gates with c0={best[1]} (vs 72 for one gate per element)")

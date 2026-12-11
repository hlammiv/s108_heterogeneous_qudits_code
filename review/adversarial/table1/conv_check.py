"""Is 120 levels converged?  Rebuild a few floor-setting circuits at 35, 120, 200.
Run from s108_qudits:  python3 -I review/adversarial/table1/conv_check.py"""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from fid_scan import build, TARGETS, joint, stored_dim
for p, f in (("MP", "recompile_joint/circuits/MP/L45.json"), ("MP", "recompile_joint/circuits/MP/L60.json"),
             ("MR", "recompile_joint/circuits/MR/L36.json"), ("FFT_Z3", "recompile_joint/circuits/FFT_Z3/L34.json"),
             ("CUCONJ", "recompile_joint/circuits/cuconj/L40.json"), ("INV27", "recompile_joint/circuits/inv27/L30.json")):
    d = json.load(open(ROOT / f)); T = TARGETS[p]; out = []
    for dim in (35, 120, 200):
        if d.get("gates_b"):
            V = joint([build(g, dim)[:27, :27] for g in d["gates_b"]]); out.append((abs(np.trace(T.conj().T @ V)) / 108) ** 2)
        else:
            V = build(d["gates"], dim)[:27, :27]; out.append((abs(np.trace(T.conj().T @ V)) / 27) ** 2)
    print(f"{p:7s} {f:45s} F35 {out[0]:.6f}  F120 {out[1]:.6f}  F200 {out[2]:.6f}")

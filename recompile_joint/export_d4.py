"""round 13: write the LM-refined |b>_4 circuits (results_d4lm/) as recompile_joint/circuits/PIECE/L*.json (run with SNAP_D=4)."""
import glob, json, os
import numpy as np
from targets import TARGETS
from circuit_io import evaluate, to_denis_json, D
assert D == 4
for f in sorted(glob.glob("results_d4lm/*_lm.json")):
    d = json.load(open(f)); pc, L = d["piece"], d["L"]; p = np.load(f.replace(".json", "_params.npy"))
    F120 = evaluate(p, TARGETS[pc], L, 120)[0]
    out = to_denis_json(p, 1, L, dict(piece=pc, source="recompile_joint (round 13, SNAP_D=4: stage 1 + LM)", F120=F120))
    os.makedirs(f"circuits/{pc}", exist_ok=True); json.dump(out, open(f"circuits/{pc}/L{L}.json", "w"))
    print(pc, L, f"1-F120 {1 - F120:.2e}")

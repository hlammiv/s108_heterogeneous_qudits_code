"""round 13: best stage-1 seed per (piece, L) in results_d4/ -> LM job lines (SNAP_D=4)."""
import glob, json
best = {}
for f in glob.glob("results_d4/*_s*.json"):
    d = json.load(open(f)); k = (d["piece"], d["L"])
    if k not in best or d["F120"] > best[k][0]: best[k] = (d["F120"], f.replace(".json", "_params.npy"))
for (pc, L), (F, src) in sorted(best.items()):
    print(pc, L, src)

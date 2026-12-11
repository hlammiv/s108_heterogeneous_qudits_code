"""Aggregate labscan_*.json: for each Denis single-stage substitution, how many (labeling, chain-variant) passes."""
import json, glob, collections
rows=[r for f in sorted(glob.glob('labscan/labscan_*.json')) for r in json.load(open(f))]
print('total passes', len(rows))
by=collections.defaultdict(list)
for r in rows: by[r['sub']].append(r)
subs=["None","('Z3', False)","('T27', False)","('T27', True)","('DFT27', False)","('DFT27', True)","('T54', False)","('PHI54', False)",
      "('U', False)","('U', True)","('Vpair', False)","('Vpair', True)","('DFT54', False)","('DFT108', False)"]
for s in subs:
    v=by.get(s,[])
    labs={tuple(map(str,r['lab'])) for r in v}
    print(f'{s:20s} passes={len(v):6d}  distinct labelings={len(labs):4d}  vph={dict(collections.Counter(r["vph"] for r in v))} '
          f'LS={dict(collections.Counter(r["lamS"] for r in v))} U={dict(collections.Counter(r["U"] for r in v))}')
v=by.get("None",[])
print('labelings where the corrected chain passes:', sorted({tuple(map(str,r['lab'])) for r in v})[:12], '...')

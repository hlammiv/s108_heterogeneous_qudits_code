"""R7: re-run the notebook's search logic (re-implemented, data parsed from JSON only)."""
import json, re, ast, sys, itertools, numpy as np
nb = json.load(open(sys.argv[1]))
data = {}
for c in nb['cells']:
    s = ''.join(c['source'])
    for m in re.finditer(r'\ba(\d+)\s*=\s*np\.array\((\[[^\]]*\])', s):
        data.setdefault(int(m.group(1)), {})['n'] = ast.literal_eval(m.group(2))
    for m in re.finditer(r'\bb(\d+)f\s*=\s*np\.array\((\[[^\]]*\])', s):
        data.setdefault(int(m.group(1)), {})['F'] = ast.literal_eval(m.group(2))
    title = s.splitlines()[0] if s else ''
    for m in re.finditer(r'\ba(\d+)\s*=\s*np\.array', s):
        data[int(m.group(1))]['title'] = title
keys = sorted(k for k in data if 'n' in data[k] and 'F' in data[k])
W = [24,6,6,12,12,12,2,2,2,2,2,2,2,2,2,1,24,24,72]   # cell 28 weights, order a1..a19
assert len(keys) == 19, keys
opts = []
for k, w in zip(keys, W):
    n = np.array(data[k]['n']); inf = 1-np.array(data[k]['F'])
    keep = inf < 0.1
    opts.append(list(zip(n[keep], inf[keep])))
    print(f"a{k:2d} w={w:2d} {data[k]['title'][:45]:45s} options(n,1-F)={[(int(a), round(b,5)) for a,b in opts[-1]]}")
def enum(idx):
    I = np.zeros(1); L = np.zeros(1); C = [()]
    for i in idx:
        o = opts[i]
        I = (I[:,None] + np.array([W[i]*x[1] for x in o])[None,:]).ravel()
        L = (L[:,None] + np.array([W[i]*x[0] for x in o])[None,:]).ravel()
        C = [c+(j,) for c in C for j in range(len(o))]
    return I, L, C
h = 10
I1, L1, C1 = enum(range(h)); I2, L2, C2 = enum(range(h, 19))
o2 = np.argsort(I2); I2s = I2[o2]
for budget in (0.1, 0.01):
    # notebook rule: maximize I subject to I < budget
    best = (-1, None, None)
    pos = np.searchsorted(I2s, budget - I1, side='left') - 1
    for k in np.nonzero(pos >= 0)[0]:
        j = o2[pos[k]]; I = I1[k] + I2[j]
        if I < budget and I > best[0]: best = (I, C1[k]+C2[j], L1[k]+L2[j])
    # true minimum of weighted layers subject to I < budget
    bl = (1e18, None, None)
    o1 = np.argsort(I1)
    for k in range(len(I1)):
        ok = I2 < budget - I1[k]
        if ok.any():
            j = np.nonzero(ok)[0][np.argmin(L2[ok])]
            if L1[k]+L2[j] < bl[0]: bl = (L1[k]+L2[j], C1[k]+C2[j], I1[k]+I2[j])
    print(f"budget {budget}: notebook rule (max weighted infidelity < budget): I={best[0]}, idx={best[1]}, weighted layers={best[2]}")
    print(f"budget {budget}: true min weighted layers: L={bl[0]}, idx={bl[1]}, I={bl[2]}")
    print("   min achievable weighted infidelity:", I1.min()+I2.min())

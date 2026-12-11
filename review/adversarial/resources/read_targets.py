"""Parse target JSON files (data only, no execution) and print them as permutations."""
import json, sys, numpy as np
def load(path):
    d = json.load(open(path))
    if isinstance(d, dict):
        keys = list(d.keys())
        for k in ('target','U','matrix','target_real','re'):
            pass
        return d
    return d
def tomat(d):
    if isinstance(d, dict):
        if 'real' in d and 'imag' in d: return np.array(d['real'])+1j*np.array(d['imag'])
        for k in ('target','U','matrix','unitary'):
            if k in d: return tomat(d[k])
        print("keys:", list(d.keys())); return None
    a = np.array(d)
    if a.ndim == 3 and a.shape[-1] == 2: return a[...,0]+1j*a[...,1]
    return a.astype(complex)
for p in sys.argv[1:]:
    d = load(p); M = tomat(d)
    print("==", p, None if M is None else M.shape)
    if M is None: continue
    np.set_printoptions(linewidth=200, precision=3, suppress=True)
    perm = []
    for j in range(M.shape[1]):
        nz = np.nonzero(np.abs(M[:, j]) > 1e-6)[0]
        perm.append(tuple(nz.tolist()) if len(nz) != 1 else int(nz[0]))
    print("col j -> row:", perm)
    ph = [complex(np.round(M[perm[j], j], 3)) if isinstance(perm[j], int) else None for j in range(M.shape[1])]
    if len(set(ph)) > 1: print("entries:", ph)

"""Independent Sigma(36x3) model. g = w^p C^q E^r V^s, a = 9p+3q+r, b = s."""
import numpy as np, itertools
w = np.exp(2j*np.pi/3)
W = w*np.eye(3)
C = np.diag([1, w, w**2])
E = np.roll(np.eye(3), 1, axis=1)       # E = [[0,1,0],[0,0,1],[1,0,0]] as printed in paper
F = np.array([[w**(j*k) for k in range(3)] for j in range(3)])/np.sqrt(3)
V = F/1j
mp = np.linalg.matrix_power
def mat(p, q, r, s):
    return mp(W, p) @ mp(C, q) @ mp(E, r) @ mp(V, s)
ELEMS = [(p, q, r, s) for s in range(4) for p in range(3) for q in range(3) for r in range(3)]
MATS = {e: mat(*e) for e in ELEMS}
def idx(p, q, r, s): return (9*p+3*q+r, s)
def find(M):
    for e, X in MATS.items():
        if np.allclose(M, X, atol=1e-9): return e
    raise ValueError("not in group")
def lin(e): a, b = idx(*e); return 27*b + a
assert len({find(MATS[a] @ MATS[b]) for a in ELEMS[:5] for b in ELEMS}) == 108

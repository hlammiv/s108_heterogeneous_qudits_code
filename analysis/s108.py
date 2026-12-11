"""Shared Sigma(36x3) construction used by the analysis scripts.

g = w^p C^q E^r V^s  <->  register |a>_27 |b>_4 with a = 9p + 3q + r, b = s.
Generators (paper Sec. III, with C = diag(1, w, w^2)):
  w = e^{2 pi i/3}, C = diag(1,w,w^2), E = cyclic shift, V = F/(i), F the 3x3 DFT/sqrt3.
"""
import itertools
import numpy as np

w = np.exp(2j * np.pi / 3)
C = np.diag([1, w, w**2])
E = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], complex)
F = np.array([[1, 1, 1], [1, w, w**2], [1, w**2, w]]) / np.sqrt(3)
V = F / 1j
mp = np.linalg.matrix_power


def element(a, b):
    p, q, r = a // 9, (a // 3) % 3, a % 3
    return w**p * mp(C, q) @ mp(E, r) @ mp(V, b)


ELEMS = [element(a, b) for a in range(27) for b in range(4)]   # index k = 4a + b
LABELS = [(a, b) for a in range(27) for b in range(4)]


def index(M):
    for k, X in enumerate(ELEMS):
        if np.allclose(X, M):
            return k
    raise ValueError("not a group element")


def check_relations():
    ok = {
        "EC = w C E": np.allclose(E @ C, w * C @ E),
        "VC = E V": np.allclose(V @ C, E @ V),
        "VE = C^2 V": np.allclose(V @ E, mp(C, 2) @ V),
        "V^4 = 1": np.allclose(mp(V, 4), np.eye(3)),
        "108 distinct": len({index(X) for X in ELEMS}) == 108,
    }
    return ok


def cycles(perm):
    """Cycle decomposition of a permutation given as a list i -> perm[i]."""
    seen, out = set(), []
    for i in range(len(perm)):
        if i in seen:
            continue
        c, j = [], i
        while j not in seen:
            seen.add(j); c.append(j); j = perm[j]
        out.append(c)
    return out


def n_transpositions(perm):
    return sum(len(c) - 1 for c in cycles(perm))

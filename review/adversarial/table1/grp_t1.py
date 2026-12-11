"""Independent Sigma(36x3) group + piece targets (nothing imported from the project).

Encoding: g = w^p C^q E^r V^s  <->  |a = 9p+3q+r>|b = s>,  flat index 4a+b.
C = diag(1,w,w^2), E = [[0,1,0],[0,0,1],[1,0,0]], F3[j,k] = w^{jk}/sqrt3, V = F3 / i.
"""
import itertools
import numpy as np

w = np.exp(2j * np.pi / 3)
C = np.diag([1, w, w * w])
E = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], complex)
F3 = np.array([[w ** (j * k) for k in range(3)] for j in range(3)]) / np.sqrt(3)
V = F3 / 1j
mpow = np.linalg.matrix_power
Vi = np.linalg.inv(V)


def h_of(a):
    p, q, r = a // 9, (a // 3) % 3, a % 3
    return w ** p * mpow(C, q) @ mpow(E, r)


H27 = [h_of(a) for a in range(27)]
G = [H27[a] @ mpow(V, s) for a in range(27) for s in range(4)]      # index 4a+s


def _key(M):
    return tuple(np.round(M, 8).flatten())


KEY = {_key(M): k for k, M in enumerate(G)}
assert len(KEY) == 108, "encoding not injective"
KEY27 = {_key(M): a for a, M in enumerate(H27)}


def idx(M):
    return KEY[_key(M)]


def idx27(M):
    return KEY27[_key(M)]


MUL = np.array([[idx(X @ Y) for Y in G] for X in G])
INV = np.array([idx(np.linalg.inv(X)) for X in G])
RETR = np.array([np.trace(X).real for X in G])
# closure check: multiplication table is a group table
assert all(sorted(row) == list(range(108)) for row in MUL)


def perm_mat(f, n):
    P = np.zeros((n, n), complex)
    for i in range(n):
        P[f(i), i] = 1
    return P


def p27(fn):
    def f(a):
        p, q, r = fn(a // 9, (a // 3) % 3, a % 3)
        return 9 * (p % 3) + 3 * (q % 3) + (r % 3)
    return perm_mat(f, 27)


def kron(*ms):
    out = np.eye(1)
    for m in ms:
        out = np.kron(out, m)
    return out


I3 = np.eye(3)
Hd = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
CONJ = perm_mat(lambda a: idx27(V @ H27[a] @ Vi), 27)          # h -> V h V^-1
INV27 = perm_mat(lambda a: idx27(np.linalg.inv(H27[a])), 27)   # h -> h^-1
MP = perm_mat(lambda a: idx27(w * H27[a]), 27)                 # h -> w h
MQ = perm_mat(lambda a: idx27(C @ H27[a]), 27)                 # h -> C h
MR = perm_mat(lambda a: idx27(E @ H27[a]), 27)                 # h -> E h


def blk(lo, M9):
    U = np.eye(27, dtype=complex)
    U[lo:lo + 9, lo:lo + 9] = M9
    return U


def joint(blocks):  # sum_b |b><b| (x) blocks[b], basis 4a+b
    M = np.zeros((108, 108), complex)
    for b in range(4):
        M[b::4, b::4] = blocks[b]
    return M


TARGETS = {
    "UCONJ": CONJ, "INV27": INV27,
    "INV4": perm_mat(lambda s: (-s) % 4, 4),
    "MP": MP, "MQ": MQ, "MR": MR,
    "X4": perm_mat(lambda s: (s + 1) % 4, 4), "X4SQ": perm_mat(lambda s: (s + 2) % 4, 4),
    # FFT stages (corrected forms of analysis/uf_assembly_check.py, rebuilt here)
    "FFT_Z3": -kron(F3, F3, I3),
    "T27": p27(lambda p, q, r: (p, q + p * r, r)),
    "DFT27": kron(I3, I3, F3),
    "T54": p27(lambda p, q, r: (p, -q, -r if p == 0 else r)),
    "H54": np.kron(Hd, np.eye(2)), "HS": np.kron(np.eye(2), Hd),
    "LU": blk(0, p27(lambda p, q, r: (p, r, -q))[:9, :9]),
    "LV": blk(9, np.kron(1j * V, I3)),
    "LVB": blk(18, np.kron(1j * V.conj(), I3)),
    "CUCONJ": joint([mpow(CONJ, b) for b in range(4)]),
}

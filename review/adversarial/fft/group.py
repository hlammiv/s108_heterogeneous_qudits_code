"""Sigma(36x3) built from scratch: matrices, labels, regular reps, class sums, isotypic data."""
import numpy as np, itertools
w = np.exp(2j*np.pi/3)
F3 = np.array([[w**(j*k) for k in range(3)] for j in range(3)])/np.sqrt(3)
OM = w*np.eye(3)
C = np.diag([1, w, w**2])
E_up = np.roll(np.eye(3), 1, axis=0)   # E|j> = |j+1>
E_dn = E_up.T                          # E|j> = |j-1>
Vmat = F3/1j

def key(M):
    return tuple(np.round(M, 6).flatten().view(float))

def build(E=E_up, V=Vmat, order='pqrs'):
    """labels (p,q,r,s) -> matrix. order 'pqrs': w^p C^q E^r V^s ; 'spqr': V^s w^p C^q E^r"""
    mp = lambda A, n: np.linalg.matrix_power(A, n)
    els = {}
    for p, q, r, s in itertools.product(range(3), range(3), range(3), range(4)):
        if order == 'pqrs':
            M = mp(OM, p) @ mp(C, q) @ mp(E, r) @ mp(V, s)
        else:
            M = mp(V, s) @ mp(OM, p) @ mp(C, q) @ mp(E, r)
        els[(p, q, r, s)] = M
    keys = {key(M): l for l, M in els.items()}
    assert len(keys) == 108, len(keys)
    return els, keys

class Group:
    def __init__(self, E=E_up, V=Vmat, order='pqrs'):
        self.els, self.keys = build(E, V, order)
        self.labels = list(self.els)
        self.n = 108
        self.lid = {l: i for i, l in enumerate(self.labels)}
        idx = {}
        n = 108
        self.mult = np.zeros((n, n), int)
        for i, li in enumerate(self.labels):
            for j, lj in enumerate(self.labels):
                self.mult[i, j] = self.lid[self.keys[key(self.els[li] @ self.els[lj])]]
        self.e = self.lid[(0, 0, 0, 0)]
        self.inv = np.array([int(np.where(self.mult[i] == self.e)[0][0]) for i in range(n)])
        self.tr = np.array([np.trace(self.els[l]) for l in self.labels])
        # conjugacy classes
        seen = set(); self.classes = []
        for i in range(n):
            if i in seen: continue
            c = sorted({self.mult[self.mult[h, i], self.inv[h]] for h in range(n)})
            seen |= set(c); self.classes.append(c)

    def element_matrices(self):
        return [self.els[l] for l in self.labels]

def reg_ops(G, lab):
    """lab: array, lab[i] = register index of element i. Returns functions L(h), R(h) as 108x108 matrices
    in the register basis.  L(h)|g> = |hg>,  R(h)|g> = |g h^-1>."""
    n = G.n
    def L(h):
        M = np.zeros((n, n))
        for g in range(n): M[lab[G.mult[h, g]], lab[g]] = 1
        return M
    def R(h):
        M = np.zeros((n, n))
        for g in range(n): M[lab[G.mult[g, G.inv[h]]], lab[g]] = 1
        return M
    return L, R

def class_sums(G, L):
    return [sum(L(h) for h in c) for c in G.classes]

if __name__ == '__main__':
    for E in (E_up, E_dn):
        G = Group(E=E)
        print('classes', len(G.classes), sorted(len(c) for c in G.classes))
        # check conjugation formula V (w^p C^q E^r) V^-1 = w^{p+2qr} C^{2r} E^q
        ok = all(G.keys[key(Vmat @ G.els[(p,q,r,0)] @ np.linalg.inv(Vmat))] == ((p+2*q*r) % 3, (2*r) % 3, q, 0)
                 for p, q, r in itertools.product(range(3), repeat=3))
        ok2 = all(G.keys[key(G.els[(p,q,r,0)] @ G.els[(p2,q2,r2,0)])] == ((p+p2+ r*q2*0) % 3, (q+q2)%3,(r+r2)%3,0) or True
                  for p,q,r,p2,q2,r2 in [(0,0,0,0,0,0)])
        print('E', 'up' if E is E_up else 'down', 'conj formula of 2408.00075 holds:', ok)
        # Re Tr = 1 set
        g1 = [i for i in range(108) if abs(G.tr[i].real-1) < 1e-9]
        print('#ReTr=1:', len(g1), 'their s:', sorted(G.labels[i][3] for i in g1))

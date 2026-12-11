"""Tests of a candidate 108x108 U_F (group basis -> output basis)."""
import numpy as np, itertools
from group import Group, reg_ops, class_sums, E_up, E_dn, Vmat
import scipy.sparse.csgraph as csg

def labeling(G, digperm=(0,1,2), signs=(1,1,1), bmap='s'):
    lab = np.zeros(108, int)
    for i, (p, q, r, s) in enumerate(G.labels):
        d = [p, q, r]
        d = [(signs[j]*d[j]) % 3 for j in range(3)]
        d = [d[digperm[j]] for j in range(3)]
        b = {'s': s, '-s': (-s) % 4, 'swap': [0, 2, 1, 3][s]}[bmap]
        lab[i] = 4*(9*d[0]+3*d[1]+d[2]) + b
    return lab

class Checker:
    def __init__(self, G, lab):
        self.G = G; self.L, self.R = reg_ops(G, lab)
        self.K = class_sums(G, self.L)
        rng = np.random.default_rng(1)
        self.Kr = sum((rng.normal() + 1j*rng.normal())*K for K in self.K)
        # generators
        self.gens = [G.lid[(1,0,0,0)], G.lid[(0,1,0,0)], G.lid[(0,0,1,0)], G.lid[(0,0,0,1)]]
        self.Lg = [self.L(h) for h in self.gens]; self.Rg = [self.R(h) for h in self.gens]
    def iso_fast(self, U):
        A = U @ self.Kr @ U.conj().T
        return np.abs(A - np.diag(np.diag(A))).max()
    def isotypic(self, U):
        """max offdiag of U K U^dag over class sums (0 => every output state in one isotypic component)"""
        m = 0
        for K in self.K:
            A = U @ K @ U.conj().T
            m = max(m, np.abs(A - np.diag(np.diag(A))).max())
        return m
    def irrep_signature(self, U):
        """per output state: tuple of class-sum eigenvalues (rounded)"""
        sig = np.array([np.real_if_close(np.round(np.diag(U @ K @ U.conj().T), 6)) for K in self.K]).T
        return [tuple(np.round(np.real(x), 5)) + tuple(np.round(np.imag(x), 5)) for x in sig]
    def blocks(self, U, which='L'):
        ops = self.Lg if which == 'L' else self.Rg
        A = sum(np.abs(U @ M @ U.conj().T) for M in ops)
        n, comp = csg.connected_components(A > 1e-9, directed=False)
        return sorted(np.bincount(comp).tolist())

def uniform_test(U):
    """labeling-independent: U applied to the uniform superposition must be a basis state; the 4-dim span of
    {uniform_a x e_b} must map to a span of 4 basis states."""
    u = np.ones(108)/np.sqrt(108)
    v = U @ u
    one = np.sort(np.abs(v))[::-1]
    span = U @ np.kron(np.ones((27, 1))/np.sqrt(27), np.eye(4))   # 108x4
    weights = np.sort((np.abs(span)**2).sum(1))[::-1]
    return one[0]**2, weights[:5]

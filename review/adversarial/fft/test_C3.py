"""C3: for each passing corrected chain (canonical labeling), find which irrep (and Z4 label k) sits on each output
level (a,b); compute f on each level; build the claimed phase gate and check U_F^dag Uphase U_F = exp(-i theta H_E)
(up to global phase), H_E = 18 - sum_Gamma L(g) [kinetic/electric term]."""
import numpy as np, itertools, collections
from scipy.linalg import expm
from group import *
from stages import *
from fftcheck import *
G = Group(E=E_dn); lab = labeling(G)
ch = Checker(G, lab)
L, R = ch.L, ch.R
Gam = [i for i in range(108) if abs(G.tr[i].real-1) < 1e-9]
HE = 18*np.eye(108) - sum(L(g) for g in Gam)
# irreps by characters: identify k and type from projectors built from my own irreps
def proj(chi, d):  # chi: function element-index -> character value
    return d/108*sum(np.conj(chi(g))*L(g) for g in range(108))
chis = {}
for k in range(4):
    chis[('1', k)] = (lambda g, k=k: 1j**(k*G.labels[g][3]), 1)
    chis[('3', k)] = (lambda g, k=k: np.trace(G.els[G.labels[g]])*1j**(k*G.labels[g][3]), 3)
    chis[('3b', k)] = (lambda g, k=k: np.conj(np.trace(G.els[G.labels[g]]))*1j**(k*G.labels[g][3]), 3)
Ps = {kk: proj(*v) for kk, v in chis.items()}
P4 = np.eye(108) - sum(Ps.values()); Ps[('4', '-')] = P4
def assignment(U):
    tab = {}
    for a in range(27):
        for b in range(4):
            e = U.conj().T[:, 4*a+b]   # group-basis vector of output state |a,b>
            hits = [kk for kk, P in Ps.items() if np.linalg.norm(P@e) > 1-1e-8]
            tab[(a, b)] = hits[0] if len(hits) == 1 else None
    return tab
def claimed_phase(theta, sign3=+1):
    D = np.zeros(108, complex)
    for a in range(27):
        for b in range(4):
            ph1 = 18*theta*(a == 0); ph3 = 6*theta*(a >= 9)
            ph = {0: -ph1, 1: ph1, 2: sign3*ph3, 3: -sign3*ph3}[b]
            D[4*a+b] = np.exp(1j*ph)
    return np.diag(D)
def summarize(tab):
    s = {}
    s['1d on (a,b)'] = {ab: kk[1] for ab, kk in tab.items() if kk and kk[0] == '1'}
    k3 = collections.defaultdict(set); k3b = collections.defaultdict(set)
    for (a, b), kk in tab.items():
        if kk and kk[0] == '3': k3[b].add((kk[1], 'a in %d..%d' % (9*(a//9), 9*(a//9)+8)))
        if kk and kk[0] == '3b': k3b[b].add((kk[1], 'a in %d..%d' % (9*(a//9), 9*(a//9)+8)))
    s['3 : b -> (k, a-range)'] = dict(k3); s['3bar: b -> (k, a-range)'] = dict(k3b)
    s['4d levels'] = sorted({a for (a, b), kk in tab.items() if kk and kk[0] == '4'})
    return s
theta = 0.37
target = expm(-1j*theta*HE)   # kinetic-term evolution; check sign both ways
for vph, lamS, Uv in itertools.product([1j, -1j], ['all', 'a0_or_pnz'], ['minus_i', 'plus_i']):
    st = ref_stages(1, 2, vph, lamS, Uv, 'circuit', 1)
    U = assemble(st)
    if ch.iso_fast(U) > 1e-8: continue
    tab = assignment(U)
    assert all(v is not None for v in tab.values())
    # f per output level
    fl = {ab: np.real(U[4*ab[0]+ab[1]] @ HE @ U.conj().T[:, 4*ab[0]+ab[1]]) for ab in tab}
    print('=== vph', vph, 'LambdaS', lamS, 'U', Uv, ' blocks L', collections.Counter(ch.blocks(U, 'L')), ' R', collections.Counter(ch.blocks(U, 'R')))
    for kk, vv in summarize(tab).items(): print('   ', kk, vv)
    for sign3 in (+1, -1):
        for sgn in (+1, -1):
            Up = claimed_phase(sgn*theta, sign3)
            Wm = U.conj().T @ Up @ U
            c = np.trace(Wm @ target.conj().T)/108
            err = np.abs(Wm - c*target).max()
            if err < 1e-8: print(f'    claimed phase gate (phi3 sign {sign3:+d}, theta sign {sgn:+d}) reproduces exp(-i theta H_E) up to phase {np.round(c,4)}, 18theta={np.round(np.exp(1j*18*theta),4)}')
    print('    f values on levels:', sorted(collections.Counter(np.round(list(fl.values()), 6)).items()))

"""Electric-term spectrum of Sigma(36x3) with Gamma = {g : Re Tr g = 1} (18 elements), computed three ways:
 (1) directly: eigenvalues of |Gamma| - sum_{g in Gamma} L(g) on the 108-dim regular rep;
 (2) f(rho) = |Gamma| - (1/d) sum_Gamma chi_rho(g) from characters obtained by class-sum diagonalization;
 (3) literally using the irrep formulas printed in 2405.05973 (Gustafson:2024kym), to locate the source of
     lambda_{1,2} = 2(9 +- sqrt3)."""
import numpy as np, itertools, collections
from group import *
G = Group(E=E_dn)   # E = [[0,1,0],[0,0,1],[1,0,0]] as printed in 2405.05973
lab = np.arange(108)
L, R = reg_ops(G, lab)
Gam = [i for i in range(108) if abs(G.tr[i].real - 1) < 1e-9]
assert len(Gam) == 18
# closed under inversion and conjugation?
print('Gamma closed under inverse:', set(G.inv[Gam]) == set(Gam))
print('Gamma union of classes:', all(set(c) <= set(Gam) or not set(c) & set(Gam) for c in G.classes))
H = 18*np.eye(108) - sum(L(g) for g in Gam)
ev = np.linalg.eigvalsh((H + H.T)/2)
print('(1) spectrum of 18 - sum_Gamma L(g):', sorted(collections.Counter(np.round(ev, 6)).items()))
# (2) via defining-rep based irreps: 1-d lambda_k, 3 x lambda_k, 3bar x lambda_k, and 4-d from character orthogonality
def chi1(k, l): return 1j**(k*l[3])
mats = G.els
f = {}
for k in range(4):
    f[('1d', k)] = 18 - sum(chi1(k, G.labels[g]) for g in Gam).real
    f[('3', k)] = 18 - sum(np.trace(mats[G.labels[g]])*chi1(k, G.labels[g]) for g in Gam).real/3
    f[('3bar', k)] = 18 - sum(np.trace(mats[G.labels[g]]).conj()*chi1(k, G.labels[g]) for g in Gam).real/3
for kk, v in f.items(): print('(2)', kk, round(v, 6))
# 4-d: total trace of sum over Gamma in reg rep = 0 => remaining weight
# check: sum_rho d_rho^2 f(rho) = trace(H) = 18*108
s = sum(v*(1 if kk[0] == '1d' else 9) for kk, v in f.items())
f4 = (18*108 - s)/32
print('(2) implied f for the two 4-d irreps (average):', f4)
# multiplicities check formula f = 18 - 18 w cos(pi k/2)
for kk, v in f.items():
    wgt = 1 if kk[0] == '1d' else 1/3
    print('    formula check', kk, np.isclose(v, 18 - 18*wgt*np.cos(np.pi*kk[1]/2)))
# (3) literal irreps of 2405.05973 eq. for 3d:  (-1)^{abt} w^{(1+b)p} C^{(1+b)q} E^r (i^a V)^{2s+(-1)^b t}, g = w^p C^q E^r V^{2s+t}
mp = np.linalg.matrix_power
def rho3_lit(a, b, lab_):
    p, q, r, n = lab_; s_, t_ = n//2, n % 2
    e = 2*s_ + (-1)**b*t_
    Vp = mp(1j**a*Vmat, e % 4) if e >= 0 else mp(np.linalg.inv(1j**a*Vmat), -e)
    return (-1)**(a*b*t_) * w**((1+b)*p) * mp(C, (1+b)*q) @ mp(E_dn, r) @ Vp
print('(3) literal 2405.05973 3-d "irreps":')
for a, b in itertools.product(range(4), range(2)):
    homo = max(np.abs(rho3_lit(a, b, G.labels[G.mult[i, j]]) - rho3_lit(a, b, G.labels[i]) @ rho3_lit(a, b, G.labels[j])).max()
               for i in range(108) for j in range(108))
    fl = 18 - sum(np.trace(rho3_lit(a, b, G.labels[g])) for g in Gam)/3
    print(f'   a={a} b={b}: f = {np.round(fl,6)}   homomorphism error = {homo:.3g}')
print('2(9+sqrt3)=', 2*(9+np.sqrt(3)), ' -2(-9+sqrt3)=', -2*(-9+np.sqrt(3)))

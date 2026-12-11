"""Phase gate check for Sigma(36x3): electric-term spectrum f(rho) and its structure on |a>_27|b>_4.
Run: python3 analysis/phase_gate_check.py"""
import numpy as np, itertools
np.set_printoptions(precision=3, suppress=True, linewidth=160)
w=np.exp(2j*np.pi/3)
F=np.array([[1,1,1],[1,w,w**2],[1,w**2,w]])/np.sqrt(3)
C=np.diag([1,w,w**2]); E=np.array([[0,1,0],[0,0,1],[1,0,0]],complex); V=F/1j
mp=np.linalg.matrix_power
# register encoding: g = w^p C^q E^r V^s  <->  |a = 9p+3q+r>_27 |b = s>_4  (index k = 4a+b)
els=[];lab=[]
for p,q,r,s in itertools.product(range(3),range(3),range(3),range(4)):
    els.append(w**p*mp(C,q)@mp(E,r)@mp(V,s)); lab.append((9*p+3*q+r,s))
N=len(els)
def idx(M):
    for k,X in enumerate(els):
        if np.allclose(X,M): return k
    raise ValueError
assert len({idx(X) for X in els})==108, "not 108 distinct"
print("V^4 = 1:",np.allclose(mp(V,4),np.eye(3)), "| V^2 =",np.round(mp(V,2).real,3).tolist())
mult=np.array([[idx(X@Y) for Y in els] for X in els])   # mult[i,j] = idx(g_i g_j)
Gam=[k for k,X in enumerate(els) if abs(np.trace(X).real-1)<1e-9]
print("|Gamma| (Re Tr g = 1):",len(Gam))
# electric term on the group register: H_E = sum_{gam} (1 - L_gam),  L_gam|g> = |gam g>
H=len(Gam)*np.eye(N)
for gm in Gam:
    for j in range(N): H[mult[gm,j],j]-=1
ev=np.round(np.linalg.eigvalsh(H),6)
vals,cnt=np.unique(ev,return_counts=True)
print("f(rho) values and multiplicities (sum d_rho^2):",list(zip(vals.round(4),cnt)))
print("lambda1=2(9+sqrt3)=%.4f  lambda2=-2(-9+sqrt3)=%.4f"%(2*(9+np.sqrt(3)),-2*(-9+np.sqrt(3))))
# --- structure on a (x) b:  Delta(27) Fourier transform on the a register only
D27=[k for k in range(N) if lab[k][1]==0]                  # s=0 elements, index by a
aidx={lab[k][0]:k for k in D27}
# regular rep of Delta(27) and its isotypic projectors via class sums (characters from 3-d rep + 1-d)
# Build Delta(27) irreps: 9 one-dim chi_{m,n}(w^p C^q E^r)=w^{m q + n r}, two 3-dim (fundamental, conj)
def d27rep(a,kind):
    p,q,r=a//9,(a//3)%3,a%3
    if kind[0]=='1': m,n=kind[1]; return np.array([[w**(m*q+n*r)]])
    M=w**p*mp(C,q)@mp(E,r); return M if kind=='3' else M.conj()
kinds=[('1',(m,n)) for m in range(3) for n in range(3)]+['3','3b']
# unitary FFT on Delta(27): rows |rho,i,j>, columns |a>
rows=[];names=[]
for kd in kinds:
    d=1 if kd[0]=='1' else 3
    for i in range(d):
        for j in range(d):
            rows.append([np.sqrt(d/27)*d27rep(a,kd)[i,j] for a in range(27)]); names.append((kd if kd[0]!='1' else 'chi%d%d'%kd[1],i,j))
F27=np.array(rows); assert np.allclose(F27@F27.conj().T,np.eye(27))
W=np.kron(F27,np.eye(4))             # acts on a only
Ht=W@H@W.conj().T                     # electric term after Delta(27) FFT on a
blk=[n[0] for n in names]
# which a-blocks does H_E couple, and does it act nontrivially on b within a block?
groups={}
for ai,bl in enumerate(blk): groups.setdefault(bl,[]).append(ai)
print("\nAfter FFT_Delta27 on |a>: coupling between Delta(27)-irrep blocks of |a> (nonzero => mixed):")
for g1 in groups:
    s=[g2 for g2 in groups if g2!=g1 and np.abs(Ht[np.ix_([4*a+b for a in groups[g1] for b in range(4)],[4*a+b for a in groups[g2] for b in range(4)])]).max()>1e-9]
    print("  %-6s couples to %s"%(g1,s))
print("\nWithin-block structure of H_E after FFT_Delta27 on a (offdiag in (a,b) basis?):")
for g1,ais in groups.items():
    ii=[4*a+b for a in ais for b in range(4)]
    B=Ht[np.ix_(ii,ii)]
    od=np.abs(B-np.diag(np.diag(B))).max()
    print("  %-6s dim %2d  diag=%s  offdiag max=%.3f  eig=%s"%(g1,len(ii),np.round(np.diag(B).real,2)[:8],od,np.unique(np.round(np.linalg.eigvalsh(B),4))))
S=[lab[k][1] for k in range(N)]
for kk in range(4):
    f1=18-sum((1j**(kk*S[g])) for g in Gam).real
    f3=18-sum(np.trace(els[g])*1j**(kk*S[g]) for g in Gam).real/3
    f3b=18-sum(np.trace(els[g]).conj()*1j**(kk*S[g]) for g in Gam).real/3
    print("Z4 char k=%d:  f(1_k)=%5.1f   f(3 x 1_k)=%5.1f   f(3bar x 1_k)=%5.1f"%(kk,f1,f3,f3b))
# check s -> i^{ks} is a homomorphism (Delta27 normal, V generates quotient)
print("hom check:",all(np.isclose(1j**(S[mult[i,j]]),1j**(S[i]+S[j])) for i in range(N) for j in range(N)))
print("s-values in Gamma:",sorted(S[g] for g in Gam))

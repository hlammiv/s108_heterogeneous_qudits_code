"""Delta(27) sub-FFT on |a>_27 alone. Group Delta(27) = {w^p C^q E^r}. Scan input labelings
(digit permutation x trit signs x E convention x product order), stage dagger choices, and Phi27 options.
Report which (Z3, T27, DFT27, Phi27) assemblies make every output state lie in one Delta(27) isotypic component."""
import numpy as np, itertools, collections
from group import w, F3, OM, C, E_up, E_dn, key
from stages import denis, perm27, diag27, k3, I3
mp=np.linalg.matrix_power
def d27(E, order):
    els={}
    for p,q,r in itertools.product(range(3),repeat=3):
        A=[mp(OM,p),mp(C,q),mp(E,r)]
        M=A[0]@A[1]@A[2] if order=='pqr' else A[2]@A[1]@A[0]
        els[(p,q,r)]=M
    return els
def checker(els, digperm, signs):
    labs=list(els); keys={key(M):l for l,M in els.items()}; assert len(keys)==27
    def idx(l):
        d=[(signs[j]*l[j])%3 for j in range(3)]; d=[d[digperm[j]] for j in range(3)]
        return 9*d[0]+3*d[1]+d[2]
    def Lop(h):
        M=np.zeros((27,27))
        for g in labs: M[idx(keys[key(els[h]@els[g])]),idx(g)]=1
        return M
    Ls={l:Lop(l) for l in labs}
    # classes
    cls=[];seen=set()
    for g in labs:
        if g in seen: continue
        c={keys[key(els[h]@els[g]@np.linalg.inv(els[h]))] for h in labs}; seen|=c; cls.append(c)
    rng=np.random.default_rng(0)
    Kr=sum((rng.normal()+1j*rng.normal())*sum(Ls[g] for g in c) for c in cls)
    return Kr, Ls
def offdiag(U,K):
    A=U@K@U.conj().T; return np.abs(A-np.diag(np.diag(A))).max()
X=np.roll(I3,1,axis=0)
ref = {'Z3':k3(F3,F3,I3),'T27':perm27(lambda p,q,r:(p,(q+p*r)%3,r)),'T27m':perm27(lambda p,q,r:(p,(q-p*r)%3,r)),'DFT27':k3(I3,I3,F3)}
phis={'none':np.eye(27)}
for e in (1,2): phis[f'w^{e}pqr']=diag27(lambda p,q,r,e=e:w**(e*p*q*r))
results=collections.defaultdict(list)
for Ename,E in [('dn',E_dn),('up',E_up)]:
  for order in ['pqr','rqp']:
    els=d27(E,order)
    for digperm in itertools.permutations(range(3)):
      for signs in itertools.product([1,-1],repeat=3):
        Kr,_=checker(els,digperm,signs)
        for src in ['denis','ref','ref_m']:
          for dmask in itertools.product([0,1],repeat=3):
            if src=='denis': Ms=[denis(k) for k in ['Z3','T27','DFT27']]
            else: Ms=[ref['Z3'], ref['T27' if src=='ref' else 'T27m'], ref['DFT27']]
            Ms=[M.conj().T if d else M for M,d in zip(Ms,dmask)]
            for pn,Ph in phis.items():
              U=Ph@Ms[2]@Ms[1]@Ms[0]
              for nm,UU in [('U',U),('Udag',U.conj().T)]:
                if offdiag(UU,Kr)<1e-8: results[src].append((Ename,order,digperm,signs,dmask,pn,nm))
for src in ['denis','ref','ref_m']:
    print(src,'# passing (labeling,dagger,phi) configs:',len(results[src]))
    for r in results[src][:3]: print('   e.g.',r)

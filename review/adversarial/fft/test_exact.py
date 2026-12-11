"""Exactness beyond isotypic adaptation: in each irrep sector, are the d copies of the L-blocks identical matrices
(U L(h) U^dag = rho(h) x 1 up to ordering)? Compare with Phi54 choices (reference circuit / Denis / identity)."""
import numpy as np, itertools, collections
import scipy.sparse.csgraph as csg
from group import *
from stages import *
from fftcheck import *
G=Group(E=E_dn); ch=Checker(G,labeling(G))
def exactness(U):
    A=sum(np.abs(U@M@U.conj().T) for M in ch.Lg)
    n,comp=csg.connected_components(A>1e-9,directed=False)
    blocks=[np.where(comp==c)[0] for c in range(n)]
    sig=ch.irrep_signature(U)
    groups=collections.defaultdict(list)
    for b in blocks: groups[sig[b[0]]].append(b)
    worst=0; mono=True
    for s,bl in groups.items():
        ref=[ (U@M@U.conj().T)[np.ix_(bl[0],bl[0])] for M in ch.Lg]
        for b in bl[1:]:
            mats=[(U@M@U.conj().T)[np.ix_(b,b)] for M in ch.Lg]
            worst=max(worst,max(np.abs(x-y).max() for x,y in zip(mats,ref)))
            # characters must agree (they always do); check same matrices up to unitary equivalence via traces of words
    return len(groups), worst
for pn,Pm in [('circuit',phi54_mat('circuit')),('circuitB',phi54_mat('circuitB')),('denis',denis('PHI54')),('identity',np.eye(27))]:
    for phi27 in ['ref',2,1,None]:
        st=ref_stages(1,phi27 if phi27 is not None else None,1j,'all','minus_i','circuit',1)
        st=apply_overrides(st,{'PHI54':ctrl(Pm,S_HI)})
        U=assemble(st)
        if ch.iso_fast(U)>1e-8: print(pn,phi27,'not isotypic'); continue
        ng,worst=exactness(U)
        print(f'Phi54={pn:9s} Phi27={str(phi27):4s}: irreps {ng}, max diff between copies of same irrep block (sorted order) = {worst:.3g}')

"""Is the required V-block phase (H3 = iV vs Denis's V = -iH3) tied to the Phi54 convention? Canonical labeling.
Phi54 options: reference circuit variants, identity, Denis's stored PHI54, and Denis's PHI54 times -1 on p!=0."""
import numpy as np, itertools, collections
from group import *
from stages import *
from fftcheck import *
G=Group(E=E_dn); ch=Checker(G,labeling(G))
P54={'circ':phi54_mat('circuit'),'circB':phi54_mat('circuitB'),'circC':phi54_mat('circuitC'),'id':np.eye(27),
     'denis':denis('PHI54'),'denis_flip_pnz':denis('PHI54')@np.diag([1]*9+[-1]*18)}
res=collections.defaultdict(list)
for (pn,Pm),vph,lamS,Uv,T54v in itertools.product(P54.items(),[1,1j,-1,-1j],['a0','all','a0_or_pnz',None],['minus_i','plus_i','circuit',('denis',)],['ref','denis']):
    st=ref_stages(1,2,vph,lamS,Uv if isinstance(Uv,str) else 'minus_i','circuit',1)
    ov={'PHI54':ctrl(Pm,S_HI)}
    if not isinstance(Uv,str): ov.update(denis_override('U'))
    if T54v=='denis': ov.update(denis_override('T54'))
    U=assemble(apply_overrides(st,ov))
    for nm,UU in (('U',U),('Udag',U.conj().T)):
        if ch.iso_fast(UU)<1e-8: res[pn].append((vph,lamS,str(Uv),T54v,nm))
for pn,v in res.items():
    print(pn, 'passing', len(v), ' vph:',dict(collections.Counter(x[0] for x in v)),' LS:',dict(collections.Counter(x[1] for x in v)),
          ' U:',dict(collections.Counter(x[2] for x in v)),' T54:',dict(collections.Counter(x[3] for x in v)))
print('phi54 options with no pass:', [p for p in P54 if p not in res])

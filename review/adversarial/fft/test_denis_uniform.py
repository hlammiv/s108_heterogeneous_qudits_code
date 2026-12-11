"""Labeling-independent necessary condition on Denis's assembled stages: the uniform superposition (trivial irrep)
must go to ONE output basis state, and span{uniform_a x |b>} (the four 1-d irreps, for any labeling in which b
fixes the Z4 coset) must go into a span of 4 basis states. Scan all dagger choices and control choices."""
import numpy as np, itertools
from stages import *
from fftcheck import uniform_test
DAGGABLE=['Z3','T27','DFT27','U','V','Vb']
best=[]
subsets=[s for n in range(1,5) for s in itertools.combinations(range(4),n)]
count=0
for dmask in itertools.product([0,1],repeat=6):
    dag=tuple(k for k,m in zip(DAGGABLE,dmask) if m)
    for phi27,lamS,cT,cP,cU in itertools.product([None,1,2],[None,'a0','all','a0_or_pnz'],[S_HI,(0,1)],[S_HI,(0,1)],[T_LO,(0,2)]):
        U=assemble(denis_stages(phi27,lamS,cT,cP,cU,dag))
        for nm,UU in [('U',U),('Udag',U.conj().T)]:
            p1,wts=uniform_test(UU); count+=1
            best.append((p1,wts[3],dag,phi27,lamS,cT,cP,cU,nm))
best.sort(key=lambda x:-x[0])
print('configs tested',count)
print('max overlap^2 of U|uniform> with a single basis state:',best[0][0])
print('top 5:'); [print(b) for b in best[:5]]
# Also Delta(27) part alone (labeling independent): uniform_27 must map to a basis state
from stages import denis
for dag in itertools.product([0,1],repeat=3):
    Ms=[denis(k).conj().T if d else denis(k) for k,d in zip(['Z3','T27','DFT27'],dag)]
    U27=Ms[2]@Ms[1]@Ms[0]
    for nm,UU in [('U',U27),('Udag',U27.conj().T)]:
        v=UU@np.ones(27)/np.sqrt(27)
        print('Delta27 part dag',dag,nm,'max |<k|U|unif>|^2 =',round(np.max(abs(v)**2),4), ' #nonzero', int((abs(v)>1e-9).sum()))

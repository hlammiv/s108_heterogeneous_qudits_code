"""Start from a chain that passes, then swap in each of Denis's targets one at a time (with dagger option and
control-set options) to see whether that single target is compatible with ANY passing chain variant.
Also test the 'corrected' chain claimed in C2 and its sub-variants (V vs iV, Lambda(S) a=0 vs all, U variants)."""
import numpy as np, itertools, collections, sys
from group import *
from stages import *
from fftcheck import *
G=Group(E=E_dn)
ch=Checker(G,labeling(G))
def run(st):
    U=assemble(st); return ch.iso_fast(U)
base=dict(tw_sign=1,phi27='ref',v_phase=1j,lamS='all',U_variant='minus_i',phi54='circuit',chi_sign=1)
print('== claimed-corrected chain variants (labeling a=9p+3q+r, b=V-power, E=[[0,1,0],[0,0,1],[1,0,0]])')
rows=[]
for vph,lamS,Uv,p54,phi27,tw in itertools.product([1,1j,-1,-1j],['a0','all','a0_or_pnz',None],['circuit','minus_i','plus_i'],
                                                 ['circuit','circuitB','circuitC'],['ref',1,2,None],[1,-1]):
    st=ref_stages(tw,phi27,vph,lamS,Uv,p54,1)
    m=run(st)
    rows.append((m<1e-8,vph,lamS,Uv,p54,phi27,tw))
ok=[r for r in rows if r[0]]
print('passing:',len(ok),'of',len(rows))
for key_i,name in [(1,'v_phase'),(2,'LambdaS'),(3,'U'),(4,'Phi54'),(5,'Phi27'),(6,'tw sign')]:
    print('  pass counts by',name, dict(collections.Counter(r[key_i] for r in ok)))


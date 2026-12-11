"""Re-implement (not execute) Denis's Trace_gate cell-0 formula and check that his class label is a function
of Re Tr g under the labeling a=9p+3q+r, b=s, g=w^p C^q E^r V^s (for E up/down and b<->s variants)."""
import numpy as np, itertools, sys
sys.path.insert(0,'/home/hlamm/Desktop/QC/discrete_gates/s108_qudits/review/adversarial/fft')
from group import *
val=np.zeros((27,4))
for p0,p1,q0,q1,r0,r1,t,s in itertools.product(range(2),repeat=8):
    if (p0,p1)==(1,1) or (q0,q1)==(1,1) or (r0,r1)==(1,1): continue
    v0=((1-p0)*(1+(1-t)*(q0*r1+q1*r0)+(1-s)*((1-q0)*(1-r0)+(1-q1)*(1-r1)))+(1-p1)*(t+s*((1-q1)*(1-r0)+(1-q0)*(1-r1))))%2
    v1=((1-t)+(q0+(1-q1))*(r0+(1-r1))*(1-s)*(1-t))%2
    v2=(s+(1-s)*t)%2
    val[9*(p0+2*p1)+3*(q0+2*q1)+(r0+2*r1), t+2*s]=4*v2+2*v1+v0
for Ename,E in [('up',E_up),('dn',E_dn)]:
  for bmap_name,bmap in [('b=s',lambda b:b),('b=-s',lambda b:(-b)%4),('bitswap',lambda b:[0,2,1,3][b])]:
    G=Group(E=E)
    pairs={}
    for (p,q,r,s),M in G.els.items():
        a=9*p+3*q+r; b=bmap(s)
        pairs.setdefault(round(np.trace(M).real,6),set()).add(val[a,b])
    func = all(len(v)==1 for v in pairs.values())
    print(Ename,bmap_name,'Denis class label is a function of ReTr:',func, {k:sorted(v) for k,v in pairs.items()})

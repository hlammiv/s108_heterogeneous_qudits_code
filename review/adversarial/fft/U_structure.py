"""Lambda(U) block on p=0: compare Denis's permutation, multiplication by -i / +i on F9 = F3[x]/(x^2+1) with
(q,r) <-> q*x + r (a = 3q+r), and the literal Fig. (Us108) circuit of 2408.00075. Also: is Denis's map
multiplication by +-i in some discrete-log ordering of F9*?"""
import numpy as np, itertools
from stages import denis, U_mat
def perm_of(M): return {j: int(np.argmax(abs(M[:9, j]))) for j in range(9)}
def cycles(p):
    seen=set(); out=[]
    for s in p:
        if s in seen: continue
        c=[s]; seen.add(s); x=p[s]
        while x!=s: c.append(x); seen.add(x); x=p[x]
        out.append(tuple(c))
    return out
print('Denis U       :', cycles(perm_of(denis('U'))))
for v in ['minus_i','plus_i','circuit']: print(f'{v:14s}:', cycles(perm_of(U_mat(v))))
# F9 arithmetic: element (q,r) = q x + r, x^2 = -1
def mul(u,v):
    (a,b),(c,d)=u,v   # (a x + b)(c x + d) = ac x^2 + (ad+bc) x + bd = (ad+bc) x + (bd - ac)
    return ((a*d+b*c)%3,(b*d-a*c)%3)
els=[(q,r) for q in range(3) for r in range(3) if (q,r)!=(0,0)]
gens=[g for g in els if len({tuple(np.array(g)) for g in [g]}) and len(set(itertools.accumulate([g]*8,lambda x,_:mul(x,g))))==8]
for g in gens:
    order=[g]; 
    for _ in range(7): order.append(mul(order[-1],g))
    lvl={order[k]:k+1 for k in range(8)}   # discrete-log level
    # under this level labeling, Denis's map k->k+2 (mod 8 on 1..8) is multiplication by g^2
    print('generator',g,'g^2 =',mul(g,g),'(x = (1,0) is i; -i = (2,0))', ' discrete-log levels (q,r)->k:',lvl)

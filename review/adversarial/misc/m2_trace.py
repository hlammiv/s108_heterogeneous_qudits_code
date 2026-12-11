"""M2: Table II grouping vs Re Tr; order of H'; X7 gate counts."""
import grp as G, numpy as np, itertools
from collections import Counter
# Table II row -> Re Tr of its classes, from direct computation by (size, order) as in Grimus/2405.05973 ordering:
# C1 (1,1)  C2,C3 (1,3) C4,C5 (12,3) C6 (9,2) C7,C8 (9,6) C9,C12 (9,4) C10,11,13,14 (9,12)
def order(M):
    k=1;Y=M.copy()
    while not np.allclose(Y,np.eye(3)): Y=Y@M;k+=1
    return k
rowof={}
for e,M in G.MATS.items():
    o=order(M); n = {1:0,3:None,2:3,6:4,4:5,12:6}[o]
    if o==3: n = 1 if np.allclose(M, M[0,0]*np.eye(3)) else 2
    rowof[e]=n
rt={}
for e,n in rowof.items(): rt.setdefault(n,set()).add(round(np.trace(G.MATS[e]).real,6))
cnt=Counter(rowof.values())
print("Table II row -> (#elements, Re Tr):",{n:(cnt[n],sorted(rt[n])) for n in range(7)})
print("correct H' =",[list(rt[n])[0] for n in range(7)], " printed: (3,-3/2,-1,-1/2,0,1,1/2)")
# X7|j> = |j+1 mod 7> (paper matrix). Ancilla starts in |6>.
c={G.idx(*e):rowof[e] for e in G.ELEMS}
need={k:(v-6)%7 for k,v in c.items()}
print("(a,b)-controlled X7^k, one gate per element with k!=0:",sum(1 for v in need.values() if v),
      "; counting X7 powers as k single shifts:",sum(need.values()))
# cheaper: b-controlled X7^y_b, a-controlled X7^x_a, then (a,b)-controlled residuals
best=None
for y in itertools.product(range(7),repeat=4):
    cost=sum(1 for v in y if v)
    for a in range(27):
        opts=[]
        for x in range(7):
            opts.append((1 if x else 0)+sum(1 for b in range(4) if (need[(a,b)]-x-y[b])%7))
        cost+=min(opts)
    if best is None or cost<best[0]: best=(cost,y)
print("min gates with b-only, a-only and (a,b) value controls:",best)
# b-only + (a,b) only (no a-only controls)
best2=min((sum(1 for v in y if v)+sum(1 for k,v in need.items() if (v-y[k[1]])%7),y) for y in itertools.product(range(7),repeat=4))
print("min with b-only + (a,b) controls:",best2)
# what start state minimises plain (a,b)-controlled count?
for s0 in range(7): print("start",s0, sum(1 for v in c.values() if v!=s0), end="; ")
print()

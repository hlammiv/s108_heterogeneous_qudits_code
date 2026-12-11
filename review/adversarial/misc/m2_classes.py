import grp as G, numpy as np
from collections import defaultdict
M=G.MATS; inv={e:G.find(np.linalg.inv(M[e])) for e in G.ELEMS}
classes=[]; seen=set()
for e in G.ELEMS:
    if e in seen: continue
    cl={G.find(M[x]@M[e]@M[inv[x]]) for x in G.ELEMS}; seen|=cl; classes.append(cl)
def order(e):
    X=M[e]; k=1; Y=X.copy()
    while not np.allclose(Y,np.eye(3)): Y=Y@X; k+=1
    return k
print(len(classes))
for cl in classes:
    e=min(cl); t=np.trace(M[e]); print(len(cl), order(e), np.round(t,4), round(t.real,4), "rep",e)
rt=defaultdict(int)
for e in G.ELEMS: rt[round(np.trace(M[e]).real,6)]+=1
print(dict(rt))

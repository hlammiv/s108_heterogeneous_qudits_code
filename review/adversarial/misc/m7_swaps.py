"""M7: b-controlled swap count for g -> g^{-1} on |a>_27|b>_4."""
import grp as G, numpy as np, itertools
inv={}
for e in G.ELEMS:
    f=G.find(np.linalg.inv(G.MATS[e])); inv[G.idx(*e)]=G.idx(*f)
def ncycles(perm):
    seen=set(); c=0
    for x in perm:
        if x in seen: continue
        c+=1; y=x
        while y not in seen: seen.add(y); y=perm[y]
    return c
bmap={b:inv[(0,b)][1] for b in range(4)}
print("b -> b':",bmap, " (b' independent of a:", all(inv[(a,b)][1]==bmap[b] for a in range(27) for b in range(4)),")")
counts=[]
for b in range(4):
    pi={a:inv[(a,b)][0] for a in range(27)}
    counts.append(27-ncycles(pi))
print("transpositions per control value b=0..3:",counts,"total",sum(counts))
# check with alternative conventions: E transposed (w <-> w^2 commutation), and V -> V^-1
for name,(Cm,Em,Vm) in {"E^T":(G.C,G.E.T,G.V),"V^-1 as generator":(G.C,G.E,np.linalg.inv(G.V))}.items():
    M={e:G.mp(G.W,e[0])@G.mp(Cm,e[1])@G.mp(Em,e[2])@G.mp(Vm,e[3]) for e in G.ELEMS}
    def fd(X):
        for e,Y in M.items():
            if np.allclose(X,Y): return e
    I={G.idx(*e):G.idx(*fd(np.linalg.inv(M[e]))) for e in G.ELEMS}
    print(name,[27-ncycles({a:I[(a,b)][0] for a in range(27)}) for b in range(4)])

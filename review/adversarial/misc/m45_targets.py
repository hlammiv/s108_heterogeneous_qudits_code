"""M4/M5: identify Denis's stored |a> targets as group maps, scanning conventions."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import itertools, numpy as np, grp as G
from load import *
D27=[(p,q,r) for p in range(3) for q in range(3) for r in range(3)]
H={e:G.mp(G.W,e[0])@G.mp(G.C,e[1])@G.mp(G.E,e[2]) for e in D27}
def fh(M):
    for e,X in H.items():
        if np.allclose(M,X,atol=1e-9): return e
Vi=np.linalg.inv(G.V)
maps={
 "h->h^-1":        lambda e: fh(np.linalg.inv(H[e])),
 "h->V h V^-1":    lambda e: fh(G.V@H[e]@Vi),
 "h->V^-1 h V":    lambda e: fh(Vi@H[e]@G.V),
 "h->V^2 h V^-2":  lambda e: fh(G.V@G.V@H[e]@Vi@Vi),
 "h->(V h V^-1)^-1": lambda e: fh(np.linalg.inv(G.V@H[e]@Vi)),
 "h->V h^-1 V^-1": lambda e: fh(G.V@np.linalg.inv(H[e])@Vi),
 "(p,q,r)->(p+1,r,q)": lambda e:((e[0]+1)%3,e[2],e[1]),
 "(p,q,r)->(p+2qr,2r,q) [paper Uconj]": lambda e:((e[0]+2*e[1]*e[2])%3,2*e[2]%3,e[1]),
 "(p,q,r)->(p+2qr,r,2q) [paper Uconj^-1 eq]": lambda e:((e[0]+2*e[1]*e[2])%3,e[2],2*e[1]%3),
}
def conventions():
    for order in itertools.permutations(range(3)):           # which digit holds p,q,r
        for sg in itertools.product((1,2),repeat=3):          # trit sign flips
            def enc(e,order=order,sg=sg):
                d=[(sg[i]*e[i])%3 for i in range(3)]; dig=[0,0,0]
                for i,pos in enumerate(order): dig[pos]=d[i]
                return 9*dig[0]+3*dig[1]+dig[2]
            yield (order,sg),enc
def classify(pi):
    out=[]
    inv=[0]*27
    for a,b in enumerate(pi): inv[b]=a
    for name,f in maps.items():
        for cv,enc in conventions():
            for side,P in (("T|a>=|pi a>",pi),("transpose",inv)):
                if all(P[enc(e)]==enc(f(e)) for e in D27):
                    out.append((name,cv,side))
    return out
std=lambda cv: cv==((0,1,2),(1,1,1))
for folder in ["Calcolo inversa/10","Calcolo coniugata/10","calcolo inversa della coniugata/10"]:
    T,_=target(os.path.join(ROOT,"Calcolo_inversa",folder,"target_su27.json"))
    ph=np.round(np.angle(T[np.abs(T)>0.5]),6)
    pi=perm(T); r=classify(pi)
    print("==",folder,"| distinct phases:",set(ph.tolist()),"| order of perm:",
          next(k for k in range(1,50) if all(__import__('functools').reduce(lambda x,_:pi[x],range(k),a)==a for a in range(27))))
    names={}
    for n,cv,s in r: names.setdefault(n,[]).append((cv,s))
    for n,l in names.items():
        print("   ",n,": standard-convention match:",[s for cv,s in l if std(cv)]," #conventions matching:",len(l))
# is V h V^-1 the inverse map of V^-1 h V on the paper labeling? and identity check
pc=perm(target(os.path.join(ROOT,"Calcolo_inversa","Calcolo coniugata/10/target_su27.json"))[0])
pic=perm(target(os.path.join(ROOT,"Calcolo_inversa","calcolo inversa della coniugata/10/target_su27.json"))[0])
print("inversa-della-coniugata perm == inverse of coniugata perm:", all(pic[pc[a]]==a for a in range(27)))

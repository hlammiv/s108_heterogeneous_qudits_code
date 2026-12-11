"""M3: h^{-1} formulas for h = w^p C^q E^r, under several conventions."""
import grp as G, numpy as np, itertools
mp=G.mp
def h(p,q,r,Cm=G.C,Em=G.E): return mp(G.W,p)@mp(Cm,q)@mp(Em,r)
cands = {
 "new  w^{2p+qr} C^{2q} E^{2r}":   lambda p,q,r:(2*p+q*r, 2*q, 2*r),
 "orig w^{2p+qr} C^{2r} E^{2q}":   lambda p,q,r:(2*p+q*r, 2*r, 2*q),
 "orig w^{p+qr} C^q E^r":          lambda p,q,r:(p+q*r, q, r),
 "caption-orig w^{2p+2qr}C^{2q}E^{2r}": lambda p,q,r:(2*p+2*q*r, 2*q, 2*r),
 "w^{-p-qr}C^{-q}E^{-r} (text eq)": lambda p,q,r:(-p-q*r, -q, -r),
}
convs = {"paper C=diag,E=shift":(G.C,G.E), "E transposed":(G.C,G.E.T), "C conj":(G.C.conj(),G.E),
         "C=Fourier (old printed)":(G.F,G.E)}
for cn,(Cm,Em) in convs.items():
    print("--",cn)
    for n,f in cands.items():
        ok=sum(np.allclose(np.linalg.inv(h(p,q,r,Cm,Em)), h(*[x%3 for x in f(p,q,r)],Cm,Em)) for p,q,r in itertools.product(range(3),repeat=3))
        print(f"   {n:40s} {ok}/27")
# also with ordering h = w^p E^r C^q
print("-- ordering w^p E^r C^q (reading formula as w^.. E^.. C^..)")
for n,f in cands.items():
    hh=lambda p,q,r: mp(G.W,p)@mp(G.E,r)@mp(G.C,q)
    ok=sum(np.allclose(np.linalg.inv(hh(p,q,r)), hh(*[x%3 for x in f(p,q,r)])) for p,q,r in itertools.product(range(3),repeat=3))
    print(f"   {n:40s} {ok}/27")
# C=Fourier: does the paper's relation set hold?
Fm=G.F
print("relations with C=Fourier: EC=wCE",np.allclose(G.E@Fm,G.w*Fm@G.E)," VC=EV",np.allclose(G.V@Fm,G.E@G.V),
      " group closes?", end=" ")
try:
    S=set()
    for p,q,r,s in G.ELEMS: S.add(tuple(np.round(mp(G.W,p)@mp(Fm,q)@mp(G.E,r)@mp(G.V,s),6).flatten()))
    print(len(S),"distinct products")
except Exception as e: print(e)
print("relations with C=diag: EC=wCE",np.allclose(G.E@G.C,G.w*G.C@G.E))

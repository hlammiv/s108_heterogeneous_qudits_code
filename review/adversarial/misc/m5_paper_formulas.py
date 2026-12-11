"""M5 support: check paper's printed conjugation formulas."""
import grp as G, numpy as np, itertools
mp=G.mp; Vi=np.linalg.inv(G.V)
h=lambda p,q,r: mp(G.W,p%3)@mp(G.C,q%3)@mp(G.E,r%3)
c1=sum(np.allclose(G.V@h(p,q,r)@Vi, h(p+2*q*r,2*r,q)) for p,q,r in itertools.product(range(3),repeat=3))
c2=sum(np.allclose(Vi@h(p,q,r)@G.V, h(p+2*q*r,r,2*q)) for p,q,r in itertools.product(range(3),repeat=3))
print("V h V^-1 = w^{p+2qr}C^{2r}E^q :",c1,"/27")
print("V^-1 h V = w^{p+2qr}C^{r}E^{2q}:",c2,"/27")

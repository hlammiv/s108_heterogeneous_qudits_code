"""Try to reproduce lambda=2(9+-sqrt3) from plausible mis-transcriptions of the 2405.05973 3-d irreps."""
import numpy as np, itertools
from group import *
G=Group(E=E_dn); mp=np.linalg.matrix_power
Gam=[G.labels[i] for i in range(108) if abs(G.tr[i].real-1)<1e-9]
targets=[2*(9+np.sqrt(3)),-2*(-9+np.sqrt(3))]
Xs={'V':Vmat,'V*':Vmat.conj(),'V^T':Vmat.T,'Vdag':Vmat.conj().T,'F3':F3,'F3*':F3.conj()}
Es={'Edn':E_dn,'Eup':E_up}
hits=[]
for (xn,X),(en,EE),a,b,sgn,ph in itertools.product(Xs.items(),Es.items(),range(4),range(2),[1,-1],['ia','i-a']):
    tot=0
    for (p,q,r,n) in Gam:
        s_,t_=n//2,n%2; e=(2*s_+(-1)**b*t_)%4
        base=(1j**a if ph=='ia' else 1j**(-a))*X
        M=(sgn)**(a*b*t_)*w**((1+b)*p)*mp(C,(1+b)*q)@mp(EE,r)@mp(base,e)
        tot+=np.trace(M)
    for fv in [18-tot/3, 18-np.real(tot)/3]:
        for tt in targets:
            if abs(fv-tt)<1e-6: hits.append((xn,en,a,b,sgn,ph,np.round(fv,4)))
import collections; print(len(hits),"hits"); print(collections.Counter((h[0],h[1]) for h in hits))

"""M1: evaluate Eq.(vmap) of arXiv:2405.05973 with and without its third v0 line,
compare to Re Tr g computed from the 3x3 matrices. Also try alternative conventions."""
import grp as G, numpy as np, itertools
# arXiv Table (real-trace-map): (v0,v1,v2) -> ReTr
TAB = {(0,0,0):3,(1,0,0):-1.5,(0,1,1):-1,(1,0,1):-0.5,(0,1,0):0,(0,0,1):1,(1,1,1):0.5}
N = lambda x: 1-x
BITS = {0:(0,0),1:(1,0),2:(0,1)}   # p = p0 + 2 p1
def vmap(p,q,r,s,t, third=True, pbits=BITS):
    p0,p1=pbits[p]; q0,q1=pbits[q]; r0,r1=pbits[r]
    v0 = N(p0)*(1 ^ (N(t)*((q0*r1) ^ (q1*r0))) ^ (N(s)*((N(q0)*N(r0)) ^ (N(q1)*N(r1)))))
    v0 ^= N(p1)*(t ^ (s*((N(q1)*N(r0)) ^ (N(q0)*N(r1)))))
    if third: v0 ^= N(p1)*N(t)*((q0 ^ N(q1))*(r0 ^ N(r1)))
    v1 = N(t) ^ ((q0 ^ N(q1))*(r0 ^ N(r1))*N(s)*N(t))
    v2 = s ^ (N(s)*t)
    return (v0,v1,v2)
def check(third, sprime=lambda s,t:2*s+t, pbits=BITS, tr=lambda M: np.trace(M).real):
    bad=0
    for p,q,r,s,t in itertools.product(range(3),range(3),range(3),range(2),range(2)):
        v=vmap(p,q,r,s,t,third,pbits)
        rt=tr(G.mat(p,q,r,sprime(s,t)))
        if v not in TAB or abs(TAB[v]-rt)>1e-9: bad+=1
    return 108-bad
print("full Eq.(vmap):      matches", check(True), "/108")
print("third v0 line dropped: matches", check(False), "/108")
# alternative conventions for the dropped version: other s' assignments, other bit encodings, Re Tr of g^dagger
alts = {"s'=s+2t":lambda s,t:s+2*t, "s'=2s+t":lambda s,t:2*s+t, "s'=-(2s+t)":lambda s,t:(-(2*s+t))%4}
encs = {"p=p0+2p1":BITS, "p=2p0+p1":{0:(0,0),1:(0,1),2:(1,0)}, "1<->2":{0:(0,0),2:(1,0),1:(0,1)}}
best=0
for (an,af),(en,eb) in itertools.product(alts.items(),encs.items()):
    for third in (True,False):
        m=check(third,af,eb); best=max(best,m) if not third else best
        print(f"{an:12s} {en:10s} third={third}: {m}")

# reproduce Denis's printed table (value 4v2+2v1+v0, index a=9p+3q+r, column t+2s), third line dropped, p=p0+2p1
denis_row0 = [1,4,7,4]; denis_row9=[0,5,6,5]; denis_row18=[1,5,7,5]; denis_row5=[2,4,7,5]
def val(a,col,third,pb=BITS):
    p,q,r=a//9,(a//3)%3,a%3; t=col%2; s=col//2
    v0,v1,v2=vmap(p,q,r,s,t,third,pb); return 4*v2+2*v1+v0
for a,ref in [(0,denis_row0),(5,denis_row5),(9,denis_row9),(18,denis_row18)]:
    print("row",a,"mine(dropped):",[val(a,c,False) for c in range(4)],"Denis:",ref)
# where does the full map fail under stated encoding?
fails=[(p,q,r,2*s+t) for p,q,r,s,t in itertools.product(range(3),range(3),range(3),range(2),range(2))
       if TAB.get(vmap(p,q,r,s,t,True))!=round(np.trace(G.mat(p,q,r,2*s+t)).real,6)]
print("full map, stated encoding, failing (p,q,r,s'):",len(fails),fails[:12])

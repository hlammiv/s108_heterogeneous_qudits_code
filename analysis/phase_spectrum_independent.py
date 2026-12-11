# Independent check: build Sigma(36x3) from 3x3 generators, form H_E = sum_{g in Gamma}(1 - L_g) on the
# 108-dim regular rep, diagonalize. No use of the project's s108.py or character tables.
import numpy as np, itertools
w=np.exp(2j*np.pi/3)
C=np.array([[0,0,1],[1,0,0],[0,1,0]],complex); E=np.diag([1,w,w*w])
V=np.array([[1,1,1],[1,w,w*w],[1,w*w,w]])/(1j*np.sqrt(3))
key=lambda M: tuple((np.round(np.concatenate([M.real.flatten(),M.imag.flatten()])*1e5).astype(int)))
G={key(np.eye(3)):np.eye(3,dtype=complex)}; fr=[np.eye(3,dtype=complex)]
while fr:
    nf=[]
    for M in fr:
        for g in (C,E,V):
            P=M@g; k=key(P)
            if k not in G: G[k]=P; nf.append(P)
    fr=nf
els=list(G.values()); n=len(els); print("order",n)
idx={key(M):i for i,M in enumerate(els)}
Gam=[g for g in els if abs(np.trace(g).real-1)<1e-9]; print("|Gamma|",len(Gam))
H=len(Gam)*np.eye(n)
for g in Gam:
    for i,M in enumerate(els): H[idx[key(g@M)],i]-=1   # left mult
H=(H+H.T)/2
ev=np.linalg.eigvalsh(H); vals,cnt=np.unique(np.round(ev,8),return_counts=True)
print(dict(zip(vals,cnt)))

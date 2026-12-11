import json, sys, numpy as np
w = np.exp(2j*np.pi/3); C = np.diag([1,w,w**2]); E = np.array([[0,1,0],[0,0,1],[1,0,0]],complex)
V = np.array([[1,1,1],[1,w,w**2],[1,w**2,w]])/(np.sqrt(3)*1j); mp=np.linalg.matrix_power
def h(a): p,q,r=a//9,(a//3)%3,a%3; return w**p*mp(C,q)@mp(E,r)
H=[h(a) for a in range(27)]
def idx(M):
    m=[a for a in range(27) if np.allclose(H[a],M)]; assert len(m)==1; return m[0]
lab=lambda p,q,r:9*(p%3)+3*(q%3)+(r%3)
Vi=np.linalg.inv(V)
maps={'inv':lambda M:np.linalg.inv(M),'conj':lambda M:V@M@Vi,'conj_inv':lambda M:Vi@M@V}
f={k:[idx(g(H[a])) for a in range(27)] for k,g in maps.items()}
# closed forms
cf_inv=[lab(2*p+q*r,2*q,2*r) for p in range(3) for q in range(3) for r in range(3)]
cf_conj=[lab(p+2*q*r,2*r,q) for p in range(3) for q in range(3) for r in range(3)]
print('INV closed form ok:',cf_inv==f['inv']); print('CONJ closed form ok:',cf_conj==f['conj'])
print('CONJINV is inverse perm of CONJ:', all(f['conj'][f['conj_inv'][a]]==a for a in range(27)))
P={}
for k in f:
    M=np.zeros((27,27)); 
    for a in range(27): M[f[k][a],a]=1
    P[k]=M; print(k,'det',round(np.linalg.det(M)), 'fixed pts',sum(f[k][a]==a for a in range(27)),'perm',f[k])
    json.dump({"metadata":{"N":27,"seed":42,"desc":f"permutation target {k}: P[f(a),a]=1, a=9p+3q+r labels w^p C^q E^r"},"real":M.tolist(),"imag":np.zeros((27,27)).tolist()},open(f'target_{k}.json','w'))
base=sys.argv[1]
for name in ['Calcolo coniugata/70','calcolo inversa della coniugata/80','Calcolo inversa/40','calcolo inversa della coniugata/100']:
    d=json.load(open(f'{base}/{name}/target_su27.json')); U=np.array(d['real'])+1j*np.array(d['imag'])
    for k,M in P.items():
        ov=abs(np.trace(M.T@U))/27
        if ov>0.99:
            ph=np.trace(M.T@U)/27; print(f'{name}: matches {k} up to phase {ph:.4f}, maxerr {np.abs(U-ph*M).max():.1e}')
    print(name,'overlaps',{k:round(abs(np.trace(M.T@U))/27,4) for k,M in P.items()})

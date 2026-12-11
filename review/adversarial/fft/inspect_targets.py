"""Describe each of Denis's stored stage targets (read-only, from JSON)."""
import numpy as np, itertools
exec(open('/home/hlamm/Desktop/QC/discrete_gates/s108_qudits/review/adversarial/fft/load.py').read())
w=np.exp(2j*np.pi/3)
F3=np.array([[w**(j*k) for k in range(3)] for j in range(3)])/np.sqrt(3)
I3=np.eye(3)
def kron(*a):
    out=np.eye(1)
    for x in a: out=np.kron(out,x)
    return out
def phase_eq(A,B):
    """return phase c with A = c B, or None"""
    i=np.unravel_index(np.argmax(abs(B)),B.shape)
    if abs(A[i])<1e-9: return None
    c=A[i]/B[i]
    return c if np.allclose(A,c*B,atol=1e-9) else None
def digits(a): return (a//9,(a//3)%3,a%3)
for k in P:
    M,_=load(k)
    n=len(M)
    print('=====',k,n)
    absM=abs(M)
    isperm=np.allclose(absM.sum(0),1) and set(np.round(absM.flatten(),9))<= {0.0,1.0}
    if np.allclose(M,np.diag(np.diag(M))):
        ph=np.angle(np.diag(M))
        # relative phases in units of 2pi/12
        print('diagonal; phases/(2pi) *36 :', np.round(ph/(2*np.pi)*36,3))
    elif isperm:
        perm=[int(np.argmax(absM[:,j])) for j in range(n)]  # column j -> row perm[j]
        phs=[M[perm[j],j] for j in range(n)]
        print('perm (col j -> row):',perm)
        if n==27:
            print('  digits map nontrivial:', [(digits(j),digits(perm[j])) for j in range(n) if perm[j]!=j])
        print('  phases(deg):', np.round(np.degrees(np.angle(phs)),2))
    else:
        if n==27:
            for name,G in [('F3 x I x I',kron(F3,I3,I3)),('I x F3 x I',kron(I3,F3,I3)),('I x I x F3',kron(I3,I3,F3)),
                           ('F3xF3xI',kron(F3,F3,I3)),('IxF3xF3',kron(I3,F3,F3)),('F3xIxF3',kron(F3,I3,F3))]:
                for nm2,GG in [('',G),('^dag',G.conj().T),('^T',G.T),('^*',G.conj())]:
                    c=phase_eq(M,GG)
                    if c is not None: print('  equals',name+nm2,'times phase',np.round(c,4), 'arg/deg',np.round(np.degrees(np.angle(c)),3))
        # print block structure
        nz=(absM>1e-9).astype(int)
        print('nonzero pattern row sums',nz.sum(1))
        if n<=4: print(np.round(M,4))

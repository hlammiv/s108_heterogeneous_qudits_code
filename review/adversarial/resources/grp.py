"""Sigma(36x3) from scratch. Two encodings of |a=9p+3q+r>|b=s>:
  'ht' : g = w^p C^q E^r V^s   (paper's stated encoding)
  'th' : g = V^s w^p C^q E^r   (t-first, as in the paper's g=th derivation)
"""
import numpy as np
w = np.exp(2j*np.pi/3)
C = np.diag([1, w, w**2])
E = np.array([[0,1,0],[0,0,1],[1,0,0]], dtype=complex)
V = np.array([[w**(j*k) for k in range(3)] for j in range(3)])/(1j*np.sqrt(3))
I3 = np.eye(3)
mp = np.linalg.matrix_power

def h_of(a):
    p, q, r = a//9, (a//3) % 3, a % 3
    return w**p * mp(C, q) @ mp(E, r)

def elem(a, b, enc='ht'):
    return h_of(a) @ mp(V, b) if enc == 'ht' else mp(V, b) @ h_of(a)

def tables(enc):
    els = [elem(a, b, enc) for a in range(27) for b in range(4)]
    return els

def index(M, els):
    for i, X in enumerate(els):
        if np.allclose(M, X, atol=1e-9):
            return i
    raise ValueError("not in group")

def ab(i):  # index -> (a,b) with i = 4a+b
    return divmod(i, 4)

def pqr(a): return a//9, (a//3) % 3, a % 3
def A(p, q, r): return 9*(p % 3)+3*(q % 3)+(r % 3)

# Delta(27) lookups
H = [h_of(a) for a in range(27)]
def hidx(M):
    for a in range(27):
        if np.allclose(M, H[a]): return a
    raise ValueError

def conj_map(k):
    """a -> index of V^k h V^-k  (paper's U_conj^k)"""
    Vk, Vmk = mp(V, k % 4), mp(V, (-k) % 4)
    return [hidx(Vk @ H[a] @ Vmk) for a in range(27)]

"""Targets for the Sigma(36x3) joint-SNAP study.

Group elements g = w^p C^q E^r V^s, a = 9p+3q+r, b = s.
U_conj: |a> -> |a'> where V h V^{-1} = w^p' C^q' E^r'  (h = w^p C^q E^r).
"""
import itertools
import numpy as np

w = np.exp(2j * np.pi / 3)
C = np.diag([1, w, w**2])
E = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], dtype=complex)
V = np.array([[1, 1, 1], [1, w, w**2], [1, w**2, w]]) / (np.sqrt(3) * 1j)
Vinv = np.linalg.inv(V)
mp = np.linalg.matrix_power


def h_mat(p, q, r):
    return w**p * mp(C, q) @ mp(E, r)


def a_index(p, q, r):
    return 9 * (p % 3) + 3 * (q % 3) + (r % 3)


def identify(M):
    """Return (p,q,r) with M == w^p C^q E^r, or None."""
    for p, q, r in itertools.product(range(3), repeat=3):
        if np.allclose(M, h_mat(p, q, r), atol=1e-10):
            return p, q, r
    return None


def conj_perm(Vmat=V):
    """sigma[a] = index of Vmat h_a Vmat^{-1}."""
    Vi = np.linalg.inv(Vmat)
    sig = np.zeros(27, dtype=int)
    for p, q, r in itertools.product(range(3), repeat=3):
        pqr = identify(Vmat @ h_mat(p, q, r) @ Vi)
        assert pqr is not None
        sig[a_index(p, q, r)] = a_index(*pqr)
    return sig


def closed_form_perm():
    sig = np.zeros(27, dtype=int)
    for p, q, r in itertools.product(range(3), repeat=3):
        sig[a_index(p, q, r)] = a_index(p + 2 * q * r, 2 * r, q)
    return sig


def perm_matrix(sig):
    """P|a> = |sig[a]>."""
    n = len(sig)
    P = np.zeros((n, n), dtype=complex)
    P[sig, np.arange(n)] = 1.0
    return P


def uconj():
    return perm_matrix(conj_perm())


def controlled_uconj():
    """List of four 27x27 blocks U_b = Uconj^b."""
    P = uconj()
    return [mp(P, b) for b in range(4)]


def random_controlled(seed=1234):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(4):
        A = rng.standard_normal((27, 27)) + 1j * rng.standard_normal((27, 27))
        Q, R = np.linalg.qr(A)
        out.append(Q * (np.diag(R) / abs(np.diag(R))))
    return out


if __name__ == "__main__":
    assert np.allclose(mp(V, 4), np.eye(3))
    print("V^2 =", np.round(mp(V, 2), 6).real)
    sig = conj_perm()
    cf = closed_form_perm()
    print("numeric sigma    :", sig.tolist())
    print("closed-form sigma:", cf.tolist())
    print("agree:", np.array_equal(sig, cf))
    bad = np.where(sig != cf)[0]
    for a in bad:
        p, q, r = a // 9, (a // 3) % 3, a % 3
        n = sig[a]
        print(f"  (p,q,r)=({p},{q},{r}) numeric->({n//9},{(n//3)%3},{n%3})"
              f" closed->({cf[a]//9},{(cf[a]//3)%3},{cf[a]%3})")
    # alternative convention V^{-1} h V
    sig2 = conj_perm(Vinv)
    print("V^-1 h V agrees with closed form:", np.array_equal(sig2, cf))
    for b in range(5):
        s = np.arange(27)
        for _ in range(b):
            s = sig[s]
        print(f"sigma^{b}: fixed points = {np.sum(s == np.arange(27))}")
    # cycle structure
    seen, cyc = set(), []
    for a in range(27):
        if a in seen: continue
        c = [a]; seen.add(a); x = sig[a]
        while x != a: c.append(x); seen.add(x); x = sig[x]
        cyc.append(len(c))
    print("cycle lengths:", sorted(cyc))

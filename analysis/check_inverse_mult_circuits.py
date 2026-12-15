"""Check the inverse and multiplication circuits of the paper (stated encoding g = w^p C^q E^r V^s,
|a = 9p+3q+r>|b = s>) on every input, gate by gate as drawn in circuits/circ_inverse_full.tex and
circuits/circ_mult_decomp.tex.

Pieces (each a map on register labels):
  U^-1_27 : a -> label of h^-1                (h = w^p C^q E^r)
  Uconj^k : a -> label of V^k h V^-k           (paper: Uconj(h) = V h V^-1)
  U^-1_4  : b -> -b mod 4
  Ux^(27) : a' -> label of h h'   (control a multiplies target a' from the left)
  Ux^(4)  : b' -> b + b' mod 4
Run: python3 analysis/check_inverse_mult_circuits.py
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import s108

mp = np.linalg.matrix_power
V = s108.V


def hmat(a):
    return s108.element(a, 0)


def lab(M):
    return s108.LABELS[s108.index(M)]


def hlabel(M):
    a, b = lab(M)
    assert b == 0
    return a


def conj(a, k):
    return hlabel(mp(V, k % 4) @ hmat(a) @ np.linalg.inv(mp(V, k % 4)))


inv27 = lambda a: hlabel(np.linalg.inv(hmat(a)))
G = lambda a, b: s108.element(a, b)

# ---- inverse: U^-1_27 on a, then Uconj^{-b} on a controlled by the (old) value of b, then U^-1_4 on b
ok_new = ok_old = 0
for a in range(27):
    for b in range(4):
        want = lab(np.linalg.inv(G(a, b)))
        a1 = inv27(a)
        new = (conj(a1, -b), (-b) % 4)
        old = (conj(a1, +b), (-b) % 4)  # figure before the fix: Uconj^{+b}
        ok_new += new == want
        ok_old += old == want
print(f"inverse, Uconj^(-b) (fixed figure): {ok_new}/108   Uconj^(+b) (old figure): {ok_old}/108")

# ---- multiplication |g>|g'> -> |g>|g g'>: Uconj^b on a' controlled by b, Ux^(27) on a' controlled by a,
#      Ux^(4) on b' controlled by b
ok = 0
for a in range(27):
    for b in range(4):
        for a2 in range(27):
            for b2 in range(4):
                want = lab(G(a, b) @ G(a2, b2))
                a2n = conj(a2, b)                       # Uconj^b (value-controlled: b=1 Uconj, 2 Uconj^2, 3 Uconj^-1)
                a2n = hlabel(hmat(a) @ hmat(a2n))       # Ux^(27): a' <- h a'
                b2n = (b + b2) % 4                      # Ux^(4)
                ok += (a2n, b2n) == want
print(f"multiplication (fixed figure), target correct and control untouched: {ok}/11664")
xor_ok = sum((b ^ b2) == (b + b2) % 4 for b in range(4) for b2 in range(4))
print(f"ququart SUM as XOR agrees with b+b' mod 4 on {xor_ok}/16 pairs")

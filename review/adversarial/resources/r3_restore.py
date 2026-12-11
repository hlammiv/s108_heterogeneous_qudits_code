"""R3 addendum: mult_full + restoring Uc^{+b'} on a before the d=4 SUM, in t-first encoding."""
import itertools, numpy as np
from grp import *
els = tables('th'); idx = {}
def find(M):
    for i, X in enumerate(els):
        if np.allclose(M, X): return i
n = 0
for a, b, a2, b2 in itertools.product(range(27), range(4), range(27), range(4)):
    a1 = conj_map(-b2)[a]; a2n = hidx(H[a1] @ H[a2]); a1 = conj_map(b2)[a1]; b2n = (b + b2) % 4
    n += (a1 == a) and np.allclose(elem(a2n, b2n, 'th'), elem(a, b, 'th') @ elem(a2, b2, 'th'))
print("th encoding, conj by V^-b', U_x27, restore V^+b', then SUM4: correct on", n, "/ 11664")

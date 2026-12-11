"""R2, R3, R4: simulate the paper's circuit figures as classical permutations."""
import itertools, numpy as np
from grp import *

# ---- basic identities --------------------------------------------------
print("VC=EV", np.allclose(V@C, E@V), " VE=C^2V", np.allclose(V@E, mp(C,2)@V),
      " EC=wCE", np.allclose(E@C, w*C@E), " V^4=1", np.allclose(mp(V,4), I3))
# single-register gates from the paper's text
PSWAP = lambda p,q,r: (p,r,q)
D = lambda n: (lambda p,q,r: (p*n[0] if n[0] else p, q*n[1] if n[1] else q, r*n[2] if n[2] else r))
PT = lambda p,q,r: (p+q*r, q, r)
def seq(*gs):
    def f(a):
        x = pqr(a)
        for g in gs: x = g(*x)
        return A(*x)
    return [f(a) for a in range(27)]
Uc_circ = seq(PSWAP, D((0,2,0)), PT)
Ucinv_circ = seq(D((0,2,0)), PSWAP, PT)
Uinv27_circ = seq(D((2,0,0)), PT, D((0,2,0)), D((0,0,2)))
print("Uc circuit == V h V^-1      :", Uc_circ == conj_map(1))
print("Uc^-1 circuit == V^-1 h V   :", Ucinv_circ == conj_map(-1))
print("U^-1_27 circuit == h^-1     :", Uinv27_circ == [hidx(np.linalg.inv(H[a])) for a in range(27)])
# paper formula Uc(h) = w^{p+2qr} C^{2r} E^q
print("paper Uc formula             :", all(conj_map(1)[a]==A(p+2*q*r,2*r,q) for a in range(27) for p,q,r in [pqr(a)]))
print("paper Uc^-1 formula w^{p+2qr}C^r E^{2q}:", all(conj_map(-1)[a]==A(p+2*q*r,r,2*q) for a in range(27) for p,q,r in [pqr(a)]))

# ---- R2: inverse circuit ----------------------------------------------
def inv_circuit(a, b, read_b_after=False, sign=+1):
    a = Uinv27_circ[a]
    bnew = (-b) % 4
    k = sign*(bnew if read_b_after else b)
    a = conj_map(k)[a]
    return a, bnew
for enc in ('ht', 'th'):
    els = tables(enc)
    for after in (False, True):
        for sign in (+1, -1):
            bad = []
            for a, b in itertools.product(range(27), range(4)):
                a2, b2 = inv_circuit(a, b, after, sign)
                if not np.allclose(elem(a2, b2, enc), np.linalg.inv(elem(a, b, enc))):
                    bad.append(b)
            print(f"R2 enc={enc} Uc^({'+' if sign>0 else '-'}b_{'new' if after else 'old'}): wrong on {len(bad)}/108, b values {sorted(set(bad))}")

# ---- R4: d=27 multiplication ------------------------------------------
lhs_ok = all(np.allclose(H[x]@H[y], H[A(px+py+rx*qy, qx+qy, rx+ry)]) for x in range(27) for y in range(27)
             for (px,qx,rx),(py,qy,ry) in [(pqr(x),pqr(y))])
paper_ok = all(np.allclose(H[x]@H[y], H[A(px+py+ry*qx, qx+qy, rx+ry)]) for x in range(27) for y in range(27)
               for (px,qx,rx),(py,qy,ry) in [(pqr(x),pqr(y))])
print("R4 h h' = w^{p+p'+rq'}...  :", lhs_ok, "  paper's r'q version:", paper_ok)
# caption map with a=(p,q,r) target, a'=(p',q',r') control:
cap = lambda x, y: A(pqr(x)[0]+pqr(y)[0]+pqr(y)[2]*pqr(x)[1], pqr(x)[1]+pqr(y)[1], pqr(x)[2]+pqr(y)[2])
print("R4 caption target = h'.h (left mult by control):", all(np.allclose(H[cap(x,y)], H[y]@H[x]) for x in range(27) for y in range(27)))
print("R4 caption target = h.h' :", all(np.allclose(H[cap(x,y)], H[x]@H[y]) for x in range(27) for y in range(27)))
# circuit sequence: SUM100 (p+=p'), PT2 (p+=q r'), SUM010 (q+=q'), SUM001 (r+=r')
def circ27(x, y, pt='q*rp'):
    p,q,r = pqr(x); pp,qp,rp = pqr(y)
    p += pp
    p += q*rp if pt=='q*rp' else qp*r
    q += qp; r += rp
    return A(p,q,r)
print("R4 circuit (PT: p+=q r') == caption:", all(circ27(x,y)==cap(x,y) for x in range(27) for y in range(27)))
print("R4 circuit (PT: p+=q' r) == h.h'  :", all(np.allclose(H[circ27(x,y,'qp*r')], H[x]@H[y]) for x in range(27) for y in range(27)))

# ---- R3: multiplication figures ---------------------------------------
def Ux27(c, t): return hidx(H[c]@H[t])          # target <- control . target
def mult_full(a, b, a2, b2):
    k = {0: 0, 1: -1, 2: -2, 3: -3}[b2]         # Uc^-1 (uncond) ; Uc^-1|b'=2 ; Uc^-2|b'=3 ; Uc|b'=0
    # literal column product:
    seqk = -1 + (-1 if b2==2 else 0) + (-2 if b2==3 else 0) + (1 if b2==0 else 0)
    assert seqk % 4 == k % 4, (b2, seqk, k)
    a = conj_map(seqk)[a]
    a2 = Ux27(a, a2)
    b2 = (b + b2) % 4
    return a, b, a2, b2
def mult_decomp(a, b, a2, b2):
    if b2 == 1: a = conj_map(-1)[a]
    a2 = Ux27(a, a2); b2 = (b+b2) % 4
    return a, b, a2, b2
def correct_ht(a, b, a2, b2):   # proposed fix in ht encoding: conj target by V^b
    a2 = conj_map(b)[a2]; a2 = Ux27(a, a2); b2 = (b+b2) % 4
    return a, b, a2, b2
for name, circ in (('mult_full', mult_full), ('mult_decomp', mult_decomp), ('fix_ht', correct_ht)):
    for enc in ('ht', 'th'):
        els = tables(enc)
        res = {k: 0 for k in ('|g>|gg\'>', '|g>|g\'g>', 'target=gg\'', 'target=g\'g', 'ctrl intact')}
        for a, b, a2, b2 in itertools.product(range(27), range(4), range(27), range(4)):
            g, gp = elem(a, b, enc), elem(a2, b2, enc)
            A1, B1, A2, B2 = circ(a, b, a2, b2)
            c, t = elem(A1, B1, enc), elem(A2, B2, enc)
            ok_c = np.allclose(c, g)
            res['ctrl intact'] += ok_c
            res["target=gg'"] += np.allclose(t, g@gp)
            res["target=g'g"] += np.allclose(t, gp@g)
            res["|g>|gg'>"] += ok_c and np.allclose(t, g@gp)
            res["|g>|g'g>"] += ok_c and np.allclose(t, gp@g)
        print(f"R3 {name:11s} enc={enc}: " + ", ".join(f"{k}:{v}/11664" for k, v in res.items()))

# swapped roles (target=first register) for mult_full
for enc in ('ht','th'):
    n = 0
    for a, b, a2, b2 in itertools.product(range(27), range(4), range(27), range(4)):
        A1, B1, A2, B2 = mult_full(a, b, a2, b2)
        g, gp = elem(a, b, enc), elem(a2, b2, enc)
        n += np.allclose(elem(A2,B2,enc), elem(a2,b2,enc)) and (np.allclose(elem(A1,B1,enc), g@gp) or np.allclose(elem(A1,B1,enc), gp@g))
    print(f"R3 mult_full enc={enc} as |g'> control (unchanged) & first reg = product: {n}/11664")

# M_r before M_q: target h' <- h h' = w^{p+p'+r q'} C^{q+q'} E^{r+r'}; M_p: p'+=p ; M_q: q'+=q ; M_r: r'+=r, p'+=r q'
def pieces(x, y, order):
    p,q,r = pqr(x); P,Q,R = pqr(y)
    for o in order:
        if o=='p': P += p
        if o=='q': Q += q
        if o=='r': P += r*Q; R += r
    return A(P,Q,R)
for order in itertools.permutations('pqr'):
    ok = all(np.allclose(H[pieces(x,y,order)], H[x]@H[y]) for x in range(27) for y in range(27))
    print("M order", ''.join(order), ok)

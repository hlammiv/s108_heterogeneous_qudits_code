"""Check the claimed copy lists implement U_-1, U_x, U_F exactly with ideal pieces (own construction).

Run from s108_qudits:  python3 -I review/adversarial/table1/decomp_check.py
"""
import itertools, json, pathlib, sys
from collections import Counter
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from grp_t1 import (TARGETS as T, G, MUL, INV, RETR, w, F3, V, mpow, p27, kron, I3, idx)  # noqa: E402


def as_perm(M):
    n = M.shape[0]
    assert np.allclose(abs(M), (abs(M) > 0.5)) and np.allclose((abs(M) > 0.5).sum(0), 1)
    f = np.argmax(abs(M), axis=0)
    assert np.allclose(M[f, range(n)], 1), "not a pure permutation"
    return f


P = {k: as_perm(T[k]) for k in ("UCONJ", "INV27", "INV4", "MP", "MQ", "MR", "X4", "X4SQ")}
Pinv = {k: np.argsort(v) for k, v in P.items()}
conj_pow = [np.arange(27)]
for _ in range(3): conj_pow.append(P["UCONJ"][conj_pow[-1]])
# CUCONJ block b = CONJ^b ; also check it equals the stored target_cuconj.json (basis order)
tj = json.load(open(ROOT / "recompile_joint/circuits/cuconj/target_cuconj.json"))
Tst = np.array(tj["real"]) + 1j * np.array(tj["imag"])
print("target_cuconj.json == sum_b |b><b| (x) CONJ^b in 4a+b basis:", np.allclose(Tst, T["CUCONJ"]),
      "| in b*27+a basis instead:", np.allclose(Tst, sum(
          np.kron(np.diag([1.0 * (x == b) for x in range(4)]), mpow(T["UCONJ"], b)) for b in range(4))))
print("CONJ order:", next(k for k in range(1, 9) if np.allclose(mpow(T["UCONJ"], k), np.eye(27))),
      " MP,MQ,MR order 3:", [np.allclose(mpow(T[k], 3), np.eye(27)) for k in ("MP", "MQ", "MR")])

# ---------------- U_-1
ok = 0
for a, b in itertools.product(range(27), range(4)):
    a1 = P["INV27"][a]
    a2 = np.argsort(conj_pow[b])[a1]          # CUCONJ^-1: block b = CONJ^-b
    b2 = P["INV4"][b]
    ok += (4 * a2 + b2 == INV[4 * a + b])
print(f"U_-1 = INV27(a); CUCONJ^-1 (ctrl b); INV4(b): {ok}/108 correct; copies INV27 1, CUCONJ 1, INV4 1")
# alternative orders to make sure the check has teeth
bad = sum(4 * conj_pow[b][P["INV27"][a]] + P["INV4"][b] == INV[4 * a + b] for a in range(27) for b in range(4))
print(f"  (same with CUCONJ instead of CUCONJ^-1: {bad}/108)")
# 4 U_-1 vs 6: is U_-1 an involution (so its circuit inverse = itself)?

# ---------------- U_x
def ux(a, b, a2, b2, order="rqp"):
    a2 = conj_pow[b][a2]
    p, q, r = a // 9, (a // 3) % 3, a % 3
    for d in order:
        k, v = {"r": ("MR", r), "q": ("MQ", q), "p": ("MP", p)}[d]
        if v == 1: a2 = P[k][a2]
        if v == 2: a2 = Pinv[k][a2]           # M^2 = M^-1 (order 3): inverted circuit
    if b % 2: b2 = P["X4"][b2]
    if b // 2: b2 = P["X4SQ"][b2]
    return a, b, a2, b2


for order in ("rqp", "qrp", "prq", "pqr"):
    ok = 0
    for a, b, a2, b2 in itertools.product(range(27), range(4), range(27), range(4)):
        g, h = 4 * a + b, 4 * a2 + b2
        A, B, A2, B2 = ux(a, b, a2, b2, order)
        ok += (4 * A + B == g) and (4 * A2 + B2 == MUL[g, h])
    print(f"U_x with M order {order}: {ok}/11664 correct")
print("  copies: CUCONJ 1, MR 2 (r=1: M_r, r=2: M_r^-1), MQ 2, MP 2, X4 1 (b0), X4SQ 1 (b1)")

# ---------------- U_F
Hd = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
phi = json.load(open(ROOT / "denis_data/Data and codes/Calcolo_FFT_54/FFT_54_phase" /
                     sorted(p.name for p in (ROOT / "denis_data/Data and codes/Calcolo_FFT_54/FFT_54_phase").iterdir() if p.is_dir())[0]
                     / "target_su27.json"))
PHI54 = np.array(phi["real"]) + 1j * np.array(phi["imag"])
assert np.allclose(PHI54, np.diag(np.diag(PHI54)))


def ona(U): return np.kron(U, np.eye(4))
def onb(U): return np.kron(np.eye(27), U)
def ctrl(U, bs):
    M = np.zeros((108, 108), complex)
    for b in range(4):
        Pb = np.zeros((4, 4)); Pb[b, b] = 1
        M += np.kron(U if b in bs else np.eye(27), Pb)
    return M


PQR = list(itertools.product(range(3), repeat=3))
seq = [("FFT_Z3", ona(T["FFT_Z3"])), ("T27", ona(T["T27"])), ("DFT27", ona(T["DFT27"])),
       ("snap Phi27", ona(np.diag([w ** (2 * p * q * r) for p, q, r in PQR]))),
       ("T54", ctrl(T["T54"], [2, 3])), ("H54", onb(T["H54"])), ("snap Phi54", ctrl(PHI54, [2, 3])),
       ("snap S", onb(np.diag([1, 1, 1, 1j]))), ("LU", ctrl(T["LU"], [1, 3])), ("LV", ctrl(T["LV"], [1, 3])),
       ("LVB", ctrl(T["LVB"], [1, 3])), ("HS", onb(T["HS"])), ("snap CZ", onb(np.diag([1, 1, 1, -1])))]
UF = np.eye(108, dtype=complex)
for _, M in seq: UF = M @ UF
assert np.allclose(UF @ UF.conj().T, np.eye(108))


def regular(h, side):
    M = np.zeros((108, 108))
    for j in range(108): M[MUL[h, j] if side == "L" else MUL[j, h], j] = 1
    return M


def comps(Ms):
    S = sum(abs(M) for M in Ms) > 1e-8; S = S | S.T
    n = len(S); lab = -np.ones(n, int); sizes = []
    for i in range(n):
        if lab[i] >= 0: continue
        st = [i]; lab[i] = len(sizes); c = 1
        while st:
            x = st.pop()
            for y in np.nonzero(S[x])[0]:
                if lab[y] < 0: lab[y] = lab[i]; st.append(y); c += 1
        sizes.append(c)
    return Counter(sizes)


cl = comps([UF @ regular(h, "L") @ UF.conj().T for h in range(108)])
cr = comps([UF @ regular(h, "R") @ UF.conj().T for h in range(108)])
print(f"U_F components L {dict(cl)}  R {dict(cr)}  (need {{1: 4, 3: 24, 4: 8}})")
# stronger: L and R images commute-structure: each L-block of size d pairs with an R-block of size d
Gam = [k for k in range(108) if abs(RETR[k] - 1) < 1e-9]
HE = len(Gam) * np.eye(108) - sum(regular(k, "L") for k in Gam)
Ht = UF @ HE @ UF.conj().T
print("U_F H_E U_F^dag diagonal:", np.allclose(Ht, np.diag(np.diag(Ht))), " eigen multiplicities:",
      dict(Counter(np.round(np.diag(Ht).real, 6))))
# Is the stage list sensitive? break one stage and re-test (teeth)
seq2 = [s if s[0] != "T27" else ("T27", ona(p27(lambda p, q, r: (p, q - p * r, r)))) for s in seq]
U2 = np.eye(108, dtype=complex)
for _, M in seq2: U2 = M @ U2
print("  teeth: with T27 -> q-pr, L components", dict(comps([U2 @ regular(h, "L") @ U2.conj().T for h in range(108)])))
cp = Counter(n for n, _ in seq if not n.startswith("snap"))
print("U_F copies:", dict(cp), " stage SNAPs:", sum(n.startswith("snap") for n, _ in seq))

# ---------------- U_Tr, U_phase exact
th = 0.37
D = np.zeros(108, complex)
for b in range(4):
    D[b::4] = np.exp(1j * th * RETR[b::4])        # SNAP on a controlled by b = 4 SNAPs
print("U_Tr = 4 b-controlled SNAPs on a:", np.allclose(D, np.exp(1j * th * RETR)))

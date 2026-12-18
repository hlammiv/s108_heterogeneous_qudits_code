"""Assemble the Sigma(36x3) Fourier transform U_F on |a>_27|b>_4 from the paper's stage list
and the coauthor's compiled stage targets, and test it.

Run from s108_qudits:  python3 analysis/uf_assembly_check.py

Register: g = w^p C^q E^r V^s <-> |a = 9p+3q+r>|b = s>, basis index 4a+b (as in s108.py).
b = 2*b_hi + b_lo, b_hi = the |V^2> qubit, b_lo = the |V> qubit of the qutrit+qubit circuit.
a digits: p = a//9 (omega qutrit), q = (a//3)%3 (C qutrit), r = a%3 (E qutrit).

Checks on a candidate U_F:
  (i)  block test: the support graph of U L_g U^dag over generators g in {w, C, E, V}
       must split into components of sizes 1x4, 3x24, 4x8 (each irrep d_rho times);
       the same for right multiplication R_g;
  (ii) U H_E U^dag diagonal, H_E = sum_{gamma: Re Tr = 1} (1 - L_gamma), with values
       {0,12,18,24,36} x {1,18,70,18,1}.
"""
import os, sys, glob, json, itertools
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from s108 import w, C, E, F, V, mp

np.set_printoptions(precision=3, suppress=True, linewidth=200)
DATA = os.path.join(HERE, "..", "denis_data", "Data and codes")
I3, I4 = np.eye(3), np.eye(4)
PQR = list(itertools.product(range(3), repeat=3))


def load(folder):
    fs = sorted(glob.glob(os.path.join(DATA, folder, "*", "target_su27.json")))
    Us = []
    for f in fs:
        m = json.load(open(f))
        Us.append(np.array(m["real"]) + 1j * np.array(m["imag"]))
    assert all(np.allclose(U, Us[0]) for U in Us), folder
    return Us[0]


def kron(*a):
    out = np.eye(1)
    for x in a:
        out = np.kron(out, x)
    return out


def perm27(fn):
    P = np.zeros((27, 27))
    for p, q, r in PQR:
        p2, q2, r2 = fn(p, q, r)
        P[9 * (p2 % 3) + 3 * (q2 % 3) + r2 % 3, 9 * p + 3 * q + r] = 1
    return P


def diag27(fn):
    return np.diag([fn(p, q, r) for p, q, r in PQR]).astype(complex)


def ctrl(U27, bvals):           # U27 on a, applied when b in bvals
    M = np.zeros((108, 108), complex)
    for b in range(4):
        Pb = np.zeros((4, 4)); Pb[b, b] = 1
        M += np.kron(U27 if b in bvals else np.eye(27), Pb)
    return M


def ona(U27): return np.kron(U27, I4)
def onb(U4): return np.kron(np.eye(27), U4)


def phase_ab(alist, bphase):     # diagonal phase bphase[b] on the listed a levels
    d = np.ones(108, complex)
    for a in alist:
        for b, ph in bphase.items():
            d[4 * a + b] *= ph
    return np.diag(d)


def block27(sl, M9):             # 27x27 identity with M9 on the a-levels in slice sl
    U = np.eye(27, dtype=complex); U[sl, sl] = M9; return U


# ---------------------------------------------------------------- coauthor targets
T = {
    "FFT_Z3": load("Calcolo_FFT_27/FFT_Z3"),
    "T_D27": load("Calcolo_FFT_27/Twiddle Delta27"),
    "DFT_D27": load("Calcolo_FFT_27/dft delta 27"),
    "T_D54": load("Calcolo_FFT_54/twiddle_54_ft"),
    "H_D54": load("Calcolo_FFT_54/dft (on ququart: Hadamard)"),
    "Phi_D54": load("Calcolo_FFT_54/FFT_54_phase"),
    "U": load("Calcolo_FFT_108/twiddle_108_u_gate"),
    "V": load("Calcolo_FFT_108/twiddle_108_v_gate"),
    "Vbar": load("Calcolo_FFT_108/twiddle_108_v_inverse_gate"),
    "H_S": load("Calcolo_FFT_108/dft ququart gate hadamard"),
}
Hd = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
print("=" * 78)
print("1. What the coauthor's targets are (a = 9p+3q+r, F = DFT_3 with w^{+jk}, V = F/i)")
print("=" * 78)
idn = {
    "FFT_Z3 = -(F x F) on (p,q)": np.allclose(T["FFT_Z3"], -kron(F, F, I3)),
    "T_D27 = X^-1 on p, q AND r (no control: NOT q->q+pr)": np.allclose(T["T_D27"], perm27(lambda p, q, r: (p - 1, q - 1, r - 1))),
    "DFT_D27 = -iF on p (the omega digit, NOT r)": np.allclose(T["DFT_D27"], -1j * kron(F, I3, I3)),
    "T_D54 = X12 on q; X12 on r iff p=2": np.allclose(T["T_D54"], perm27(lambda p, q, r: (p, -q, -r if p == 2 else r))),
    "H_D54 = H on b_hi": np.allclose(T["H_D54"], np.kron(Hd, np.eye(2))),
    "Phi_D54 = diagonal +-1": np.allclose(T["Phi_D54"], np.diag(np.diag(T["Phi_D54"]))),
    "U = (x -> x+2 on levels 1..8 of (q,r)) iff p=0": np.allclose(T["U"], block27(slice(0, 9), np.eye(9)[:, [0] + [(x + 1) % 8 + 1 for x in range(1, 9)]])),
    "V = V on q iff p=1": np.allclose(T["V"], block27(slice(9, 18), np.kron(V, I3))),
    "Vbar = conj(V) on q iff p=2": np.allclose(T["Vbar"], block27(slice(18, 27), np.kron(V.conj(), I3))),
    "H_S = H on b_lo": np.allclose(T["H_S"], np.kron(np.eye(2), Hd)),
}
for k, v in idn.items():
    print("  %-58s %s" % (k, v))
print("  Phi_D54 signs over a:", np.round(np.diag(T["Phi_D54"]).real).astype(int).tolist())

# ---------------------------------------------------------------- group data
def group(sign):
    """sign=+1: g = w^p C^q E^r V^s (ours); sign=-1: exponents -p,-q,-r (coauthor's trace labeling)."""
    els = [w ** (sign * (a // 9)) * mp(C, (sign * ((a // 3) % 3)) % 3) @ mp(E, (sign * (a % 3)) % 3) @ mp(V, b)
           for a in range(27) for b in range(4)]
    key = {tuple(np.round(X, 6).flatten()): k for k, X in enumerate(els)}
    idx = lambda M: key[tuple(np.round(M, 6).flatten())]
    tab = np.array([[idx(X @ Y) for Y in els] for X in els])
    return els, tab


def regular(tab, hs, side="L"):
    out = []
    for h in hs:
        M = np.zeros((108, 108))
        for j in range(108):
            M[tab[h, j] if side == "L" else tab[j, h], j] = 1
        out.append(M)
    return out


def components(Ms):
    S = sum(np.abs(M) for M in Ms) > 1e-8
    S = S | S.T
    seen = -np.ones(len(S), int); sizes = []
    for i in range(len(S)):
        if seen[i] >= 0: continue
        st = [i]; seen[i] = len(sizes); n = 1
        while st:
            x = st.pop()
            for y in np.nonzero(S[x])[0]:
                if seen[y] < 0:
                    seen[y] = seen[i]; st.append(y); n += 1
        sizes.append(n)
    return sorted(sizes)


GOOD = sorted([1] * 4 + [3] * 24 + [4] * 8)
GROUPS = {}
for sign in (1, -1):
    els, tab = group(sign)
    gens = [k for k, X in enumerate(els) if any(np.allclose(X, Y) for Y in (w * I3, C, E, V))]
    Gam = [k for k, X in enumerate(els) if abs(np.trace(X).real - 1) < 1e-9]
    HE = len(Gam) * np.eye(108) - sum(regular(tab, Gam, "L"))
    GROUPS[sign] = dict(els=els, tab=tab, Lg=regular(tab, gens, "L"), Rg=regular(tab, gens, "R"), HE=HE, Gam=Gam)


def evaluate(U, sign):
    G = GROUPS[sign]
    cl = components([U @ M @ U.conj().T for M in G["Lg"]])
    cr = components([U @ M @ U.conj().T for M in G["Rg"]])
    Ht = U @ G["HE"] @ U.conj().T
    off = np.linalg.norm(Ht - np.diag(np.diag(Ht))) / np.linalg.norm(G["HE"] - np.trace(G["HE"]) / 108 * np.eye(108))
    return cl, cr, off, Ht


def fmt(sizes):
    from collections import Counter
    return " ".join("%dx%d" % (k, v) for k, v in sorted(Counter(sizes).items()))


# ---------------------------------------------------------------- assembly
def build(cfg):
    """Stage order (paper Figs. fft_delta27/54/sigma108):
    FFT_Z3, T_D27, DFT_D27, Phi_D27 on a | T_D54 (b_hi=1), H(b_hi), Phi_D54 (b_hi=1) |
    Lambda(S) (b=3, listed a), Lambda(U), Lambda(V), Lambda(Vbar) (b_lo=1), H(b_lo), CZ on b."""
    c = cfg["phi27_c"]
    U27 = diag27(lambda p, q, r: w ** (c * p * q * r)) @ cfg["DFT_D27"] @ cfg["T_D27"] @ T["FFT_Z3"]
    U = ona(U27)
    U = ctrl(cfg["T_D54"], [2, 3]) @ U
    U = onb(T["H_D54"]) @ U
    U = ctrl(cfg["Phi_D54"], [2, 3]) @ U
    U = phase_ab(cfg["S_levels"], {3: cfg["S_phase"]}) @ U
    U = ctrl(cfg["U"], [1, 3]) @ U
    U = ctrl(cfg["V"], [1, 3]) @ U
    U = ctrl(cfg["Vbar"], [1, 3]) @ U
    U = onb(T["H_S"]) @ U
    U = onb(np.diag([1, 1, 1, -1])) @ U
    return U


T27_paper = perm27(lambda p, q, r: (p, q + p * r, r))           # q -> q + p r
DFT_r = kron(I3, I3, F)                                          # H3 (= F, coauthor's convention) on r
T54_paper = perm27(lambda p, q, r: (p, -q, -r if p == 0 else r))  # control a_0 = 0 as in the paper
U_lin = block27(slice(0, 9), perm27(lambda p, q, r: (p, r, -q))[0:9, 0:9])  # (q,r) -> (r,-q) on p=0
ALL_A = list(range(27))

as_given = dict(phi27_c=1, T_D27=T["T_D27"], DFT_D27=T["DFT_D27"], T_D54=T["T_D54"], Phi_D54=T["Phi_D54"],
                S_levels=[0], S_phase=1j, U=T["U"], V=T["V"], Vbar=T["Vbar"])
fixed = dict(phi27_c=2, T_D27=T27_paper, DFT_D27=DFT_r, T_D54=T54_paper, Phi_D54=T["Phi_D54"],
             S_levels=ALL_A, S_phase=1j, U=U_lin, V=None, Vbar=None)
# Lambda(V), Lambda(Vbar) with the 27-dim block phase restored (SU normalisation removed):
# V block = i*V = F on q (p=1), Vbar block = i*conj(V) = -conj(F) on q (p=2)
fixed["V"] = block27(slice(9, 18), np.kron(1j * V, I3))
fixed["Vbar"] = block27(slice(18, 27), np.kron(1j * V.conj(), I3))

print()
print("=" * 78)
print("2. U_F assembled from the stages as given (paper controls), both labelings")
print("=" * 78)
for sign in (1, -1):
    for c in (0, 1, 2):
        for slv in ([0], ALL_A):
            cfg = dict(as_given, phi27_c=c, S_levels=slv)
            cl, cr, off, _ = evaluate(build(cfg), sign)
            print("  labeling %+d  Phi_D27=w^{%d pqr}  S on a=%-4s  L-blocks: %-22s R-blocks: %-22s  |offdiag H_E|/|H_E| = %.3f"
                  % (sign, c, "0" if slv == [0] else "all", fmt(cl), fmt(cr), off))
print("  -> no variant of the as-given stages block-diagonalizes the group (target: %s)." % fmt(GOOD))

print()
print("=" * 78)
print("3. Stage-by-stage diagnosis: start from the corrected U_F and put back ONE coauthor stage")
print("=" * 78)
sign = 1
cl, cr, off, _ = evaluate(build(fixed), sign)
print("  corrected U_F:                        L %-24s R %-24s offdiag(H_E) %.2e" % (fmt(cl), fmt(cr), off))
swaps = {
    "T_D27 target (X^-1 on all digits)": dict(T_D27=T["T_D27"]),
    "DFT_D27 target (on p, not r)": dict(DFT_D27=T["DFT_D27"]),
    "T_D54 target (r-swap controlled on p=2)": dict(T_D54=T["T_D54"]),
    "Phi_D54 target -> identity": dict(Phi_D54=np.eye(27)),
    "Phi_D54 target -> minus itself": dict(Phi_D54=-T["Phi_D54"]),
    "Lambda(S) only on a=0 (first draft)": dict(S_levels=[0]),
    "Lambda(S) on a=0 and p!=0 only": dict(S_levels=[0] + list(range(9, 27))),
    "U target (x->x+2 on levels 1..8)": dict(U=T["U"]),
    "V, Vbar targets as stored (SU phase -i/+i)": dict(V=T["V"], Vbar=T["Vbar"]),
    "Phi_D27 = w^{pqr} (H3 chi^2 H3^dag w/ H3=F)": dict(phi27_c=1),
}
for name, ch in swaps.items():
    cl, cr, off, _ = evaluate(build(dict(fixed, **ch)), sign)
    ok = "OK" if (cl == GOOD and cr == GOOD) else "BROKEN"
    print("  %-44s %-6s L %-24s R %-24s offdiag(H_E) %.3f" % (name, ok, fmt(cl), fmt(cr), off))

# ---------------------------------------------------------------- full verification of the corrected U_F
UF = build(fixed)
G = GROUPS[1]
assert np.allclose(UF @ UF.conj().T, np.eye(108))
allL = regular(G["tab"], range(108), "L"); allR = regular(G["tab"], range(108), "R")
print()
print("=" * 78)
print("4. Corrected U_F, full checks (all 108 L_g and R_g)")
print("=" * 78)
print("  L-blocks:", fmt(components([UF @ M @ UF.conj().T for M in allL])),
      "  R-blocks:", fmt(components([UF @ M @ UF.conj().T for M in allR])), "  target:", fmt(GOOD))
Ht = UF @ G["HE"] @ UF.conj().T
print("  max |offdiag(U H_E U^dag)| = %.2e" % np.abs(Ht - np.diag(np.diag(Ht))).max())
fd = np.round(np.diag(Ht).real, 6).reshape(27, 4)
vals, cnt = np.unique(fd, return_counts=True)
print("  diagonal values and multiplicities:", list(zip(vals.tolist(), cnt.tolist())))

# irrep at each (a,b): central characters from class sums
def conj_classes(tab):
    e = [g for g in range(108) if all(tab[g, h] == h for h in range(108))][0]
    inv = {g: [h for h in range(108) if tab[g, h] == e][0] for g in range(108)}
    seen, cls = set(), []
    for g in range(108):
        if g in seen: continue
        c = sorted({tab[tab[h, g], inv[h]] for h in range(108)}); cls.append(c); seen |= set(c)
    return cls

els, tab = G["els"], G["tab"]
cls = conj_classes(tab)
S_of = [k % 4 for k in range(108)]
cand = {}
for k in range(4):
    cand["1_%d" % k] = (1, [1j ** (k * S_of[c[0]]) for c in cls])
    cand["3x1_%d" % k] = (3, [np.trace(els[c[0]]) * 1j ** (k * S_of[c[0]]) for c in cls])
    cand["3bx1_%d" % k] = (3, [np.trace(els[c[0]]).conj() * 1j ** (k * S_of[c[0]]) for c in cls])
Ks = [UF @ sum(regular(tab, c, "L")) @ UF.conj().T / len(c) for c in cls]
for K in Ks:
    assert np.abs(K - np.diag(np.diag(K))).max() < 1e-9
label = [[None] * 4 for _ in range(27)]
for a in range(27):
    for b in range(4):
        v = np.array([K[4 * a + b, 4 * a + b] for K in Ks])
        nm = [n for n, (d, ch) in cand.items() if np.allclose(v, np.array(ch) / d)]
        label[a][b] = nm[0] if nm else "4"
print()
print("  f(a,b) = diag(U_F H_E U_F^dag) and irrep at (a,b):   [a = (p,q,r)]")
print("   a  (p,q,r) |   b=0        b=1        b=2        b=3")
for a in range(27):
    print("  %2d  (%d,%d,%d) | " % (a, a // 9, (a // 3) % 3, a % 3) +
          "  ".join("%4.0f %-6s" % (fd[a, b], label[a][b]) for b in range(4)))

# ---------------------------------------------------------------- f = 18 - 18 w(a) c(b) ?
def wvec(lab):
    return np.array([1 if lab[a][0].startswith("1_") else (1 / 3 if lab[a][0].startswith("3") else 0) for a in range(27)])


def sector_c(fdiag, wa):
    """c(b) separately on the 1-d sector (w=1) and the 3-d sector (w=1/3)."""
    out = {}
    for nm, val in (("1-d", 1.0), ("3-d", 1 / 3)):
        m = np.isclose(wa, val)
        cs = (18 - fdiag[m, :]) / (18 * val)
        assert np.allclose(cs, cs[0]), "c depends on a inside the %s sector" % nm
        out[nm] = np.round(cs[0], 9) + 0.0
    return out


wa = wvec(label)
consistent_w = all(np.allclose([1 if label[a][b].startswith("1_") else (1 / 3 if label[a][b].startswith("3") else 0)
                                for a in range(27)], wa) for b in range(4))
cb_single = [np.mean((18 - fd[wa > 0, b]) / (18 * wa[wa > 0])) for b in range(4)]
fit_single = np.allclose(fd, 18 - 18 * np.outer(wa, cb_single))
cs = sector_c(fd, wa)
fit_two = np.allclose(fd, 18 - 18 * np.where(np.isclose(wa, 1)[:, None], cs["1-d"][None, :], cs["3-d"][None, :]) * wa[:, None])
print()
print("  w(a) independent of b:", consistent_w)
print("  w=1   at a =", [a for a in range(27) if wa[a] == 1])
print("  w=1/3 at a =", [a for a in range(27) if np.isclose(wa[a], 1 / 3)], " (p=1: 3 x lambda_k, p=2: 3bar x lambda_k)")
print("  w=0   at a =", [a for a in range(27) if wa[a] == 0], " (both 4-d irreps)")
print("  single c(b) with f = 18 - 18 w(a) c(b):", fit_single)
print("  per-sector c(b):  1-d sector c(b) =", cs["1-d"].tolist(), "   3-d sector c(b) =", cs["3-d"].tolist(),
      "   reproduces f exactly:", fit_two)
for nm, rows in (("1-d (a=0)", [0]), ("3 (p=1)", range(9, 18)), ("3bar (p=2)", range(18, 27))):
    ks = [sorted({label[a][b] for a in rows}) for b in range(4)]
    print("  Z4 label k on b=0..3, %-10s:" % nm, [k[0].split("_")[-1] for k in ks])

# robustness: the k-placement under the other choices that still give a valid FFT
print()
print("  robustness over the remaining free conventions (all are valid FFTs):")
for sph in (1j, -1j):
    for ps in (1, -1):
        for vs in (1, -1):
            cfg = dict(fixed, S_phase=sph, Phi_D54=ps * T["Phi_D54"],
                       V=block27(slice(9, 18), np.kron(vs * 1j * V, I3)),
                       Vbar=block27(slice(18, 27), np.kron(vs * 1j * V.conj(), I3)))
            cl, cr, off, H2 = evaluate(build(cfg), 1)
            d2 = np.round(np.diag(H2).real, 6).reshape(27, 4)
            c2 = sector_c(d2, wa)
            print("    S=%-2s Phi_D54 %+d  Lambda(V),Lambda(Vbar) blocks %+d*(F, -Fbar) : L %-14s R %-14s  c_1d = %-22s c_3d = %s"
                  % ("i" if sph == 1j else "-i", ps, vs, fmt(cl), fmt(cr), c2["1-d"].tolist(), c2["3-d"].tolist()))

print()
print("  corrected U_F under the coauthor's labeling (exponent = -trit for p,q,r):")
for nm, ch in (("as corrected", {}), ("with T_D27: q -> q - pr", dict(T_D27=perm27(lambda p, q, r: (p, q - p * r, r)))),
               ("q - pr and Phi_D27 = w^{pqr}", dict(T_D27=perm27(lambda p, q, r: (p, q - p * r, r)), phi27_c=1))):
    cl, cr, off, _ = evaluate(build(dict(fixed, **ch)), -1)
    print("    %-30s L %-24s R %-24s offdiag(H_E) %.2e" % (nm, fmt(cl), fmt(cr), off))

# ---------------------------------------------------------------- the phase gate this U_F needs
print()
print("=" * 78)
print("5. Phase gate for this U_F:  U_F^dag Uphase U_F = e^{-i theta H_E}  (up to e^{-18 i theta})")
print("=" * 78)
theta = 0.37
phi1 = np.array([18 * theta if a == 0 else 0 for a in range(27)])            # 1-d sector, w = 1
phi3 = np.array([6 * theta if a >= 9 else 0 for a in range(27)])            # 3-d sectors, w = 1/3
Sd = lambda ph: np.diag(np.exp(1j * ph))                                     # S(phi) = sum_a e^{i phi_a}|a><a|
Pb = lambda b: np.diag([1.0 if x == b else 0 for x in range(4)])
# f = 18 - 18 w c  ->  e^{-i theta f} = e^{-18 i theta} e^{+i 18 theta w c}; S(-phi) convention of the paper sits at c = +1
Uphase = (np.kron(Sd(phi1), Pb(0)) + np.kron(Sd(-phi1), Pb(1))      # 1-d: c = +1 at b=0, -1 at b=1
          + np.kron(Sd(-phi3), Pb(2)) + np.kron(Sd(phi3), Pb(3)))     # 3-d: c = -1 at b=2, +1 at b=3
target = np.exp(18j * theta) * __import__("scipy.linalg", fromlist=["expm"]).expm(-1j * theta * G["HE"])
print("  Uphase = |0><0| S(+phi1) + |1><1| S(-phi1) + |2><2| S(-phi3) + |3><3| S(+phi3),"
      "  phi1_a = 18 theta delta_{a0}, phi3_a = 6 theta [a>=9]")
print("  (sign convention here: S(phi)|a> = e^{i phi_a}|a>, i.e. e^{-i theta f})")
print("  U_F^dag Uphase U_F == e^{18 i theta} e^{-i theta H_E}:", np.allclose(UF.conj().T @ Uphase @ UF, target))

# ---------------------------------------------------------------- copies of each irrep (paper Sec. VIII)
print()
print("=" * 78)
print("6. Copies of each irrep under left multiplication: same matrices as the first copy?")
print("=" * 78)
TL = [UF @ M @ UF.conj().T for M in allL]
Sup = sum(np.abs(X) for X in TL) > 1e-8; Sup = Sup | Sup.T
comp = -np.ones(108, int); blocks = []
for i in range(108):
    if comp[i] >= 0: continue
    st, mem = [i], [i]; comp[i] = len(blocks)
    while st:
        x = st.pop()
        for y in np.nonzero(Sup[x])[0]:
            if comp[y] < 0: comp[y] = len(blocks); st.append(y); mem.append(y)
    blocks.append(sorted(mem))
irreps = {}
for B in blocks:
    chi = tuple(np.round([np.trace(X[np.ix_(B, B)]) for X in TL], 6))
    irreps.setdefault(chi, []).append(B)
for chi, Bs in sorted(irreps.items(), key=lambda kv: len(kv[1][0])):
    ref = [X[np.ix_(Bs[0], Bs[0])] for X in TL]
    same = sum(all(np.allclose(X[np.ix_(B, B)], R, atol=1e-8) for X, R in zip(TL, ref)) for B in Bs)
    print(f"  dim {len(Bs[0])}: {len(Bs)} copies, {same} with the matrices of the first copy, states {[int(x) for x in Bs[0][:4]]}...")

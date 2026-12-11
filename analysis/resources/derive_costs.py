"""Resource cost of the Sigma(36x3) primitives on |a>_27 |b>_4, derived from the compiled SNAP+D pieces.

Run from s108_qudits:   python3 -I analysis/resources/derive_costs.py        (numpy + scipy only, ~1 min)

What it does
  1. Builds every compiled piece as an exact unitary, and checks the archive target of each piece against it.
  2. Writes each primitive (U_-1, U_x, U_F, U_phase, U_Tr) as a list of value-controlled pieces,
     multiplies them out (sparse, on the full 108 / 108x108 / 108x7 space) and checks the product is the primitive.
     Each compiled piece is given a random global phase (the compiler fixes only |Tr|), and the phase-fix SNAPs
     the decomposition needs are computed and counted.  This gives the copy count of each piece per primitive.
  3. Table I: for each primitive and eps, min sum_i n_i subject to sum_i (1 - F_i) <= eps, over every copy
     separately (exact DP over the integer total depth: best[n] = min sum_i (1 - F_i) with sum_i n_i = n, no rounding).
  4. Per Trotter step (Lamm:2019bik, Fig. 1 and Eqs. 11-12, verified below on Sigma(36x3)): per link U_F, U_phase,
     U_F^dag; per plaquette 6 U_-1, 6 U_x, 1 U_Tr.  Global DP over all pieces of one step at budget 0.1.
  5. Reproduces the coauthor's Table I rows and the 15063 where possible.

Conventions (see README.md)
  g = w^p C^q E^r V^s <-> |a = 9p+3q+r>|b = s>, basis index 4a+b (analysis/s108.py). Digits: p,q,r of a; b0 = b%2, b1 = b//2.
  U_conj(h) = V h V^-1 (paper definition).  A control is a conjunction of digit values of other registers
  (e.g. "b1 = 1", "r = 2", or the full value (a,b)); conditioning is free.
  A power that is the inverse of a compiled piece (U^-1 = U^{n-1}) is the inverted circuit: same depth and F.
  Any other power (U_conj^2) counts as that many copies.
  An exact diagonal (SNAP, possibly value-controlled) costs 1 layer with F = 1.
  CUCONJ is the joint (b-controlled) conjugation sum_b |b><b| (x) U_conj^b: one SNAP/D circuit with shared
  displacements and b-dependent SNAPs (recompile_joint/), used once in U_-1 (inverted) and once in U_x.
  U_Tr is exact: four SNAPs on |a> controlled by b = 0..3 (no ancilla, no X_7 pieces); U_Tr and U_phase are each counted as one joint SNAP on (a, b).
  All F are Denis's F = (|Tr|/N)^2 evaluated in the physical cavity: every circuit (recompiled, archive, local) is rebuilt
  from its gate list at NPHYS = 120 Fock levels, SNAP phases 0 on levels >= the stored dimension (35 = 27 + 8 guards, or
  12 = 4 + 8 for the ququart pieces).  120 agrees with 200 levels to 1e-6 (review/adversarial/table1/VERDICT.md).  No
  truncation-gap rule: a circuit that exploits the stored truncation is simply scored low at 120.
"""
import csv, glob, itertools, json, os, pathlib, sys
from collections import Counter, defaultdict
import numpy as np
import scipy.sparse as sp
from scipy.linalg import expm

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
from s108 import ELEMS, LABELS, index, w, C, E, F as F3, V, mp  # noqa: E402

DENIS = ROOT / "denis_data" / "Data and codes"
RNG = np.random.default_rng(1)
EPS = (0.1, 0.01, 0.001)
NPHYS = 120       # Fock levels of the physical cavity in which every compiled circuit is scored

# =====================================================================================================
#  DATA SOURCE TABLE: piece -> sources, tried in order; the first that gives at least one depth is used.
#  Edit here when recompile/ (U^-1_27, U_conj) and recompile_fft/ (FFT stages) finish.
#    ("rc", glob)          recompiled circuits {"metadata": {...}, "gates": [...]}: F is recomputed from the gates
#                          against the matching target (recompile_fft/targets/<name>.json or a target_*.json next
#                          to the circuit), and the target itself is checked against the ideal piece.
#    ("denis", folder)     analysis/denis_circuits.csv (F recomputed from Denis's stored circuits, status ok),
#                          depth folders directly under this archive folder only.
#    ("csv", file, series) a plotted-data style CSV (series,n_gates,fidelity[,...]): F as stored in the CSV, NOT at 120
#                          levels (only the UCONJ fallback, never reached: recompile_joint/ has uconj, and UCONJ is not
#                          used by any primitive; CUCONJ is).
#    ("local", stem)       analysis/resources/compiled/<stem>_L*.json (compile_powers.py), best F per depth.
#    ("best", [src, ...])  all listed sources merged: max F per depth (sources whose target is not the needed unitary dropped).
#  status: "final" = target checked correct; "PROVISIONAL" = archive target is not the needed unitary.
# =====================================================================================================
SOURCES = {
    # recompile_joint/ (multi-restart joint-SNAP compiler, verified by recompile_joint/verify.py) first: newest wins
    "UCONJ": [("rc", "recompile_joint/circuits/uconj/L*.json"), ("rc", "recompile/circuits/conj*/L*.json"), ("rc", "recompile/circuits/uconj*/L*.json"),
              ("csv", "analysis/conj_inverse_from_circuits.csv", "inv_conj"),       # inverted circuits, verified
              ("denis", "Calcolo_inversa/Calcolo coniugata")],
    "CUCONJ": [("rc", "recompile_joint/circuits/cuconj/L*.json")],
    "INV27": [("rc", "recompile_joint/circuits/inv27/L*.json"), ("rc", "recompile/circuits/inv27*/L*.json"), ("rc", "recompile/circuits/uinv*/L*.json"),
              ("rc", "recompile/circuits/hinv*/L*.json"),
              ("denis", "Calcolo_inversa/Calcolo inversa")],
    "INV4": [("denis", "Calcolo_inversa/Calcolo inversa h ququart"), ("rc", "recompile_joint/circuits/INV4/L*.json")],   # round 13: our pipeline at d=4
    # MP/MQ/MR/FFT_Z3/T27/DFT27: recompile_joint/ (CP-01b) and Denis's circuits merged, best F per depth
    "MP": [("best", [("rc", "recompile_joint/circuits/MP/L*.json"), ("denis", "Calcolo Multiplication gate/controlled by p")])],
    "MQ": [("best", [("rc", "recompile_joint/circuits/MQ/L*.json"), ("denis", "Calcolo Multiplication gate/controlle by q")])],
    "MR": [("best", [("rc", "recompile_joint/circuits/MR/L*.json"), ("denis", "Calcolo Multiplication gate/controlled by r")])],
    "X4": [("local", "X4p1"), ("rc", "recompile_joint/circuits/X4/L*.json")],
    "X4SQ": [("denis", "Calcolo Multiplication gate/multiplication_ququart_shift_cd_ab"), ("local", "X4p2"), ("rc", "recompile_joint/circuits/X4SQ/L*.json")],   # round 13 recompiles
    "FFT_Z3": [("best", [("rc", "recompile_joint/circuits/FFT_Z3/L*.json"), ("rc", "recompile_fft/circuits/fft_z3/L*.json"),
                         ("denis", "Calcolo_FFT_27/FFT_Z3")])],
    "T27": [("best", [("rc", "recompile_joint/circuits/T27/L*.json"), ("rc", "recompile_fft/circuits/tw27/L*.json")])],
    "DFT27": [("best", [("rc", "recompile_joint/circuits/DFT27/L*.json"), ("rc", "recompile_fft/circuits/dft27/L*.json")])],
    "T54": [("best", [("rc", "recompile_joint/circuits/tw54/L*.json"), ("rc", "recompile_fft/circuits/tw54/L*.json")])],
    "H54": [("rc", "recompile_fft/circuits/H_bhi/L*.json"), ("denis", "Calcolo_FFT_54/dft (on ququart: Hadamard)"), ("rc", "recompile_joint/circuits/Hbhi/L*.json")],
    "LU": [("best", [("rc", "recompile_joint/circuits/LU/L*.json"), ("rc", "recompile_fft/circuits/U/L*.json")])],
    "LV": [("rc", "recompile_joint/circuits/LV/L*.json"), ("rc", "recompile_fft/circuits/V/L*.json"), ("denis", "Calcolo_FFT_108/twiddle_108_v_gate")],
    "LVB": [("rc", "recompile_joint/circuits/LVB/L*.json"), ("rc", "recompile_fft/circuits/Vbar/L*.json"), ("denis", "Calcolo_FFT_108/twiddle_108_v_inverse_gate")],
    "HS": [("rc", "recompile_fft/circuits/H_blo/L*.json"), ("denis", "Calcolo_FFT_108/dft ququart gate hadamard"), ("rc", "recompile_joint/circuits/Hblo/L*.json")],
}
TARGET_JSON = {  # where the compiled target of a recompiled piece lives (checked against the ideal piece)
    "recompile_fft/circuits/fft_z3": "recompile_fft/targets/fft_z3.json", "recompile_fft/circuits/tw27": "recompile_fft/targets/tw27.json",
    "recompile_fft/circuits/dft27": "recompile_fft/targets/dft27.json", "recompile_fft/circuits/tw54": "recompile_fft/targets/tw54.json",
    "recompile_fft/circuits/H_bhi": "recompile_fft/targets/H_bhi.json", "recompile_fft/circuits/U": "recompile_fft/targets/U.json",
    "recompile_fft/circuits/V": "recompile_fft/targets/V.json", "recompile_fft/circuits/Vbar": "recompile_fft/targets/Vbar.json",
    "recompile_fft/circuits/H_blo": "recompile_fft/targets/H_blo.json",
    # recompile_joint/circuits/<piece>/target_<piece>.json is found next to the circuits (export.py writes it)
}

# =====================================================================================================
#  1. Exact pieces
# =====================================================================================================
PQR = list(itertools.product(range(3), repeat=3))
I3, I4 = np.eye(3), np.eye(4)
Hd = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
D27 = [ELEMS[4 * a] for a in range(27)]
lab27 = lambda M: LABELS[index(M)][0]
Vi = np.linalg.inv(V)


def perm(f, n):
    P = np.zeros((n, n), complex)
    for i in range(n):
        P[f(i), i] = 1
    return P


def perm27(fn):
    return perm(lambda a: (lambda p, q, r: 9 * (p % 3) + 3 * (q % 3) + r % 3)(*fn(a // 9, (a // 3) % 3, a % 3)), 27)


def kron(*a):
    out = np.eye(1)
    for x in a:
        out = np.kron(out, x)
    return out


def block27(sl, M9):
    U = np.eye(27, dtype=complex); U[sl, sl] = M9; return U


def load_target(path):
    t = json.load(open(path)); return np.array(t["real"]) + 1j * np.array(t["imag"])


def archive_target(folder, N):
    for f in sorted((DENIS / folder).rglob("target_*.json")):
        if ".ipynb_checkpoints" in f.parts: continue
        U = load_target(f)
        if U.shape[0] == N: return U
    return None


PIECES = {  # the unitary each decomposition needs (up to the global phase the compiler cannot see)
    "UCONJ": perm(lambda a: lab27(V @ D27[a] @ Vi), 27),                    # h -> V h V^-1
    "INV27": perm(lambda a: lab27(np.linalg.inv(D27[a])), 27),              # h -> h^-1
    "INV4": perm(lambda b: (-b) % 4, 4),                                    # s -> -s
    "MP": perm27(lambda p, q, r: (p + 1, q, r)),                            # left mult. by w     (p = 1)
    "MQ": perm27(lambda p, q, r: (p, q + 1, r)),                            # left mult. by C     (q = 1)
    "MR": perm27(lambda p, q, r: (p + q, q, r + 1)),                        # left mult. by E     (r = 1)
    "X4": perm(lambda b: (b + 1) % 4, 4), "X4SQ": perm(lambda b: (b + 2) % 4, 4),
    # FFT stages: the corrected stages of analysis/uf_assembly_check.py ("fixed")
    "FFT_Z3": -kron(F3, F3, I3),
    "T27": perm27(lambda p, q, r: (p, q + p * r, r)),
    "DFT27": kron(I3, I3, F3),
    "T54": perm27(lambda p, q, r: (p, -q, -r if p == 0 else r)),
    "H54": np.kron(Hd, np.eye(2)), "HS": np.kron(np.eye(2), Hd),
    "LU": block27(slice(0, 9), perm27(lambda p, q, r: (p, r, -q))[0:9, 0:9]),
    "LV": block27(slice(9, 18), np.kron(1j * V, I3)),
    "LVB": block27(slice(18, 27), np.kron(1j * V.conj(), I3)),
}
# joint b-controlled conjugation on (a, b), basis index 4a+b: |a>|b> -> |sigma^b(a)>|b>
CUCONJ_BLOCKS = np.array([np.linalg.matrix_power(PIECES["UCONJ"], b) for b in range(4)])


def joint108(blocks):
    """sum_b |b><b| (x) blocks[b] in the 4a+b basis."""
    M = np.zeros((108, 108), complex)
    for b in range(4): M[b::4, b::4] = blocks[b]
    return M


PIECES["CUCONJ"] = joint108(CUCONJ_BLOCKS)
ARCHIVE_FOLDER = {k: s[1] for k, v in SOURCES.items() for s in v if s[0] == "denis"}


def relation(T, U):
    """How the compiled target T relates to the needed unitary U."""
    N = U.shape[0]
    if T is None: return "no target"
    if abs(abs(np.trace(U.conj().T @ T)) - N) < 1e-8: return "equal"
    if abs(abs(np.trace(U @ T)) - N) < 1e-8: return "inverse (same depth/F)"
    R = T @ U.conj().T
    if np.allclose(R, np.diag(np.diag(R))) and np.allclose(abs(np.diag(R)), 1): return "equal up to a diagonal (exact SNAP fix)"
    return "WRONG"


# =====================================================================================================
#  2. Data
# =====================================================================================================
_EIG = {}


def circuit_matrix(gates, n=NPHYS, cols=None):
    """The circuit at n Fock levels; SNAP phases beyond the stored ones are 0.  Only the first `cols` columns (the logical
    inputs) are propagated when cols is given.  D(r e^{i phi}) = e^{i phi n} exp(r(a^dag - a)) e^{-i phi n}, with
    exp(r(a^dag - a)) = W diag(e^{-i r lam}) W^dag from one eigendecomposition of K = i(a^dag - a) per n (checked
    against scipy expm in the self-test below)."""
    if n not in _EIG:
        A = np.diag(np.sqrt(np.arange(1, n)), 1).astype(complex); lam, W = np.linalg.eigh(1j * (A.conj().T - A))
        _EIG[n] = (lam, W, W.conj().T)
    lam, W, Wd = _EIG[n]; nn = np.arange(n)
    M = np.eye(n, dtype=complex)[:, :cols] if cols else np.eye(n, dtype=complex)
    for g in gates:
        if g["type"] == "snap":
            ph = np.zeros(n); p = np.asarray(g["phases"], float)[:n]; ph[:len(p)] = p
            M = np.exp(1j * ph)[:, None] * M
        else:
            a = g["amplitude"]; x = complex(a["re"], a["im"]) if isinstance(a, dict) else complex(*a)
            r, phi = abs(x), np.angle(x); e = np.exp(1j * phi * nn)[:, None]
            M = e * (W @ (np.exp(-1j * r * lam)[:, None] * (Wd @ (e.conj() * M))))
    return M


def _selftest_circuit_matrix():
    rng = np.random.default_rng(0); n = 40; A = np.diag(np.sqrt(np.arange(1, n)), 1).astype(complex)
    gates, Mref = [], np.eye(n, dtype=complex)
    for _ in range(4):
        x = complex(*rng.normal(0, 0.7, 2)); ph = rng.uniform(0, 2 * np.pi, 35)
        gates += [{"type": "disp", "amplitude": {"re": x.real, "im": x.imag}}, {"type": "snap", "phases": ph.tolist()}]
        Mref = expm(x * A.conj().T - np.conj(x) * A) @ Mref; P = np.zeros(n); P[:35] = ph; Mref = np.exp(1j * P)[:, None] * Mref
    err = np.abs(circuit_matrix(gates, n, cols=27) - Mref[:, :27]).max()
    assert err < 1e-10, err


_selftest_circuit_matrix()


DENIS_ROWS = list(csv.DictReader(open(ROOT / "analysis" / "denis_circuits.csv")))


def load_source(piece, src):
    """-> (list of (n, F)), description, target relation"""
    kind = src[0]
    if kind == "denis":
        rows = [r for r in DENIS_ROWS if r["status"] == "ok" and r["folder"].startswith(src[1] + "/")
                and "/" not in r["folder"][len(src[1]) + 1:]]
        pts = []
        for r in rows:      # rebuilt at NPHYS levels against the target stored next to the circuit (checked below)
            T = load_target(DENIS / r["folder"] / r["target"]); N = T.shape[0]
            Vc = circuit_matrix(json.load(open(DENIS / r["folder"] / r["circuit"]))["gates"], cols=N)[:N, :N]
            pts.append((int(r["n_layers"]), (abs(np.trace(T.conj().T @ Vc)) / N) ** 2))
        return pts, f"archive circuits {src[1]}/ (analysis/denis_circuits.csv, F recomputed at {NPHYS} levels)", relation(archive_target(src[1], PIECES[piece].shape[0]), PIECES[piece])
    if kind == "csv":
        pts = []
        for r in csv.reader(open(ROOT / src[1])):
            if not r or r[0].startswith("#") or r[0] == "series" or r[0].strip() != src[2]: continue
            pts.append((int(r[1]), float(r[2])))
        rel = "inverse (same depth/F)" if piece == "UCONJ" else "?"
        return pts, f"{src[1]} [{src[2]}]", rel
    if kind == "local":
        pts, rels = [], set()
        for f in glob.glob(str(HERE / "compiled" / f"{src[1]}_L*.json")):
            d = json.load(open(f)); U = PIECES[piece]; N = U.shape[0]
            pts.append((d["n_layers"], (abs(np.trace(U.conj().T @ circuit_matrix(d["gates"], cols=N)[:N, :N])) / N) ** 2))
        return pts, f"analysis/resources/compiled/{src[1]}_L*.json (compile_powers.py, F recomputed at {NPHYS} levels)", "equal (compiled here)"
    if kind == "rc":
        files = sorted(glob.glob(str(ROOT / src[1])))
        if not files: return [], src[1], "no data"
        pts, rels = [], set()
        for f in files:
            try:
                d = json.load(open(f))
            except (json.JSONDecodeError, OSError):      # file still being written by a running job
                continue
            m = d.get("metadata", {}); N = m.get("N", PIECES[piece].shape[0])
            folder = str(pathlib.Path(f).parent.relative_to(ROOT))
            tj = TARGET_JSON.get(folder) or next(iter(sorted(glob.glob(str(pathlib.Path(f).parent / "target_*.json")))), None)
            T = load_target(ROOT / tj) if tj else None
            rels.add(relation(T, PIECES[piece]))
            if T is not None and d.get("gates_b"):          # joint circuit: one 27-level block per b
                Vc = joint108([circuit_matrix(g, cols=N)[:N, :N] for g in d["gates_b"]]); Fv = (abs(np.trace(T.conj().T @ Vc)) / 108) ** 2
            elif T is not None and d.get("gates"):
                Vc = circuit_matrix(d["gates"], cols=N)[:N, :N]; Fv = (abs(np.trace(T.conj().T @ Vc)) / N) ** 2
            else:
                Fv = m.get("fidelity")
            pts.append((int(m.get("n_layers")), float(Fv)))
        return pts, f"{src[1]} (F recomputed from gates at {NPHYS} levels)", " / ".join(sorted(rels))
    raise ValueError(kind)


def load_best(piece, subs):
    """("best", [src, ...]): every listed source, max F per depth (each depth keeps the circuit of the source that is
    best there).  A source whose target is not the needed unitary is left out."""
    best, parts, rels = {}, [], set()
    for s in subs:
        pts, desc, rel = load_source(piece, s)
        if not pts or not rel.startswith(("equal", "inverse")): continue
        rels.add(rel); tag = s[1].split("/")[0] if s[0] == "rc" else "archive"
        for n, Fv in pts:
            if Fv > best.get(n, (0.0, ""))[0]: best[n] = (Fv, tag)
        parts.append(desc)
    if not best: return [], "NO DATA", "-"
    won = defaultdict(list)
    for n in sorted(best): won[best[n][1]].append(n)
    desc = "best per depth of: " + "; ".join(parts) + "\n          depth from: " + "; ".join(f"{t} {v}" for t, v in won.items())
    return [(n, Fv) for n, (Fv, _) in best.items()], desc, " / ".join(sorted(rels))


DATA, DATA_INFO = {}, {}
for piece, srcs in SOURCES.items():
    for s in srcs:
        pts, desc, rel = load_best(piece, s[1]) if s[0] == "best" else load_source(piece, s)
        if pts:
            best = {}
            for n, Fv in pts: best[n] = max(best.get(n, 0.0), Fv)
            DATA[piece] = sorted(best.items())
            DATA_INFO[piece] = (desc, rel)
            break
    else:
        DATA[piece], DATA_INFO[piece] = [], ("NO DATA", "-")

# =====================================================================================================
#  3. Decomposition engine
# =====================================================================================================
DIGITS = {"a": {"p": lambda x: x // 9, "q": lambda x: (x // 3) % 3, "r": lambda x: x % 3},
          "b": {"b0": lambda x: x % 2, "b1": lambda x: x // 2}}


def kind(reg):  # register name -> 'a', 'b' or 'c'
    return reg[0]


class Step:
    def __init__(self, piece, target, ctrl=None, power=1, W=None, compiled=None, exact=False, label=None, jctrl=None):
        """jctrl: name of a register whose full value selects the block W[value] (joint piece: W is an array of
        blocks, one compiled circuit with one global phase).  ctrl: conjunction of digit values (as before)."""
        self.piece, self.target, self.ctrl, self.power, self.exact = piece, target, ctrl or {}, power, exact
        self.jctrl = jctrl
        base = PIECES[piece] if W is None else W
        self.W = base if power == 1 else np.linalg.inv(base) if power == -1 else None
        self.compiled = None if exact else (self.W if compiled is None else (compiled if power == 1 else np.linalg.inv(compiled)))
        self.label = label or (piece + ("^-1" if power == -1 else ""))


def ctrl_ok(ctrl, vals, regs):
    for key, v in ctrl.items():
        reg, _, dig = key.partition(".")
        x = vals[regs.index(reg)]
        if (DIGITS[kind(reg)][dig](x) if dig else x) != v: return False
    return True


def step_op(st, regs, dims, U):
    """Sparse operator of a (controlled) single-register unitary U on the full register space."""
    N = int(np.prod(dims)); t = regs.index(st.target); strides = np.cumprod([1] + dims[::-1])[::-1][1:]
    rows, cols, vals = [], [], []
    Us = U if st.jctrl else [U]
    bycols = []
    for Ub in Us:
        bycol = defaultdict(list)
        for i in range(Ub.shape[0]):
            for j in range(Ub.shape[1]):
                if abs(Ub[i, j]) > 1e-13: bycol[j].append((i, Ub[i, j]))
        bycols.append(bycol)
    jc = regs.index(st.jctrl) if st.jctrl else None
    for x in range(N):
        v = list(np.unravel_index(x, dims))
        if ctrl_ok(st.ctrl, v, regs):
            bycol = bycols[v[jc]] if st.jctrl else bycols[0]
            for i, u in bycol[v[t]]:
                rows.append(x + (i - v[t]) * strides[t]); cols.append(x); vals.append(u)
        else:
            rows.append(x); cols.append(x); vals.append(1.0)
    return sp.csr_matrix((vals, (rows, cols)), shape=(N, N), dtype=complex)


def diag_layers(d, regs, dims):
    """Exact-SNAP layers for a phase-fix diagonal d on the register space: SNAPs on one register, each conditioned
    on a conjunction of digit values of one other register (Moebius expansion over the two bits of |b>_4,
    minimized over the polarity of each bit); a phase depending on the control alone is one more SNAP."""
    th = d.reshape(dims) / d.flat[0]
    dep = [k for k in range(len(dims)) if not np.allclose(th, np.take(th, [0], axis=k).repeat(dims[k], axis=k))]
    if not dep: return 0
    if len(dep) == 1: return 1
    if len(dep) > 2: raise ValueError("diagonal depends on more than two registers")
    k1, k2 = dep
    M = np.moveaxis(th, (k1, k2), (0, 1)).reshape(dims[k1], dims[k2], -1)[:, :, 0]
    nonconst = lambda f: not np.allclose(f, f[0])
    if np.allclose(M, np.outer(M[:, 0], M[0, :]) / M[0, 0]):  # factorizes: one SNAP on each register
        return nonconst(M[:, 0]) + nonconst(M[0, :])
    best = None
    for ctl, Mt in ((k2, M), (k1, M.T)):
        if kind(regs[ctl]) == "b":
            for m in range(4):
                a0, a1, a2, a3 = (Mt[:, y ^ m] for y in range(4))
                al = [a1 / a0, a2 / a0, a3 * a0 / (a1 * a2)]
                cnt = nonconst(a0) + sum(nonconst(x) for x in al) + any(not nonconst(x) and not np.isclose(x[0], 1) for x in al)
                best = cnt if best is None else min(best, cnt)
        else:   # one SNAP per control value
            cnt = nonconst(Mt[:, 0]) + sum(nonconst(Mt[:, y] / Mt[:, 0]) for y in range(1, Mt.shape[1]))
            cnt += any(not nonconst(Mt[:, y] / Mt[:, 0]) and not np.isclose(Mt[0, y] / Mt[0, 0], 1) for y in range(1, Mt.shape[1]))
            best = cnt if best is None else min(best, cnt)
    return best


PHASE = defaultdict(lambda: 2 * np.pi * RNG.random())   # one global phase per compiled circuit (inverse: -phase)


def run(steps, regs, dims, fix_after=()):
    """Multiply out the decomposition twice: with the needed unitaries (Q) and with the compiled ones carrying a
    random global phase (P).  After each step listed in fix_after, insert the exact diagonal that restores Q.
    Returns Q, P_fixed, copies Counter, exact layers, per-fix layers."""
    N = int(np.prod(dims)); Q = sp.identity(N, complex, format="csr"); P = Q.copy()
    Qs, Ps = Q.copy(), P.copy(); copies = Counter(); exact = 0; fixes = []
    for k, st in enumerate(steps):
        opQ = step_op(st, regs, dims, st.W)
        if st.exact:
            assert np.allclose(st.W, np.diag(np.diag(st.W))), st.label
            exact += 1; opP = opQ                    # one (possibly value-controlled) SNAP
        else:
            copies[st.piece] += 1
            opP = step_op(st, regs, dims, np.exp(1j * st.power * PHASE[st.piece]) * st.compiled)
        Qs, Ps = opQ @ Qs, opP @ Ps
        if k in fix_after or k == len(steps) - 1:
            R = (Qs @ Ps.conj().T).tocsr(); dR = R.diagonal()
            assert abs(R - sp.diags(dR)).max() < 1e-9, f"phase error after {st.label} is not diagonal"
            L = diag_layers(dR, regs, dims); fixes.append(L); exact += L
            Q, P = Qs @ Q, sp.diags(dR) @ Ps @ P
            Qs = sp.identity(N, complex, format="csr"); Ps = Qs.copy()
    assert abs(abs((Q.conj().T @ P).diagonal().sum()) - N) < 1e-8 * N
    return Q, P, copies, exact, fixes


def ideal(steps, regs, dims):
    """Product of the needed unitaries only (no compiled phases): used to test the paper's figures."""
    Q = sp.identity(int(np.prod(dims)), complex, format="csr")
    for st in steps:
        Q = step_op(st, regs, dims, st.W) @ Q
    return Q


# group tables
MUL = np.array([[index(X @ Y) for Y in ELEMS] for X in ELEMS])
INV = np.array([index(np.linalg.inv(X)) for X in ELEMS])
RETR = np.array([np.trace(X).real for X in ELEMS])


def perm_op(f, N):
    return sp.csr_matrix((np.ones(N), ([f(x) for x in range(N)], range(N))), shape=(N, N), dtype=complex)


def same(A, B):
    return abs(A - B).max() < 1e-9


REPORT = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); REPORT.append(s)


# =====================================================================================================
#  4. Primitives: decompositions and checks
# =====================================================================================================
say("=" * 100); say("1. Pieces: archive/recompiled target vs the unitary the decomposition needs"); say("=" * 100)
for p in PIECES:
    desc, rel = DATA_INFO[p]
    say(f"  {p:7s} N={PIECES[p].shape[0]:2d}  target: {rel:40s} data: {desc}")
    say(f"          depths/F: " + ", ".join(f"{n}:{Fv:.5f}" for n, Fv in DATA[p]))
STATUS = {p: ("final" if DATA_INFO[p][1].startswith(("equal", "inverse")) else "PROVISIONAL") for p in PIECES}

# --- paper formula checks
say(); say("=" * 100); say("2. Group formulas in the text"); say("=" * 100)
digits = lambda a: (a // 9, (a // 3) % 3, a % 3)
el = lambda p, q, r: w ** (p % 3) * mp(C, q % 3) @ mp(E, r % 3)
chk = {
    "h^-1 = w^{2p+qr} C^{2q} E^{2r}   (Sec. IV.B, Fig. 9 caption)": lambda p, q, r: el(2 * p + q * r, 2 * q, 2 * r),
    "h^-1 = w^{-p-qr} C^{-q} E^{-r}   (Eqs. after Fig. 7)": lambda p, q, r: el(-p - q * r, -q, -r),
    "h^-1 via circ_uinv_d27 D020,D200,PT,D002 -> (2p+2qr,2q,2r)": lambda p, q, r: el(2 * p + 2 * q * r, 2 * q, 2 * r),
}
for k, f in chk.items():
    say(f"  {k:66s} {all(np.allclose(f(*digits(a)), np.linalg.inv(D27[a])) for a in range(27))}")
for k, f, ref in (("V h V^-1 = w^{p+2qr} C^{2r} E^q  (= circ_uconj)", lambda p, q, r: el(p + 2 * q * r, 2 * r, q), lambda h: V @ h @ Vi),
                  ("V^-1 h V = w^{p+2qr} C^r E^{2q} (= circ_uconj_inv)", lambda p, q, r: el(p + 2 * q * r, r, 2 * q), lambda h: Vi @ h @ V)):
    say(f"  {k:66s} {all(np.allclose(f(*digits(a)), ref(D27[a])) for a in range(27))}")
hh = lambda f: all(np.allclose(f(*digits(a), *digits(b)), D27[a] @ D27[b]) for a in range(27) for b in range(27))
say(f"  {'h h_prime = w^{p+p_prime+r q_prime} ... (correct form)':66s} {hh(lambda p,q,r,P,Q,R: el(p+P+r*Q, q+Q, r+R))}")
say(f"  {'h h_prime = w^{p+p_prime+r_prime q} ... (Sec. V text, Fig. 13 caption)':66s} {hh(lambda p,q,r,P,Q,R: el(p+P+R*q, q+Q, r+R))}")

PRIM = {}   # name -> dict(copies, exact)

# --- U_-1
say(); say("=" * 100); say("3. U_-1 |g> = |g^-1>  on (a,b)"); say("=" * 100)
regs, dims = ["a", "b"], [27, 4]
U_inv = perm_op(lambda x: INV[x], 108)
steps = [Step("INV27", "a"),
         Step("UCONJ", "a", {"b.b0": 1}, power=-1), Step("UCONJ", "a", {"b.b1": 1}, power=-1), Step("UCONJ", "a", {"b.b1": 1}, power=-1),
         Step("INV4", "b")]
Q, P, cp, ex, fx = run(steps, regs, dims, fix_after=(3,))
say(f"  decomposition: U^-1_27(a); U_conj^-1(a | b0=1); U_conj^-2 = 2 x U_conj^-1 (a | b1=1); [phase fix]; U^-1_4(b)")
say(f"  equals U_-1 exactly: {same(Q, U_inv)}   with compiled phases + fixes: {same(P, U_inv)}")
say(f"  copies: {dict(cp)}   exact SNAP layers: {ex} (phase fixes {fx})")
PRIM_ALT = {"U_-1 (3 x U_conj ctrl on b0, b1)": dict(copies=cp, exact=ex)}
steps = [Step("INV27", "a"), Step("CUCONJ", "a", W=CUCONJ_BLOCKS, power=-1, jctrl="b"), Step("INV4", "b")]
Q, P, cp, ex, fx = run(steps, regs, dims)
say(f"  joint form (paper Fig. circ_inverse_full): U^-1_27(a); C U_conj^-1 = sum_b |b><b| (x) U_conj^-b (one joint circuit,"
    f" inverted); U^-1_4(b)")
say(f"  equals U_-1 exactly: {same(Q, U_inv)}   with compiled phases + fixes: {same(P, U_inv)}")
say(f"  copies: {dict(cp)}   exact SNAP layers: {ex} (phase fixes {fx})   <- used for Table I")
PRIM["U_-1"] = dict(copies=cp, exact=ex)
# the paper's Fig. (circ_inverse_full): U^-1_27; U_conj^b controlled by b; U^-1_4
for conv, piece_pow in (("U_conj = V h V^-1 (paper)", 1), ("U_conj = V^-1 h V (archive 'coniugata')", -1)):
    st = [Step("INV27", "a")] + [Step("UCONJ", "a", {"b": s}, power=piece_pow) for s in (1, 2, 2, 3, 3, 3)] + [Step("INV4", "b")]
    Qp = ideal(st, regs, dims)
    say(f"  paper figure, U_conj^b with {conv:42s}: equals U_-1: {same(Qp, U_inv)}")
say(f"  -> with g = h V^s, g^-1 = U_conj^-s(h^-1) V^-s.  The figure needs U_conj^-b (or the archive's V^-1 h V convention).")
say(f"     Single-level controls (b = 1, 2, 3 separately) would need 4 conjugation copies instead of 3.")

# --- U_x
say(); say("=" * 100); say("4. U_x |g>|g'> = |g>|g g'>  on (a,b,a',b')  [11664 states]"); say("=" * 100)
regs, dims = ["a", "b", "a2", "b2"], [27, 4, 27, 4]
U_mul = perm_op(lambda x: (lambda g, h: g * 108 + MUL[g, h])(x // 108, x % 108), 108 * 108)
steps = [Step("UCONJ", "a2", {"b.b0": 1}), Step("UCONJ", "a2", {"b.b1": 1}), Step("UCONJ", "a2", {"b.b1": 1}),
         Step("MR", "a2", {"a.r": 1}), Step("MR", "a2", {"a.r": 2}, power=-1),
         Step("MQ", "a2", {"a.q": 1}), Step("MQ", "a2", {"a.q": 2}, power=-1),
         Step("MP", "a2", {"a.p": 1}), Step("MP", "a2", {"a.p": 2}, power=-1),
         Step("X4", "b2", {"b.b0": 1}), Step("X4SQ", "b2", {"b.b1": 1})]
Q, P, cp, ex, fx = run(steps, regs, dims)
PRIM_ALT["U_x (3 x U_conj ctrl on b0, b1)"] = dict(copies=cp, exact=ex)
say("  g g' = h V^s h' V^s' = [h . U_conj^s(h')] V^{s+s'}:")
say("  U_conj(a'|b0=1); U_conj^2 = 2 x U_conj (a'|b1=1); M_r(a'|r=1), M_r^-1(a'|r=2); M_q, M_q^-1 (q=1,2);")
say("  M_p, M_p^-1 (p=1,2); X_4(b'|b0=1); X_4^2(b'|b1=1); [phase fix on a and b]   (M_r must act before M_q)")
say(f"  equals U_x exactly: {same(Q, U_mul)}   with compiled phases + fixes: {same(P, U_mul)}")
say(f"  copies: {dict(cp)}   exact SNAP layers: {ex}")
mul_steps = steps
jsteps = [Step("CUCONJ", "a2", W=CUCONJ_BLOCKS, jctrl="b")] + steps[3:]
Q, P, cp, ex, fx = run(jsteps, regs, dims)
say(f"  joint form: C U_conj (a' | value of b, one joint circuit) instead of the 3 controlled copies: equals U_x: "
    f"{same(Q, U_mul)}   with compiled phases + fixes: {same(P, U_mul)}")
say(f"  copies: {dict(cp)}   exact SNAP layers: {ex}   <- used for Table I")
PRIM["U_x"] = dict(copies=cp, exact=ex)
# order check and the paper's figure
bad = [mul_steps[i] for i in (0, 1, 2, 5, 6, 3, 4, 7, 8, 9, 10)]
say(f"  same pieces with M_q before M_r: equals U_x: {same(ideal(bad, regs, dims), U_mul)}")
fig = [Step("UCONJ", "a", None, power=-1), Step("UCONJ", "a", {"b2": 2}, power=-1), Step("UCONJ", "a", {"b2": 3}, power=-1),
       Step("UCONJ", "a", {"b2": 3}, power=-1), Step("UCONJ", "a", {"b2": 0}),
       Step("MR", "a2", {"a.r": 1}), Step("MR", "a2", {"a.r": 2}, power=-1), Step("MQ", "a2", {"a.q": 1}), Step("MQ", "a2", {"a.q": 2}, power=-1),
       Step("MP", "a2", {"a.p": 1}), Step("MP", "a2", {"a.p": 2}, power=-1)] + \
      [Step("X4", "b2", {"b": 1}), Step("X4SQ", "b2", {"b": 2}), Step("X4", "b2", {"b": 3}, power=-1)]
Qf = ideal(fig, regs, dims)
gg = lambda f: perm_op(lambda x: f(x // 108, x % 108), 108 * 108)
say(f"  paper Fig. (circ_mult_full: U_conj^-b' on the CONTROL a, then U_x^27, U_x^4): = U_x: {same(Qf, U_mul)};"
    f" = |g>|g'g>: {same(Qf, gg(lambda g, h: g * 108 + MUL[h, g]))}")
say("  -> it changes the control register a and never restores it; the conjugation must act on the target a'.")
say("  -> the archive piece shift_ba_dc = (01)(23) is XOR on two bits, not addition in Z4: SUM on |b>_4 needs +1 (X_4)")
say(f"     and +2 (cd_ab). X_4 has no archive data; compiled here. relation(ba_dc target, X_4) = "
    f"{relation(archive_target('Calcolo Multiplication gate/multiplication_ququart_shift_ba_dc', 4), PIECES['X4'])}")

# --- U_F
say(); say("=" * 100); say("5. U_F on (a,b): stages of the paper's Figs. (fft_delta27/54/sigma108), corrected as in uf_assembly_check.py"); say("=" * 100)
regs, dims = ["a", "b"], [27, 4]
PHI54 = archive_target("Calcolo_FFT_54/FFT_54_phase", 27)
arch = {k: archive_target(ARCHIVE_FOLDER[k], 27) for k in ("LV", "LVB")}
steps = [Step("FFT_Z3", "a"), Step("T27", "a"), Step("DFT27", "a"),
         Step("PHI27", "a", W=np.diag([w ** (2 * p * q * r) for p, q, r in PQR]), exact=True, label="Phi_D27"),
         Step("T54", "a", {"b.b1": 1}),                                             # fix after step 4
         Step("H54", "b"),
         Step("PHI54", "a", {"b.b1": 1}, W=PHI54, exact=True, label="Phi_D54"),
         Step("LS", "b", W=np.diag([1, 1, 1, 1j]), exact=True, label="Lambda(S)"),
         Step("LU", "a", {"b.b0": 1}),
         Step("LV", "a", {"b.b0": 1}, compiled=arch["LV"] if DATA_INFO["LV"][1].startswith("equal up to") else None),
         Step("LVB", "a", {"b.b0": 1}, compiled=arch["LVB"] if DATA_INFO["LVB"][1].startswith("equal up to") else None),  # fix after 10
         Step("HS", "b"),
         Step("CZ", "b", W=np.diag([1, 1, 1, -1]), exact=True, label="CZ")]
for s in steps:   # PIECES entries for the exact steps (no data needed)
    if s.exact: PIECES.setdefault(s.piece, s.W)
Q, P, cp, ex, fx = run(steps, regs, dims, fix_after=(4, 10))
UF = Q.toarray()
say("  FFT_Z3, T_D27, DFT_D27 (a); Phi_D27 (SNAP a); T_D54 (a | b1=1); [fix]; H on b1; Phi_D54 (SNAP a | b1=1);")
say("  Lambda(S) = diag(1,1,1,i) (SNAP b); Lambda(U), Lambda(V), Lambda(Vbar) (a | b0=1); [fix]; H on b0; CZ (SNAP b)")
say(f"  with compiled phases + fixes = ideal product: {same(P, Q)}   (Lambda(V), Lambda(Vbar) archive targets V, Vbar"
    f" differ from the needed iV, iVbar by a diagonal: absorbed in the fix)")


def components(Ms):
    S = sum(abs(M) for M in Ms) > 1e-8; S = S | S.T
    seen = -np.ones(len(S), int); sizes = []
    for i in range(len(S)):
        if seen[i] >= 0: continue
        st = [i]; seen[i] = len(sizes); n = 1
        while st:
            x = st.pop()
            for y in np.nonzero(S[x])[0]:
                if seen[y] < 0: seen[y] = seen[i]; st.append(y); n += 1
        sizes.append(n)
    return Counter(sizes)


def regular(hs, side):
    out = []
    for h in hs:
        M = np.zeros((108, 108))
        for j in range(108): M[MUL[h, j] if side == "L" else MUL[j, h], j] = 1
        out.append(M)
    return out


GOOD = Counter({1: 4, 3: 24, 4: 8})
cl = components([UF @ M @ UF.conj().T for M in regular(range(108), "L")])
cr = components([UF @ M @ UF.conj().T for M in regular(range(108), "R")])
Gam = [k for k in range(108) if abs(RETR[k] - 1) < 1e-9]
HE = len(Gam) * np.eye(108) - sum(regular(Gam, "L"))
say(f"  U_F block-diagonalizes L_g and R_g for all 108 g into 1x4, 3x24, 4x8: {cl == GOOD and cr == GOOD}")
say(f"  copies: {dict(cp)}   exact SNAP layers: {ex} (stage SNAPs 4, phase fixes {fx})")
say(f"  U_F^dag: the same pieces inverted in reverse order: same copies and depths.")
PRIM["U_F"] = dict(copies=cp, exact=ex)

# --- U_phase
say(); say("=" * 100); say("6. U_phase (paper Sec. VIII) and the kinetic term U_F^dag U_phase U_F"); say("=" * 100)
th = 0.37
phi1 = np.array([18 * th if a == 0 else 0 for a in range(27)]); phi3 = np.array([6 * th if a >= 9 else 0 for a in range(27)])
Sd = lambda ph: np.diag(np.exp(1j * ph))
steps = [Step("SN", "a", {"b": 0}, W=Sd(-phi1), exact=True), Step("SN", "a", {"b": 1}, W=Sd(phi1), exact=True),
         Step("SN", "a", {"b": 2}, W=Sd(phi3), exact=True), Step("SN", "a", {"b": 3}, W=Sd(-phi3), exact=True)]
PIECES["SN"] = np.eye(27)
Qph, _, _, exph, _ = run(steps, regs, dims)
target = np.exp(-18j * th) * expm(1j * th * HE)
say(f"  4 SNAPs on a controlled by b = 0..3 (paper's form):  U_F^dag U_phase U_F = e^(-18 i th) e^(+i th H_E): "
    f"{np.allclose(UF.conj().T @ Qph.toarray() @ UF, target)}   exact layers: {exph}")
# Counted as ONE joint SNAP on (a, b): the four b-controlled SNAPs above are all diagonal on |a>|b>, so together they are a
# single joint SNAP sum_{a,b} e^{i th_ab}|a><a| x |b><b| (Eq. joint_snap), the same counting as the joint C U_conj circuits.
say(f"  counted as 1 joint-SNAP layer (4 if only value-controlled single-cavity SNAPs are available)")
PRIM["U_phase"] = dict(copies=Counter(), exact=1)

# --- U_Tr
say(); say("=" * 100); say("7. U_Tr(th)|g> = e^{i th Re Tr g}|g>: four SNAPs on |a> controlled by b = 0..3 (exact, no ancilla)"); say("=" * 100)
regs, dims = ["a", "b"], [27, 4]
steps = [Step("SN", "a", {"b": s_}, W=Sd(th * RETR[s_::4]), exact=True) for s_ in range(4)]
Qtr, _, cp, ex, _ = run(steps, regs, dims)
say(f"  = diag(e^(i th Re Tr g)) on all 108 g: {np.allclose(Qtr.toarray(), np.diag(np.exp(1j * th * RETR)))}"
    f"   compiled copies: {dict(cp)}   exact layers: {ex}   (the X_7 ancilla scheme and its pieces are no longer used)")
# One joint SNAP on (a, b), as for U_phase (diagonal on |a>|b>).
say(f"  counted as 1 joint-SNAP layer (4 if only value-controlled single-cavity SNAPs are available)")
PRIM["U_Tr"] = dict(copies=cp, exact=1)

# --- Lamm:2019bik plaquette circuit
say(); say("=" * 100); say("8. Lamm:2019bik Fig. 1 plaquette circuit, on Sigma(36x3) (random 20000 link configurations)"); say("=" * 100)
cnt = Counter()


def Uinv(R, i): cnt["U_-1"] += 1; R[i] = INV[R[i]]
def Ux(R, c, t): cnt["U_x"] += 1; R[t] = MUL[R[c], R[t]]


ok = True
for _ in range(20000):
    U12, U13, U24, U34 = RNG.integers(0, 108, 4); R = [U12, U13, U24, U34]; cnt.clear()
    Uinv(R, 1); Uinv(R, 3); Ux(R, 2, 0); Ux(R, 3, 0); Ux(R, 1, 0)
    tr = RETR[R[0]]; cnt["U_Tr"] += 1
    Uinv(R, 1); Uinv(R, 2); Uinv(R, 3); Ux(R, 1, 0); Ux(R, 3, 0); Ux(R, 2, 0); Uinv(R, 2)
    exp_tr = RETR[MUL[INV[U13], MUL[INV[U34], MUL[U24, U12]]]]
    ok &= R == [U12, U13, U24, U34] and abs(tr - exp_tr) < 1e-12
say(f"  registers restored and phase = Re Tr(U13^-1 U34^-1 U24 U12): {ok};  primitives per plaquette: {dict(cnt)}")
say("  kinetic term (Eq. 12): U_F U_phase U_F^dag on every link.")

# =====================================================================================================
#  5. Costs
# =====================================================================================================
def dp_items(items, eps):
    """items: list of option lists [(n, inf)], one per copy.  min sum n s.t. sum inf <= eps.  Exact DP over the integer
    total depth (as review/adversarial/table1/budget_dp.py): best[t] = min sum inf over choices with sum n = t."""
    maxn = sum(max(n for n, _ in opts) for opts in items)
    best = np.full(maxn + 1, np.inf); best[0] = 0.0; back = []
    for opts in items:
        new = np.full(maxn + 1, np.inf); arg = np.full(maxn + 1, -1)
        for j, (n, e) in enumerate(opts):
            cand = np.full(maxn + 1, np.inf); cand[n:] = best[:maxn + 1 - n] + e
            m = cand < new; new[m] = cand[m]; arg[m] = j
        back.append(arg); best = new
    ok = np.nonzero(best <= eps)[0]
    if not len(ok): return None, None, None
    t = tot = int(ok[0]); picks = []
    for opts, arg in zip(reversed(items), reversed(back)):
        j = int(arg[t]); picks.append(j); t -= opts[j][0]
    assert t == 0
    picks = picks[::-1]
    return tot, picks, sum(items[i][j][1] for i, j in enumerate(picks))


def options(piece):
    return [(n, 1 - Fv) for n, Fv in DATA[piece]]


def cost(copies_exact, eps):
    """copies_exact: list of (Counter copies, exact layers, multiplicity)."""
    items, names, exact = [], [], 0
    for cp, ex, mult in copies_exact:
        exact += ex * mult
        for p, k in cp.items():
            for _ in range(k * mult):
                if not DATA[p]: return None, "no data for " + p
                items.append(options(p)); names.append(p)
    tot, picks, used = dp_items(items, eps)
    if tot is None: return None, "infeasible"
    ch = Counter((names[i], items[i][j][0]) for i, j in enumerate(picks))
    return tot + exact, dict(total=tot + exact, compiled=tot, exact=exact, infid=used, choice=ch)


say(); say("=" * 100); say("9. Table I: min layers with sum_i (1 - F_i) <= eps over all compiled copies of the primitive"); say("=" * 100)
say("  primitive                          copies per primitive" )
for nm, d in PRIM.items():
    say(f"  {nm:34s} {dict(d['copies'])} + {d['exact']} exact SNAP layers")
say()
say(f"  {'primitive':34s} " + "  ".join(f"eps={e:<8g}" for e in EPS) + "   provisional pieces")
TABLE = {}
for nm, d in PRIM.items():
    row = []
    for e in EPS:
        tot, info = cost([(d["copies"], d["exact"], 1)], e)
        row.append(tot if tot is not None else info); TABLE[(nm, e)] = info
    prov = sorted({p for p in d["copies"] if STATUS.get(p) != "final"})
    say(f"  {nm:34s} " + "  ".join(f"{str(x):12s}" for x in row) + "   " + (", ".join(prov) or "-"))
say("  paper Table I (current main.tex): U_-1 88/104/145, U_x 154/473/702, U_F 221/267/313, U_Tr 4/4/4")
for nm, d in PRIM_ALT.items():
    say(f"  {nm:34s} " + "  ".join(f"{str(cost([(d['copies'], d['exact'], 1)], e)[0]):12s}" for e in EPS) + "   (alternative, not used)")
for e in EPS:
  say(f"  choices at eps = {e:g}:")
  for nm in PRIM:
    info = TABLE[(nm, e)]
    if isinstance(info, dict) and info["choice"]:
        say(f"    {nm:34s} " + ", ".join(f"{k}x{p}@{n}" for (p, n), k in sorted(info["choice"].items())) + f"  sum(1-F)={info['infid']:.4f}")

# ---- Trotter step
say(); say("=" * 100); say("10. One Trotter step (Lamm:2019bik): per link U_F + U_phase + U_F^dag; per plaquette 6 U_-1 + 6 U_x + 1 U_Tr"); say("=" * 100)
P1 = lambda s: [(PRIM["U_-1"]["copies"], PRIM["U_-1"]["exact"], 6 * s), (PRIM["U_x"]["copies"], PRIM["U_x"]["exact"], 6 * s),
                (PRIM["U_Tr"]["copies"], PRIM["U_Tr"]["exact"], s)]
LINK = lambda n: [(PRIM["U_F"]["copies"], PRIM["U_F"]["exact"], 2 * n), (PRIM["U_phase"]["copies"], PRIM["U_phase"]["exact"], n)]
STEP_TOTAL = {}
for label, links, plaq in (("one plaquette, 4 links (8 U_F, 4 U_phase)", 4, 1), ("2+1D periodic lattice, per site (2 links, 1 plaquette)", 2, 1)):
    for e in EPS:
        tot, info = cost(P1(plaq) + LINK(links), e)
        STEP_TOTAL[(links, e)] = tot
        say(f"  {label:55s} budget {e:<6g}: {tot} layers"
            + (f"  (compiled {info['compiled']} + exact {info['exact']}, sum(1-F) = {info['infid']:.4f})" if tot else f" {info}"))
        if links == 4 and tot:
            say("     choice: " + ", ".join(f"{k}x{p}@{n}" for (p, n), k in sorted(info["choice"].items())))
        if not tot:   # infeasible: the floor sum_i min_n (1 - F_i) and the pieces that set it
            cp = Counter()
            for c, _, m in P1(plaq) + LINK(links):
                for p, k in c.items(): cp[p] += k * m
            fl = sorted(((k * min(x for _, x in options(p)), p, k) for p, k in cp.items()), reverse=True)
            say(f"     floor sum_i min(1-F_i) = {sum(x for x, _, _ in fl):.2e} > {e:g}; largest: "
                + ", ".join(f"{k}x{p} (best 1-F {x / k:.1e})" for x, p, k in fl[:6]))
spec = [(PRIM["U_-1"]["copies"], PRIM["U_-1"]["exact"], 6), (PRIM["U_x"]["copies"], PRIM["U_x"]["exact"], 12),
        (PRIM["U_F"]["copies"], PRIM["U_F"]["exact"], 2), (PRIM["U_Tr"]["copies"], PRIM["U_Tr"]["exact"], 1)]
tot, info = cost(spec, 0.1)
say(f"  coauthor's counts {{U_-1 6, U_x 12, U_F 2, U_Tr 1}} with these decompositions, budget 0.1: {tot}")
say("  paper: 15063;  coauthor notebook's own choice: 14583 (analysis/table1_from_minimization.py)")
for label, spec in (("per link   (U_F + U_phase + U_F^dag)", LINK(1)), ("per plaquette (6 U_-1 + 6 U_x + U_Tr)", P1(1))):
    say(f"  {label:42s} " + "  ".join(f"eps={e:g}: {cost(spec, e)[0]}" for e in EPS))

say(); say("provisional pieces (target not yet the needed unitary): " + ", ".join(p for p in DATA if STATUS[p] != "final"))
(HERE / "derive_costs.out").write_text("\n".join(REPORT) + "\n")

# =====================================================================================================
#  6. The coauthor's numbers (minimizzazione.ipynb arrays, parsed as data; the notebook is never executed)
# =====================================================================================================
import re  # noqa: E402
say(); say("=" * 100); say("11. Reproducing the paper's Table I and 15063 from the coauthor's own data"); say("=" * 100)
nb = json.load(open(DENIS / "minimizzazione.ipynb"))
src = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
arr = lambda nm: np.array([float(x) for x in re.search(rf"\b{nm}\s*=\s*np\.array\(\[([^\]]*)\]", src).group(1).replace("\n", " ").split(",") if x.strip()])
NBP = {i: (arr(f"a{i}").astype(int), 1 - arr(f"b{i}f")) for i in range(1, 20)}
first = lambda i, e: min(n for n, x in zip(*NBP[i]) if x <= e)
row = lambda ids, cps: [sum(c * first(i, e) for i, c in zip(ids, cps)) for e in EPS]
say(f"  rule used below: each piece at its smallest depth with 1-F <= eps on its own (no shared budget)")
say(f"  U_-1  pieces (U_conj, U^-1_27, U^-1_4) x (1,1,1): {row([1, 2, 3], [1, 1, 1])}   paper 88/104/145")
say(f"        = the commented-out rows (60,70,90)+(25,30,50)+(3,4,5) = 88/104/145; but U_conj at 60 layers has 1-F = 0.143 > 0.1")
say(f"  U_x   pieces (ctrl p,q,r, cd_ab, ba_dc, U_conj^-1) x (1,1,1,2,2,4): {row([4, 5, 6, 17, 18, 19], [1, 1, 1, 2, 2, 4])}"
    f"   paper 154/473/702 (0.01 entry is 2 lower: one shift piece taken at a depth with 1-F > 0.01)")
Ls = [first(16, e) for e in EPS]
X7ROWS = [(int(r["n_layers"]), float(r["F_recomputed"])) for r in DENIS_ROWS if r["status"] == "ok" and r["folder"].startswith("trace_gate/")
          and "/" not in r["folder"][len("trace_gate/"):]]      # the coauthor's X_7 archive circuits (old trace scheme)
csvL = [min(n for n, Fv in X7ROWS if 1 - Fv <= e) for e in EPS]
say(f"  U_Tr  X_7 depths: notebook arrays {Ls} (no 5, 6), plotted/archive data {csvL};  36 L + 1 = {[36 * L + 1 for L in csvL]}  paper 145/217/289")
say(f"        i.e. 36 X_7 in total, not 72 compute + 72 uncompute; and each value-controlled X_7^k counted as one X_7")
say(f"  U_F   no copy vector with plausible counts reproduces 221/267/313 (exhaustive search, copies 0..3 per stage);"
    f" the row equals 129 + 23 L with the same L = {csvL} as the trace row")
W = [24, 6, 6, 12, 12, 12, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 24, 24, 72]
IDX = [1, 2, 2, 2, 1, 2, 2, 1, 2, 1, 2, 2, 1, 0, 2, 1, 2, 2, 2]     # the notebook's printed choice (cell 30)
kept = {i: [(n, x) for n, x in zip(*NBP[i]) if x < 0.1] for i in range(1, 20)}
ch = [kept[i][k] for i, k in zip(range(1, 20), IDX)]
tot = sum(w_ * n for w_, (n, _) in zip(W, ch)); inf = sum(w_ * x for w_, (_, x) in zip(W, ch))
say(f"  15063: the notebook's printed choice gives sum w n = {tot}, sum w (1-F) = {inf:.8f}.  15063 is not a reachable total")
reach = {0}
for i, w_ in zip(range(1, 20), W):
    reach = {t + w_ * n for t in reach for n, _ in kept[i]}
say(f"        of these weights and depths at all: {15063 in reach}")
T2 = [1, 2, 24, 9, 18, 18, 36]                                   # old Table II class sizes, c = 0..6
RAW_T2 = sum(n * ((c - 6) % 7) for c, n in enumerate(T2))
for wt, why in ((144, "72 + 72 controlled X_7 (text)"), (2 * RAW_T2, "the same, counted as single +1 shifts (Table II labels)")):
    say(f"  trace weight {wt:3d} ({why}): the notebook's chosen set has sum w (1-F) = {inf + (wt - 1) * ch[15][1]:.4f} > 0.1")
(HERE / "derive_costs.out").write_text("\n".join(REPORT) + "\n")

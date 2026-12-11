"""Build plots/data/inverse_generalized.csv and plots/data/multiplication.csv from stored circuits of the correct targets.

Run from s108_qudits:   OMP_NUM_THREADS=1 python3 -I plots/data/build_inv_mult_csvs.py        (numpy + scipy, ~2 min)
Then:                   python3 plots/fig_inverse_generalized.py; python3 plots/fig_multiplication.py

Same rules as build_fft_csvs.py:
  * every stored circuit is rebuilt from its JSON gate list with the fast evaluator of fast_circuit.py (same as derive_costs.py; checked against Denis's SnapGate / DisplacementGate / circuit_matrix)
    (recompile_fft/sd_compiler.py), at its stored physical dimension N_phys = N + 8 and at 120 levels (same gates, SNAP
    phases 0 above N_phys);
  * F = (|sum_b Tr(T_b^dag V_b[:N,:N])| / (N n_b))^2 against a target built HERE from the group matrices of analysis/s108.py
    (n_b = 1 except the joint b-controlled conjugation, n_b = 4: F over all 108 states); each target is cross-checked
    against the stored targets (recompile_joint, recompile, archive) in section 1;
  * the plotted F is F at 120 levels (the physical cavity; 120 agrees with 200 levels to 1e-6,
    review/adversarial/table1/VERDICT.md).  F at N_phys is kept in the F_stored column only as a diagnostic, and there is
    no truncation-gap rule (a circuit that exploits the N_phys truncation simply scores low at 120);
  * a circuit is kept only if N_phys = N + 8, its depth (number of displacements) equals its n_layers, and F120 >= 0.01
    (lower = a failed run);
  * an inverted circuit (gate order reversed, SNAP phases and displacement amplitudes negated) is a circuit for the inverse
    target with the same F; it is used where a source compiled the inverse of the piece we need;
  * per depth the best F120 over all sources wins (recompile_joint/circuits/ already holds the best-F120 candidate per
    (piece, L) over all its restarts, polishes and N = 48 runs, recompile_joint/export.py); the winning source is written in the `source` column.

Board decisions applied (cards CJ-01, IN-01 -> PL-01):
  CJ-01  the paper's U_conj(h) = V h V^-1 stays.  The U_conj series = best circuits for V h V^-1; the U_conj^-1 series of the
         multiplication figure = the same circuits inverted, scored against V^-1 h V (identical F, recomputed).
  IN-01  the U^-1_{d=27} series = circuits of the true h -> h^-1.  Denis's archive "Calcolo inversa" target is
         (p,q,r) -> (p+1,r,q) (section 1), so its circuits are only scored (section 3), never plotted.
  New    C U_conj = sum_b |b><b| (x) U_conj^b, one joint circuit with b-dependent SNAPs (recompile_joint/circuits/cuconj).
"""
import csv, datetime, glob, json, pathlib, sys, warnings
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fast_circuit import propagate  # noqa: E402   (fast evaluator, same numbers as sd_compiler.circuit_matrix)

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "plots" / "data"
DENIS = ROOT / "denis_data" / "Data and codes"
RJ = ROOT / "recompile_joint" / "circuits"
sys.path.insert(0, str(ROOT / "recompile_fft"))
sys.path.insert(0, str(ROOT / "analysis"))
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from sd_compiler import SnapGate, DisplacementGate, circuit_matrix  # noqa: E402
import s108  # noqa: E402

FMIN = 0.01        # failed runs (e.g. archive 'controlled by p/15', F ~ 1e-15) are not compilations
NBIG = 120
EPS = (0.1, 0.01, 0.001)
mp = np.linalg.matrix_power

# ---------------------------------------------------------------- targets from the group matrices (g = w^p C^q E^r V^s)
assert all(s108.check_relations().values())
H = [s108.element(a, 0) for a in range(27)]
VS = [s108.element(0, b) for b in range(4)]


def lab_a(M):
    a, b = s108.LABELS[s108.index(M)]; assert b == 0; return a


def lab_b(M):
    a, b = s108.LABELS[s108.index(M)]; assert a == 0; return b


def P(sig):
    n = len(sig); M = np.zeros((n, n), complex)
    for i, j in enumerate(sig): M[j, i] = 1
    return M


Vm, Vi = s108.V, np.linalg.inv(s108.V)
sig = {
    "uconj": [lab_a(Vm @ h @ Vi) for h in H],                  # U_conj(h) = V h V^-1 (paper)
    "uconj_inv": [lab_a(Vi @ h @ Vm) for h in H],              # U_conj^-1(h) = V^-1 h V
    "inv27": [lab_a(np.linalg.inv(h)) for h in H],             # h -> h^-1
    "MP": [lab_a(s108.w * h) for h in H],                      # U_x pieces: left multiplication by w, C, E
    "MQ": [lab_a(s108.C @ h) for h in H],
    "MR": [lab_a(s108.E @ h) for h in H],
    "inv4": [lab_b(np.linalg.inv(v)) for v in VS],             # V^s -> V^-s on |b>_4
    "X4": [lab_b(Vm @ v) for v in VS],                         # b -> b+1
    "X4SQ": [lab_b(Vm @ Vm @ v) for v in VS],                  # b -> b+2
}
L27 = lambda p, q, r: 9 * (p % 3) + 3 * (q % 3) + r % 3
PQR = [(a // 9, (a // 3) % 3, a % 3) for a in range(27)]
assert sig["uconj"] == [L27(p + 2 * q * r, 2 * r, q) for p, q, r in PQR]       # paper: V h V^-1 = w^{p+2qr} C^{2r} E^q
assert sig["inv27"] == [L27(2 * p + q * r, 2 * q, 2 * r) for p, q, r in PQR]   # h^-1 = w^{2p+qr} C^{2q} E^{2r}
assert sig["MP"] == [L27(p + 1, q, r) for p, q, r in PQR] and sig["MQ"] == [L27(p, q + 1, r) for p, q, r in PQR]
assert sig["MR"] == [L27(p + q, q, r + 1) for p, q, r in PQR]
assert sig["inv4"] == [0, 3, 2, 1] and sig["X4"] == [1, 2, 3, 0] and sig["X4SQ"] == [2, 3, 0, 1]
TARGETS = {k: [P(s)] for k, s in sig.items()}
TARGETS["cuconj"] = [mp(P(sig["uconj"]), b) for b in range(4)]                    # sum_b |b><b| (x) U_conj^b
assert np.allclose(TARGETS["uconj_inv"][0], TARGETS["uconj"][0].T)

# ---------------------------------------------------------------- circuits
def load_mat(f):
    t = json.load(open(f)); return np.array(t["real"]) + 1j * np.array(t["imag"])


def overlap(A, B):
    return (abs(np.trace(A.conj().T @ B)) / A.shape[0]) ** 2


def amp(g):
    a = g["amplitude"]; return complex(a["re"], a["im"]) if isinstance(a, dict) else complex(a[0], a[1])


def gdim(g):
    return len(g["phases"]) if g["type"] == "snap" else g.get("dim")


def gates_at(gl, dim):
    out = []
    for g in gl:
        if g["type"] == "snap":
            ph = np.zeros(dim); ph[:len(g["phases"])] = g["phases"]; out.append(SnapGate(ph))
        else:
            out.append(DisplacementGate(amp(g), dim))
    return out


def invert(gl):
    """Gate list of the inverse circuit: reversed order, S(theta)^-1 = S(-theta), D(alpha)^-1 = D(-alpha)."""
    out = []
    for g in reversed(gl):
        g = dict(g)
        if g["type"] == "snap": g["phases"] = [-x for x in g["phases"]]
        else: a = -amp(g); g["amplitude"] = {"re": a.real, "im": a.imag}
        out.append(g)
    return out


def score(blocks, T):
    """(F at N_phys, F at 120, leakage at N_phys, N_phys, number of displacements) for b-circuits `blocks` vs T_b list."""
    N = T[0].shape[0]
    dims = {gdim(g) for gl in blocks for g in gl} - {None}
    assert len(dims) == 1, dims
    nphys = dims.pop()
    nD = {sum(g["type"] != "snap" for g in gl) for gl in blocks}; assert len(nD) == 1
    res = []
    for dim in (nphys, NBIG):
        tr, leak = 0, 0
        for gl, Tb in zip(blocks, T):
            U = propagate(gl, dim, N)       # fast evaluator (fast_circuit.py), logical columns only
            tr += np.trace(Tb.conj().T @ U[:N, :N]); leak += np.linalg.norm(U[N:, :N]) ** 2
        res.append(((abs(tr) / (N * len(T))) ** 2, float(leak / len(T))))
    return res[0][0], res[1][0], res[0][1], nphys, nD.pop()


def say(*a):
    print(*a, flush=True)


# ---------------------------------------------------------------- sources
ARCH_INV = "Calcolo_inversa"
ARCH_MUL = "Calcolo Multiplication gate"
# archive folders of the multiplication pieces hold failed runs and copies (e.g. 'controlled by p/18', F ~ 1e-15), so they
# are used, as in build_fft_csvs.py, only at the depths Denis plotted; the ququart pieces are kept at the plotted depths.
ARCH_DEPTHS = {"MP": [15, 20, 30, 40, 50, 60], "MQ": [5, 6, 10, 15, 20], "MR": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
               "inv4": [3, 4, 5, 6, 7], "X4SQ": [4, 5, 6], "X4": [2, 3, 4, 5, 6, 7, 8]}
SOURCES = {  # piece -> [(label, glob relative to ROOT, invert?, depth filter key or None)]
    "uconj": [("recompile_joint", "recompile_joint/circuits/uconj/L*.json", False, None),
              ("recompile (Denis's compiler)", "recompile/conj_a/*/circuit_su27.json", False, None),
              ("recompile (Denis's compiler), inverted", "recompile/conj_inv_a/*/circuit_su27.json", True, None),
              ("Denis archive, inverted", f"denis_data/Data and codes/{ARCH_INV}/Calcolo coniugata/**/circuit_*.json", True, None),
              ("Denis archive", f"denis_data/Data and codes/{ARCH_INV}/calcolo inversa della coniugata/**/circuit_*.json", False, None)],
    "inv27": [("recompile_joint", "recompile_joint/circuits/inv27/L*.json", False, None),
              ("recompile (Denis's compiler)", "recompile/inv_a/*/circuit_su27.json", False, None)],
    "cuconj": [("recompile_joint", "recompile_joint/circuits/cuconj/L*.json", False, None)],
    "inv4": [("Denis archive", f"denis_data/Data and codes/{ARCH_INV}/Calcolo inversa h ququart/**/circuit_*.json", False, "inv4"),
             ("recompile_joint", "recompile_joint/circuits/INV4/L*.json", False, None)],   # round 13, SNAP_D=4
    "MP": [("recompile_joint", "recompile_joint/circuits/MP/L*.json", False, None),
           ("Denis archive", f"denis_data/Data and codes/{ARCH_MUL}/controlled by p/**/circuit_*.json", False, "MP")],
    "MQ": [("recompile_joint", "recompile_joint/circuits/MQ/L*.json", False, None),
           ("Denis archive", f"denis_data/Data and codes/{ARCH_MUL}/controlle by q/**/circuit_*.json", False, "MQ")],
    "MR": [("recompile_joint", "recompile_joint/circuits/MR/L*.json", False, None),
           ("Denis archive", f"denis_data/Data and codes/{ARCH_MUL}/controlled by r/**/circuit_*.json", False, "MR")],
    "X4SQ": [("Denis archive", f"denis_data/Data and codes/{ARCH_MUL}/multiplication_ququart_shift_cd_ab/**/circuit_*.json", False, "X4SQ"),
             ("compile_powers (Denis's compiler)", "analysis/resources/compiled/X4p2_L*.json", False, "X4SQ"),
             ("recompile_joint", "recompile_joint/circuits/X4SQ/L*.json", False, None)],   # round 13 recompile
    "X4": [("compile_powers (Denis's compiler)", "analysis/resources/compiled/X4p1_L*.json", False, "X4"),
           ("recompile_joint", "recompile_joint/circuits/X4/L*.json", False, None)],
}
# Denis's archive inverse folder: scored only (its stored target is not h -> h^-1)
WRONG = {"inv27": f"{ARCH_INV}/Calcolo inversa"}
PLOTS = {
    "inverse_generalized": [
        ("conj_a", "uconj", None, "U_conj = V h V^-1 on |a>_27 (paper definition; card CJ-01)"),
        ("inv_a", "inv27", None, "U^-1_{d=27}: h -> h^-1 on |a>_27 (card IN-01)"),
        ("inv_b", "inv4", None, "U^-1_{d=4}: b -> -b mod 4 on |b>_4"),
        ("cuconj", "cuconj", None, "C U_conj = sum_b |b><b| (x) U_conj^b, one joint circuit with b-dependent SNAPs; F over all 108 states"),
    ],
    "multiplication": [
        ("ctrl_p", "MP", None, "U_x controlled by p: left multiplication by w, (p,q,r) -> (p+1,q,r)"),
        ("ctrl_q", "MQ", None, "U_x controlled by q: left multiplication by C, (p,q,r) -> (p,q+1,r)"),
        ("ctrl_r", "MR", None, "U_x controlled by r: left multiplication by E, (p,q,r) -> (p+q,q,r+1)"),
        ("shift_cd_ab", "X4SQ", None, "X_4^2: b' -> b'+2 mod 4 (archive multiplication_ququart_shift_cd_ab; recompiled with compile_powers.py)"),
        ("shift_p1", "X4", None, "X_4: b' -> b'+1 mod 4 (analysis/resources/compile_powers.py, Denis's compiler)"),
        ("inv_conj", "uconj", "uconj_inv", "U_conj^-1 = V^-1 h V: the U_conj circuits of the inverse figure, inverted and rescored"),
    ],
}

# ---------------------------------------------------------------- 1. target checks
say("1. Targets: ours vs stored targets (F = (|Tr A^dag B|/N)^2; 1 = equal up to a global phase)")


def stored(globpat):
    fs = [pathlib.Path(f) for f in sorted(glob.glob(str(ROOT / globpat), recursive=True)) if ".ipynb_checkpoints" not in f]
    return fs


def check(name, T, files, expect=1.0):
    vals = sorted({round(float(overlap(T, load_mat(f))), 6) for f in files if load_mat(f).shape == T.shape})
    say(f"   {name:10s} vs {len(files):2d} file(s) {str(files[0].relative_to(ROOT))[:80] if files else '-':80s} F = {vals}")
    if expect is not None: assert vals == [expect], (name, vals)
    return vals


check("uconj", TARGETS["uconj"][0], stored("recompile_joint/circuits/uconj/target_uconj.json"))
check("uconj", TARGETS["uconj"][0], stored("recompile/target_conj.json"))
check("uconj_inv", TARGETS["uconj_inv"][0], stored("recompile/target_conj_inv.json"))
check("uconj", TARGETS["uconj"][0], stored(f"denis_data/Data and codes/{ARCH_INV}/calcolo inversa della coniugata/**/target_*.json"))
check("uconj_inv", TARGETS["uconj_inv"][0], stored(f"denis_data/Data and codes/{ARCH_INV}/Calcolo coniugata/**/target_*.json"))
check("inv27", TARGETS["inv27"][0], stored("recompile_joint/circuits/inv27/target_inv27.json"))
check("inv27", TARGETS["inv27"][0], stored("recompile/target_inv.json"))
check("inv27", TARGETS["inv27"][0], stored("recompile/inv_a/*/target_su27.json"))
check("uconj", TARGETS["uconj"][0], stored("recompile/conj_a/*/target_su27.json"))
check("uconj_inv", TARGETS["uconj_inv"][0], stored("recompile/conj_inv_a/*/target_su27.json"))
wr = check("inv27", TARGETS["inv27"][0], stored(f"denis_data/Data and codes/{WRONG['inv27']}/**/target_*.json"), expect=None)
assert max(wr) < 0.1, wr
Tw = load_mat(stored(f"denis_data/Data and codes/{WRONG['inv27']}/**/target_*.json")[0])
assert abs(overlap(P([L27(p + 1, r, q) for p, q, r in PQR]), Tw) - 1) < 1e-12   # (up to the global phase -1)
say("              Denis's 'Calcolo inversa' target is the permutation (p,q,r) -> (p+1,r,q), not h -> h^-1")
T108 = load_mat(RJ / "cuconj" / "target_cuconj.json"); Tb = TARGETS["cuconj"]
mine = np.zeros((108, 108), complex)
for b in range(4):
    for a in range(27):
        for a2 in range(27): mine[4 * a2 + b, 4 * a + b] = Tb[b][a2, a]
f = overlap(mine, T108); say(f"   cuconj     vs recompile_joint/circuits/cuconj/target_cuconj.json (108x108, basis 4a+b) F = {f:.12f}"); assert abs(f - 1) < 1e-12
for k, folder in (("MP", "controlled by p"), ("MQ", "controlle by q"), ("MR", "controlled by r")):
    check(k, TARGETS[k][0], stored(f"recompile_joint/circuits/{k}/target_{k}.json"))
    check(k, TARGETS[k][0], stored(f"denis_data/Data and codes/{ARCH_MUL}/{folder}/**/target_*.json"), expect=None)
check("inv4", TARGETS["inv4"][0], [f for f in stored(f"denis_data/Data and codes/{ARCH_INV}/Calcolo inversa h ququart/**/target_*.json") if load_mat(f).shape == (4, 4)])
check("X4SQ", TARGETS["X4SQ"][0], [f for f in stored(f"denis_data/Data and codes/{ARCH_MUL}/multiplication_ququart_shift_cd_ab/**/target_*.json") if load_mat(f).shape == (4, 4)])

# ---------------------------------------------------------------- 2. candidates
cand, rejected = {}, []


def add(piece, src, path, blocks, L_meta, inv_target=None):
    T = TARGETS[piece]; N = T[0].shape[0]
    F, F120, leak, nphys, nD = score(blocks, T)
    # F = the plotted fidelity = F at 120 levels; F_stored = F at the stored dimension N_phys (diagnostic only)
    row = dict(piece=piece, source=src, file=str(path.relative_to(ROOT)), L=nD, F=F120, F120=F120, F_stored=F, leak=leak, nphys=nphys, blocks=blocks)
    if nphys != N + 8: rejected.append((row, f"N_phys {nphys} != N+8")); return
    if L_meta is not None and L_meta != nD: rejected.append((row, f"n_layers {L_meta} != #displacements {nD}")); return
    if F120 < FMIN: rejected.append((row, f"F120 < {FMIN}: failed run")); return
    cand.setdefault(piece, []).append(row)


for piece, srcs in SOURCES.items():
    N = TARGETS[piece][0].shape[0]
    for label, pat, inv, dkey in srcs:
        for f in stored(pat):
            d = json.load(open(f)); m = d.get("metadata", d)
            if m.get("N", N) != N: continue                     # archive folders also hold circuits of other pieces
            blocks = d.get("gates_b", [d["gates"]])
            if dkey and m.get("n_layers") not in ARCH_DEPTHS[dkey]: continue
            if inv: blocks = [invert(gl) for gl in blocks]
            add(piece, label, f, blocks, m.get("n_layers"))

say("\n2. Rejected circuits")
for row, why in rejected:
    say(f"   {row['piece']:6s} L={row['L']:3d} {row['source']:40s} F={row['F']:.6f} F120={row['F120']:.6f}  {why}  ({row['file']})")
if not rejected: say("   none")

say("\n3. Denis's archive 'Calcolo inversa' circuits (target (p,q,r) -> (p+1,r,q)), F against the TRUE h -> h^-1 (not plotted)")
vals = []
for f in stored(f"denis_data/Data and codes/{WRONG['inv27']}/**/circuit_*.json"):
    d = json.load(open(f)); m = d["metadata"]
    if m.get("N") != 27: continue
    vals.append((m["n_layers"], score([d["gates"]], TARGETS["inv27"])[1]))
vals.sort(); say(f"   max F120 = {max(v[1] for v in vals):.4f} over L = {[v[0] for v in vals]}")

# ---------------------------------------------------------------- 4. best per depth, write CSVs
today = datetime.date.today().isoformat()
summary = []
say("\n4. Selected points")
for plot, series in PLOTS.items():
    lines = [f"# Built by plots/data/build_inv_mult_csvs.py on {today}; do not edit by hand, rerun the script.",
             "# fidelity = F = (|sum_b Tr(T_b^dag V_b[:N,:N])|/(N n_b))^2 of the stored circuit, recomputed from its gate list",
             "#   (plots/data/fast_circuit.py) at 120 Fock levels (physical cavity; SNAP phases 0 above the stored N+8); plots show 1-F.",
             "#   F_stored column = F at the stored dimension N+8 (diagnostic only). n_b = 1 except cuconj (n_b = 4, F over all 108 states).",
             "# Targets rebuilt in the script from analysis/s108.py; U_conj(h) = V h V^-1 as in the paper (card CJ-01), h^-1 true inverse (IN-01).",
             "# source = circuit with the best F at that depth: recompile_joint (multi-restart compiler, card CP-01), recompile (Denis's",
             "#   compiler and settings, correct target), Denis archive (his circuits; target checked equal), 'inverted' = a circuit for the",
             "#   inverse piece with its gate list inverted (same F), compile_powers = analysis/resources/compile_powers.py (Denis's compiler).",
             "#   Archive multiplication and ququart pieces: only at the depths Denis plotted."]
    rows = []
    for key, piece, rescore, desc in series:
        best = {}
        for c in cand.get(piece, []):
            if c["L"] not in best or c["F"] > best[c["L"]]["F"]: best[c["L"]] = c
        pts = [best[L] for L in sorted(best)]
        if rescore:      # inverted circuits against the inverse target: recomputed, must equal F
            new = []
            for c in pts:
                blocks = [invert(gl) for gl in c["blocks"]]
                Fs, F120, *_ = score(blocks, TARGETS[rescore])
                assert abs(F120 - c["F"]) < 1e-10 and abs(Fs - c["F_stored"]) < 1e-10, (key, c["L"], F120, c["F"])
                new.append(dict(c, F=F120, F120=F120, F_stored=Fs, source=c["source"].replace(", inverted", "") if ", inverted" in c["source"] else c["source"] + ", inverted"))
            pts = new
        srcs = sorted({c["source"] for c in pts})
        allsrc = sorted({c["source"] for c in cand.get(piece, [])})
        thr = [next((c["L"] for c in pts if 1 - c["F"] <= e), None) for e in EPS]
        b = min(pts, key=lambda c: 1 - c["F"])
        lines.append(f"# {key}: {desc}. Candidates from {', '.join(allsrc)}; plotted points from {', '.join(srcs)}. "
                     f"First depth with 1-F <= 0.1/0.01/0.001: {'/'.join(str(t) if t else '-' for t in thr)}.")
        summary.append((plot, key, srcs, thr, b, [c["L"] for c in pts], {c["L"]: c["source"] for c in pts}))
        for c in pts:
            rows.append((key, c["L"], repr(float(c["F"])), c["source"], repr(float(c["F_stored"]))))
            say(f"   {plot:19s} {key:11s} L={c['L']:4d}  1-F120={1 - c['F']:.2e}  1-F_stored={1 - c['F_stored']:.2e}  {c['source']}  ({c['file']})")
    with open(DATA / f"{plot}.csv", "w", newline="") as f:
        f.write("\n".join(lines) + "\n")
        w = csv.writer(f); w.writerow(["series", "n_gates", "fidelity", "source", "F_stored"]); w.writerows(rows)
    say(f"   wrote plots/data/{plot}.csv")

say("\n5. Thresholds (first plotted depth with 1-F120 <= 0.1 / 0.01 / 0.001; source of that point)")
for plot, key, srcs, thr, b, Ls, src_at in summary:
    st = " | ".join(f"{t}: {src_at[t]}" if t else "-" for t in thr)
    say(f"   {plot:19s} {key:11s} {str(thr):16s} best 1-F {1 - b['F']:.1e} (L={b['L']})  depths {Ls[0]}-{Ls[-1]} ({len(Ls)})  [{st}]")

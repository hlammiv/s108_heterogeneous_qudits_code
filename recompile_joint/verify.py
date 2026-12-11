"""Independent verifier for recompile_joint/circuits/NAME/L{L}.json.

For every stored circuit: rebuild the unitary from the JSON gate list with Denis's own SnapGate /
DisplacementGate / circuit_matrix (recompile_fft/sd_compiler.py, unmodified copy), at the stored dimension 35 and
at dimension 120 (same gates, SNAP phases 0 on levels >= 35); rebuild the target from scratch here (group matrices
and permutations written out below; nothing is imported from the compile code); recompute
  F_his(N) = (|sum_b Tr(T_b^dag U_b[:27,:27])| / (27 nb))^2,   leak(N) = mean_b ||U_b[27:, :27]||_F^2,
and compare with results.csv.  Flags: F35 - F120 > 1e-3 (truncation exploitation), |F - results.csv| > 1e-9,
displacements that differ between the b-circuits of a joint piece.
Run from s108_qudits:  python3 -I recompile_joint/verify.py   -> recompile_joint/verify.txt"""
import csv, itertools, json, pathlib, sys, warnings
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "recompile_fft"))
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from sd_compiler import SnapGate, DisplacementGate, circuit_matrix  # noqa: E402

# ---- targets from scratch
w = np.exp(2j * np.pi / 3)
Cm = np.diag([1, w, w * w]); Em = np.roll(np.eye(3), 1, axis=1)          # E|j> = |j-1>: E = [[0,1,0],[0,0,1],[1,0,0]]
assert np.allclose(Em, [[0, 1, 0], [0, 0, 1], [1, 0, 0]])
F3 = np.array([[w ** (j * k) for k in range(3)] for j in range(3)]) / np.sqrt(3)
Vm = F3 / 1j
mpow = np.linalg.matrix_power
PQR = list(itertools.product(range(3), repeat=3))
lab = lambda p, q, r: 9 * (p % 3) + 3 * (q % 3) + r % 3
h = [w ** p * mpow(Cm, q) @ mpow(Em, r) for p, q, r in PQR]


def which(M):
    hit = [a for a in range(27) if np.allclose(h[a], M)]
    assert len(hit) == 1; return hit[0]


def P(sig):
    M = np.zeros((27, 27), complex)
    for a, s in enumerate(sig): M[s, a] = 1
    return M


sig_conj = [which(Vm @ h[a] @ np.linalg.inv(Vm)) for a in range(27)]
sig_inv = [which(np.linalg.inv(h[a])) for a in range(27)]
assert sig_conj == [lab(p + 2 * q * r, 2 * r, q) for p, q, r in PQR]      # paper: V h V^-1 = w^{p+2qr} C^{2r} E^q
assert sig_inv == [lab(2 * p + q * r, 2 * q, 2 * r) for p, q, r in PQR]   # h^-1 = w^{2p+qr} C^{2q} E^{2r}


def ctrl_q(p0, M3):   # M3 on q iff p = p0, identity elsewhere
    U = np.eye(27, dtype=complex)
    for r in range(3):
        for q1 in range(3):
            for q2 in range(3):
                U[lab(p0, q1, r), lab(p0, q2, r)] = M3[q1, q2]
    return U


PC = P(sig_conj)
TARGET = {"uconj": [PC], "cuconj": [mpow(PC, b) for b in range(4)], "inv27": [P(sig_inv)],
          "LV": [ctrl_q(1, 1j * Vm)], "LVB": [ctrl_q(2, 1j * Vm.conj())],
          "tw54": [P([lab(p, -q, -r if p == 0 else r) for p, q, r in PQR])],
          "LU": [P([lab(p, r, -q) if p == 0 else lab(p, q, r) for p, q, r in PQR])]}
# U_x pieces: left multiplication by w, C, E (h -> M h), found by matrix product, checked against the closed forms
sig_left = {k: [which(M @ h[a]) for a in range(27)] for k, M in (("MP", w * np.eye(3)), ("MQ", Cm), ("MR", Em))}
assert sig_left["MP"] == [lab(p + 1, q, r) for p, q, r in PQR]
assert sig_left["MQ"] == [lab(p, q + 1, r) for p, q, r in PQR]
assert sig_left["MR"] == [lab(p + q, q, r + 1) for p, q, r in PQR]          # E w^p C^q E^r = w^{p+q} C^q E^{r+1}
TARGET.update({k: [P(s)] for k, s in sig_left.items()})
# U_F stages (corrected, analysis/uf_assembly_check.py): a = 9p+3q+r, so kron order (p, q, r)
I3 = np.eye(3)
TARGET["DFT27"] = [np.kron(np.kron(I3, I3), F3)]
TARGET["FFT_Z3"] = [-np.kron(np.kron(F3, F3), I3)]
TARGET["T27"] = [P([lab(p, q + p * r, r) for p, q, r in PQR])]
assert np.allclose(TARGET["LV"][0][9:18, 9:18], np.kron(F3, np.eye(3)))
assert np.allclose(TARGET["LVB"][0][18:27, 18:27], np.kron(-F3.conj(), np.eye(3)))


def gates_from_json(gl, dim):
    out = []
    for g in gl:
        if g["type"] == "snap":
            ph = np.zeros(dim); ph[:len(g["phases"])] = g["phases"]; out.append(SnapGate(ph))
        else:
            a = g["amplitude"]; out.append(DisplacementGate(complex(a["re"], a["im"]), dim))
    return out


def score(d, T, dim):
    blocks = d.get("gates_b", [d["gates"]])
    assert len(blocks) == len(T)
    tr, leak = 0, 0
    for gl, Tb in zip(blocks, T):
        U = circuit_matrix(gates_from_json(gl, dim))
        tr += np.trace(Tb.conj().T @ U[:27, :27]); leak += np.linalg.norm(U[27:, :27]) ** 2
    return (abs(tr) / (27 * len(T))) ** 2, leak / len(T), abs(tr) / (27 * len(T))


rows = {(r["piece"], int(r["L"])): r for r in csv.DictReader(open(HERE / "results.csv"))}
lines, nbad, seen = [], 0, set()
say = lambda s: (print(s, flush=True), lines.append(s))
say(f"{'piece':7s} {'L':>3s} {'#D':>3s} {'dim':>4s} {'F_his@35':>10s} {'leak@35':>9s} {'F_his@120':>10s} {'leak@120':>9s} {'Flin@120':>9s}  status")
for f in sorted(HERE.glob("circuits/*/L*.json"), key=lambda f: (f.parent.name, int(f.stem[1:]))):
    piece, L = f.parent.name, int(f.stem[1:]); d = json.load(open(f)); T = TARGET[piece]
    blocks = d.get("gates_b", [d["gates"]])
    nD = sum(g["type"] == "disp" for g in blocks[0]); dims = {g.get("dim", len(g.get("phases", []))) for g in blocks[0]}
    flags = []
    if nD != L or d["metadata"]["n_layers"] != L: flags.append("DEPTH_MISMATCH")
    if dims != {35}: flags.append(f"DIM{sorted(dims)}")
    if len(blocks) > 1:
        amps = [[(g["amplitude"]["re"], g["amplitude"]["im"]) for g in gl if g["type"] == "disp"] for gl in blocks]
        if any(a != amps[0] for a in amps): flags.append("DISP_DIFFER_ACROSS_b")
        if blocks[0] != d["gates"]: flags.append("gates!=gates_b[0]")
    F35, l35, _ = score(d, T, 35); F120, l120, Fl120 = score(d, T, 120)
    if F35 - F120 > 1e-3: flags.append("TRUNC_GAP")
    r = rows.get((piece, L)); seen.add((piece, L))
    if r is None: flags.append("NOT_IN_CSV")
    else:
        for k, v in (("F_his35", F35), ("F_his120", F120), ("leak35", l35), ("F_linear_check", Fl120)):
            if abs(float(r[k]) - v) > 1e-9: flags.append(f"CSV_{k}_MISMATCH({float(r[k]):.9f})")
    hard = [x for x in flags if x != "TRUNC_GAP"]
    nbad += bool(hard)
    say(f"{piece:7s} {L:3d} {nD:3d} {sorted(dims)[0]:4d} {F35:10.7f} {l35:9.2e} {F120:10.7f} {l120:9.2e} {Fl120:9.6f}  {'ok' if not flags else ' '.join(flags)}")
for k in sorted(set(rows) - seen): say(f"results.csv row {k} has no circuit file"); nbad += 1
say(f"\n{len(seen)} circuits checked, {nbad} with hard failures (TRUNC_GAP rows are flagged, not failures)")
(HERE / "verify.txt").write_text("\n".join(lines) + "\n")

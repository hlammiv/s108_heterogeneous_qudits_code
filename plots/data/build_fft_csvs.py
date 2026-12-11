"""Build plots/data/fft_delta27.csv, fft_delta54.csv, fft_sigma108.csv from stored circuits of the CORRECT stage targets.

Run from s108_qudits:   python3 -I plots/data/build_fft_csvs.py        (numpy + scipy, ~1-2 min)
Then:                   python3 plots/fig_fft_delta27.py; python3 plots/fig_fft_delta54.py; python3 plots/fig_fft_sigma108.py

For every series of the three FFT infidelity plots:
  * every stored circuit of that stage is rebuilt from its JSON gate list with Denis's own SnapGate / DisplacementGate /
    circuit_matrix (recompile_fft/sd_compiler.py), at its stored physical dimension N_phys = N + 8 and at 120 levels
    (same gates, SNAP phases 0 above N_phys);
  * F = (|Tr(T^dag V[:N,:N])| / N)^2 is recomputed against a target built HERE from scratch (own w, F3, permutations);
    each target is cross-checked against recompile_fft/targets/*.json and recompile_joint/circuits/*/target_*.json;
  * the plotted F is F at 120 levels (the physical cavity; 120 agrees with 200 levels to 1e-6,
    review/adversarial/table1/VERDICT.md).  F at N_phys is kept in the F_stored column only as a diagnostic, and there is
    no truncation-gap rule (a circuit that exploits the N_phys truncation simply scores low at 120);
  * a circuit is kept only if its depth (number of displacements) equals n_layers;
  * per depth the best F120 over all sources wins (recompile_joint/circuits/ already holds the best-F120 candidate per
    (piece, L) over all its restarts, polishes and N = 48 runs, recompile_joint/export.py); the winning source is written in the `source` column.

Sources per stage (the target each needs is in TARGETS below):
  rf   recompile_fft/circuits/NAME/L*.json and recompile_fft/circuits_seeds/NAME/L*_s*.json (Denis's compiler, his settings)
  rj   recompile_joint/circuits/PIECE/L*.json (multi-restart compiler).  DFT27, T27, FFT_Z3 are picked up automatically
       when the running follow-up job exports them (the glob is simply empty until then).
  arch Denis's archive circuits (denis_data/Data and codes/...), used only for stages whose archive target equals the
       correct target (FFT_Z3, H on b_hi, H on b_lo: checked below), and only at the depths he plotted.
Stages whose archive target is wrong (T_D27, DFT_D27, T_D54, Lambda(U)) take NO archive data.  Lambda(V), Lambda(Vbar):
  the archive target differs from the correct one by a diagonal only (block V instead of iV), so Denis's circuits with the
  diagonal folded into their last SNAP ("Denis archive+SNAP phase fix") are valid candidates at the same depth.
Evidence printed in section 1: F(Denis stored target, correct target) < 1 for those six, = 1 for the other three;
see also analysis/uf_assembly_check.py and review/adversarial/fft/VERDICT.md.
"""
import csv, datetime, glob, itertools, json, pathlib, sys, warnings
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fast_circuit import propagate  # noqa: E402   (fast evaluator, same numbers as sd_compiler.circuit_matrix)

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "plots" / "data"
DENIS = ROOT / "denis_data" / "Data and codes"
sys.path.insert(0, str(ROOT / "recompile_fft"))
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from sd_compiler import SnapGate, DisplacementGate, circuit_matrix  # noqa: E402

NBIG = 120
EPS = (0.1, 0.01, 0.001)

# ---------------------------------------------------------------- targets from scratch (a = 9p + 3q + r, b = 2 b_hi + b_lo)
w = np.exp(2j * np.pi / 3)
F3 = np.array([[w ** (j * k) for k in range(3)] for j in range(3)]) / np.sqrt(3)
I3 = np.eye(3)
Hd = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
PQR = list(itertools.product(range(3), repeat=3))
lab = lambda p, q, r: 9 * (p % 3) + 3 * (q % 3) + r % 3


def perm(fn):
    P = np.zeros((27, 27), complex)
    for p, q, r in PQR:
        P[lab(*fn(p, q, r)), lab(p, q, r)] = 1
    return P


def ctrl_q(p0, M3):   # M3 on digit q iff p = p0
    U = np.eye(27, dtype=complex)
    for r in range(3):
        for q1 in range(3):
            for q2 in range(3):
                U[lab(p0, q1, r), lab(p0, q2, r)] = M3[q1, q2]
    return U


TARGETS = {
    "fft_z3": np.kron(np.kron(F3, F3), I3),                          # F3 on p and q (global phase irrelevant)
    "tw27": perm(lambda p, q, r: (p, q + p * r, r)),                  # T_D27: q -> q + p r
    "dft27": np.kron(np.kron(I3, I3), F3),                            # DFT_D27: F3 on r
    "tw54": perm(lambda p, q, r: (p, -q, -r if p == 0 else r)),       # T_D54: q -> -q, r -> -r iff p = 0
    "U": perm(lambda p, q, r: (p, r, -q) if p == 0 else (p, q, r)),   # Lambda(U) block: (q,r) -> (r,-q) iff p = 0
    "V": ctrl_q(1, F3),                                               # Lambda(V) block: iV = F3 on q iff p = 1
    "Vbar": ctrl_q(2, -F3.conj()),                                    # Lambda(Vbar) block: i Vbar = -conj(F3) on q iff p = 2
    "H_bhi": np.kron(Hd, np.eye(2)),                                  # DFT_D54: H on b_hi
    "H_blo": np.kron(np.eye(2), Hd),                                  # DFT_Sigma: H on b_lo
}
# V = F3 / i  =>  iV = F3, i conj(V) = -conj(F3)
_V = F3 / 1j
assert np.allclose(TARGETS["V"][9:18, 9:18], np.kron(1j * _V, I3)) and np.allclose(TARGETS["Vbar"][18:27, 18:27], np.kron(1j * _V.conj(), I3))

JOINT = {"fft_z3": "FFT_Z3", "tw27": "T27", "dft27": "DFT27", "tw54": "tw54", "U": "LU", "V": "LV", "Vbar": "LVB",
         "H_bhi": "Hbhi", "H_blo": "Hblo"}   # H on b_hi / b_lo: round 13, SNAP_D=4
ARCHIVE = {  # stage -> (archive folder, circuit file, depths Denis plotted)   [only stages with a correct archive target]
    "fft_z3": ("Calcolo_FFT_27/FFT_Z3", "circuit_su27.json", [15, 20, 25, 30, 35, 40, 50]),
    "H_bhi": ("Calcolo_FFT_54/dft (on ququart: Hadamard)", "circuit_su4.json", [1, 2, 3, 4, 5, 6]),
    "H_blo": ("Calcolo_FFT_108/dft ququart gate hadamard", "circuit_su4.json", [1, 2, 3, 4, 5]),
}
# Stages whose archive target differs from the correct one only by a diagonal unitary D (T_correct = D T_archive):
# Denis's circuit followed by the SNAP with phases arg(D) on the 27 levels (merged into his last SNAP, so the depth is
# unchanged) is a circuit for the correct target with the same F.  Checked in section 1; used at his plotted depths.
ARCHIVE_PHASEFIX = {"V": [1, 2, 4, 10, 12, 15], "Vbar": [1, 2, 4, 5, 6, 10]}
ARCHIVE_WRONG = {  # archive folders of the stages whose stored target is wrong (only scored, or phase-fixed above)
    "tw27": "Calcolo_FFT_27/Twiddle Delta27", "dft27": "Calcolo_FFT_27/dft delta 27", "tw54": "Calcolo_FFT_54/twiddle_54_ft",
    "U": "Calcolo_FFT_108/twiddle_108_u_gate", "V": "Calcolo_FFT_108/twiddle_108_v_gate", "Vbar": "Calcolo_FFT_108/twiddle_108_v_inverse_gate",
}
PLOTS = {  # csv -> [(series key, stage, description)]
    "fft_delta27": [("fft_z3", "fft_z3", "FFT_Z3 = F3 x F3 x 1 (F3 on p and q)"),
                    ("twiddle", "tw27", "T_Delta(27): q -> q + p r"),
                    ("dft", "dft27", "DFT_Delta(27): F3 on r")],
    "fft_delta54": [("dft", "H_bhi", "DFT_Delta(54): H on b_hi of |b>_4"),
                    ("twiddle", "tw54", "T_Delta(54): q -> -q, and r -> -r iff p = 0")],
    "fft_sigma108": [("dft", "H_blo", "DFT_Sigma(36x3): H on b_lo of |b>_4"),
                     ("twiddle_U", "U", "Lambda(U) block: (q,r) -> (r,-q) iff p = 0"),
                     ("twiddle_V", "V", "Lambda(V) block: iV = F3 on q iff p = 1"),
                     ("twiddle_Vinv", "Vbar", "Lambda(Vbar) block: i Vbar = -conj(F3) on q iff p = 2")],
}


def load_mat(f):
    t = json.load(open(f)); return np.array(t["real"]) + 1j * np.array(t["imag"])


def overlap(A, B):
    return (abs(np.trace(A.conj().T @ B)) / A.shape[0]) ** 2


def gates_at(gl, dim):
    out = []
    for g in gl:
        if g["type"] == "snap":
            ph = np.zeros(dim); ph[:len(g["phases"])] = g["phases"]; out.append(SnapGate(ph))
        else:
            a = g["amplitude"]; out.append(DisplacementGate(complex(a["re"], a["im"]), dim))
    return out


def score(gl, T):
    """(F at the stored dimension, F at 120, leakage at stored dim, N_phys, number of displacements)."""
    N = T.shape[0]
    dims = {len(g["phases"]) if g["type"] == "snap" else g["dim"] for g in gl}
    assert len(dims) == 1, dims
    nphys = dims.pop(); assert nphys == N + 8, (nphys, N)
    res = []
    for dim in (nphys, NBIG):
        U = propagate(gl, dim, N)           # fast evaluator (fast_circuit.py), logical columns only
        res.append((overlap(T, U[:N, :N]), float(np.linalg.norm(U[N:, :N]) ** 2)))
    return res[0][0], res[1][0], res[0][1], nphys, sum(g["type"] != "snap" for g in gl)


def say(*a):
    print(*a, flush=True)


PHASEFIX = {}
# ---------------------------------------------------------------- 1. target checks
say("1. Targets: ours vs recompile_fft/targets, recompile_joint targets, and Denis's stored archive targets")
for name, T in TARGETS.items():
    assert np.allclose(T @ T.conj().T, np.eye(T.shape[0]))
    rf = ROOT / "recompile_fft" / "targets" / f"{name}.json"
    f_rf = overlap(T, load_mat(rf))
    assert abs(f_rf - 1) < 1e-12, (name, f_rf)
    jt = ROOT / "recompile_joint" / "circuits" / JOINT.get(name, "-") / f"target_{JOINT.get(name, '-')}.json"
    f_rj = overlap(T, load_mat(jt)) if jt.exists() else None
    if f_rj is not None: assert abs(f_rj - 1) < 1e-12, (name, f_rj)
    folder = (ARCHIVE.get(name) or (ARCHIVE_WRONG.get(name),))[0]
    f_d = None
    if folder:
        ts = [load_mat(f) for f in sorted((DENIS / folder).rglob("target_*.json")) if ".ipynb_checkpoints" not in f.parts]
        ts = [t for t in ts if t.shape == T.shape]
        f_d = sorted({round(float(overlap(T, t)), 6) for t in ts})
    say(f"   {name:6s} N={T.shape[0]:2d}  vs recompile_fft target F={f_rf:.12f}  vs recompile_joint target "
        f"{'-' if f_rj is None else f'F={f_rj:.12f}'}  vs Denis's stored target(s) F={f_d}")
    if name in ARCHIVE: assert f_d == [1.0], (name, f_d)          # archive used only if its target is right
    if name in ARCHIVE_WRONG: assert max(f_d) < 0.99, (name, f_d)   # documented: wrong archive target
    if name in ARCHIVE_WRONG:
        ts = {round(overlap(T, t), 9): t for t in ts}
        assert len(ts) == 1, name                                      # one stored target for every depth
        M = T @ next(iter(ts.values())).conj().T
        diag = np.allclose(M, np.diag(np.diag(M)), atol=1e-12)
        say(f"          T_correct T_archive^dag is {'DIAGONAL' if diag else 'not diagonal'}"
            + (f": phases/(pi/2) = {np.round(np.angle(np.diag(M)) / (np.pi / 2), 6).tolist()}" if diag else ""))
        assert diag == (name in ARCHIVE_PHASEFIX), name
        if diag: PHASEFIX[name] = np.angle(np.diag(M))

# ---------------------------------------------------------------- 2. candidates
cand = {}      # stage -> list of dicts
rejected = []


def add(stage, src, path, gl, L_meta):
    F, F120, leak, nphys, nD = score(gl, TARGETS[stage])
    # F = the plotted fidelity = F at 120 levels; F_stored = F at the stored dimension N_phys (diagnostic only)
    row = dict(stage=stage, source=src, file=str(path.relative_to(ROOT)), L=nD, F=F120, F120=F120, F_stored=F, leak=leak, nphys=nphys)
    if L_meta is not None and L_meta != nD:
        rejected.append((row, f"n_layers {L_meta} != #displacements {nD}")); return
    cand.setdefault(stage, []).append(row)


for stage in TARGETS:
    for f in sorted(glob.glob(str(ROOT / "recompile_fft" / "circuits" / stage / "L*.json"))) + \
             sorted(glob.glob(str(ROOT / "recompile_fft" / "circuits_seeds" / stage / "L*_s*.json"))):
        f = pathlib.Path(f); d = json.load(open(f))
        src = "recompile_fft" + ("" if "circuits_seeds" not in f.parts else f" seed {f.stem.split('_s')[-1]}")
        add(stage, src, f, d["gates"], d["metadata"].get("n_layers"))
    if stage in JOINT:
        for f in sorted(glob.glob(str(ROOT / "recompile_joint" / "circuits" / JOINT[stage] / "L*.json"))):
            f = pathlib.Path(f); d = json.load(open(f))
            add(stage, "recompile_joint", f, d["gates"], d["metadata"].get("n_layers"))
    if stage in ARCHIVE:
        folder, fname, depths = ARCHIVE[stage]
        for f in sorted((DENIS / folder).glob(f"*/{fname}")):
            d = json.load(open(f)); m = d["metadata"]
            if m.get("N") != TARGETS[stage].shape[0] or m.get("n_layers") not in depths: continue
            add(stage, "Denis archive", f, d["gates"], m.get("n_layers"))
    if stage in ARCHIVE_PHASEFIX:
        for f in sorted((DENIS / ARCHIVE_WRONG[stage]).glob("*/circuit_su27.json")):
            d = json.load(open(f)); m = d["metadata"]
            if m.get("N") != 27 or m.get("n_layers") not in ARCHIVE_PHASEFIX[stage] or f.parent.name != str(m["n_layers"]): continue
            gl = json.loads(json.dumps(d["gates"])); assert gl[-1]["type"] == "snap"
            ph = np.array(gl[-1]["phases"], float); ph[:27] += PHASEFIX[stage]; gl[-1]["phases"] = ph.tolist()
            add(stage, "Denis archive+SNAP phase fix", f, gl, m.get("n_layers"))

say("\n2. Rejected circuits")
for row, why in rejected:
    say(f"   {row['stage']:6s} L={row['L']:3d} {row['source']:16s} F={row['F']:.6f} F120={row['F120']:.6f}  {why}  ({row['file']})")
if not rejected: say("   none")

# Denis's archive circuits of the wrong-target stages, scored against the correct target (never plotted)
say("\n3. Denis's archive circuits of the wrong-target stages, F against the CORRECT target (not plotted)")
for stage, folder in ARCHIVE_WRONG.items():
    vals = []
    for f in sorted((DENIS / folder).glob("*/circuit_*.json")):
        d = json.load(open(f)); m = d["metadata"]
        if m.get("N") != 27: continue
        F, F120, *_ = score(d["gates"], TARGETS[stage]); vals.append((m["n_layers"], F120))
    vals.sort()
    say(f"   {stage:6s} max F120 = {max(v[1] for v in vals):.4f} over L = {[v[0] for v in vals]}")

# ---------------------------------------------------------------- 4. best per depth, write CSVs
today = datetime.date.today().isoformat()
summary = []
say("\n4. Selected points")
for plot, series in PLOTS.items():
    lines = [f"# Built by plots/data/build_fft_csvs.py on {today}; do not edit by hand, rerun the script.",
             "# fidelity = F = (|Tr(T^dag V[:N,:N])|/N)^2 of the stored circuit, recomputed from its gate list (plots/data/fast_circuit.py)",
             "#   at 120 Fock levels (physical cavity; SNAP phases 0 above the stored N+8); plots show 1-F. F_stored column = F at N+8 (diagnostic).",
             "# Targets: the CORRECTED stages (analysis/uf_assembly_check.py, review/adversarial/fft/VERDICT.md), rebuilt in the script.",
             "# source = circuit that gives the best F at that depth: recompile_fft (Denis's compiler and settings, corrected target,",
             "#   seed 0; 'seed 1' = recompile_fft/circuits_seeds), recompile_joint (multi-restart compiler, card CP-01),",
             "#   Denis archive (his own circuits; used only where his stored target equals the correct one, at his plotted depths),",
             "#   Denis archive+SNAP phase fix (Lambda(V), Lambda(Vbar) only: his target = correct target times a diagonal, so his",
             "#   circuit with that diagonal added to its last SNAP is a circuit for the correct target at the same depth and F)."]
    rows = []
    for key, stage, desc in series:
        best = {}
        for c in cand.get(stage, []):
            if c["L"] not in best or c["F"] > best[c["L"]]["F"]: best[c["L"]] = c
        pts = [best[L] for L in sorted(best)]
        srcs = sorted({c["source"] for c in pts})
        allsrc = sorted({c["source"] for c in cand.get(stage, [])})
        thr = [next((c["L"] for c in pts if 1 - c["F"] <= e), None) for e in EPS]
        b = min(pts, key=lambda c: 1 - c["F"])
        lines.append(f"# {key}: {desc}. Candidates from {', '.join(allsrc)}; plotted points from {', '.join(srcs)}. "
                     f"First depth with 1-F <= 0.1/0.01/0.001: {'/'.join(str(t) if t else '-' for t in thr)}.")
        summary.append((plot, key, srcs, thr, b, [c["L"] for c in pts]))
        for c in pts:
            rows.append((key, c["L"], repr(float(c["F"])), c["source"], repr(float(c["F_stored"]))))
            say(f"   {plot:13s} {key:13s} L={c['L']:4d}  1-F120={1 - c['F']:.2e}  1-F_stored={1 - c['F_stored']:.2e}  {c['source']}")
    with open(DATA / f"{plot}.csv", "w", newline="") as f:
        f.write("\n".join(lines) + "\n")
        wr = csv.writer(f); wr.writerow(["series", "n_gates", "fidelity", "source", "F_stored"]); wr.writerows(rows)
    say(f"   wrote plots/data/{plot}.csv")

say("\n5. Thresholds (first plotted depth with 1-F <= 0.1 / 0.01 / 0.001; the first compiled depth may already be past one)")
for plot, key, srcs, thr, b, Ls in summary:
    say(f"   {plot:13s} {key:13s} {str(thr):18s} best 1-F {1 - b['F']:.1e} (L={b['L']})  depths {Ls[0]}-{Ls[-1]} ({len(Ls)})  from {', '.join(srcs)}")
missing = [JOINT[s] for s in ("fft_z3", "tw27", "dft27") if not glob.glob(str(ROOT / "recompile_joint" / "circuits" / JOINT[s] / "L*.json"))]
say(f"\nrecompile_joint pieces not exported yet (picked up automatically on rerun): {missing or 'none'}")

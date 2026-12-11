"""Rebuild every stored circuit for the Table I pieces and score it against our own targets.

Run from s108_qudits:  python3 -I review/adversarial/table1/fid_scan.py   -> fid_scan.csv
F = (|Tr(T^dag V[:N,:N])| / N)^2 at the stored dimension (35 or 12) and at 120 (phases >= stored dim set to 0).
Joint circuits (gates_b): V = sum_b |b><b| (x) V_b[:27,:27] in the 4a+b basis.
"""
import csv, glob, json, os, pathlib, re, sys
import numpy as np
from scipy.linalg import expm

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from grp_t1 import TARGETS, joint  # noqa: E402

DEN = ROOT / "denis_data" / "Data and codes"
_A = {}


def lower(n):
    if n not in _A:
        _A[n] = np.diag(np.sqrt(np.arange(1, n)), 1).astype(complex)
    return _A[n]


def amp(g):
    a = g["amplitude"]
    return complex(a["re"], a["im"]) if isinstance(a, dict) else complex(a[0], a[1])


_EIG = {}


def disp(x, dim):
    """D(x) = exp(x a^dag - x* a) = e^{i th n} exp(|x|(a^dag - a)) e^{-i th n}; real part via one eigendecomposition
    of the antisymmetric generator per dim.  Checked against scipy expm on the first displacement of every circuit."""
    if dim not in _EIG:
        A = lower(dim); K = 1j * (A.conj().T - A)          # Hermitian
        lam, W = np.linalg.eigh(K); _EIG[dim] = (lam, W)
    lam, W = _EIG[dim]
    r, th = abs(x), np.angle(x)
    Dr = (W * np.exp(-1j * r * lam)) @ W.conj().T
    ph = np.exp(1j * th * np.arange(dim))
    return ph[:, None] * Dr * ph.conj()[None, :]


def build(gates, dim):
    A = lower(dim); M = np.eye(dim, dtype=complex); checked = False
    for g in gates:
        if g["type"] == "snap":
            ph = np.zeros(dim); p = np.asarray(g["phases"], float); k = min(len(p), dim); ph[:k] = p[:k]
            M = np.exp(1j * ph)[:, None] * M
        else:
            x = amp(g); Dx = disp(x, dim)
            if not checked:
                assert np.abs(Dx - expm(x * A.conj().T - np.conj(x) * A)).max() < 1e-9; checked = True
            M = Dx @ M
    return M


def stored_dim(gates):
    return len(next(g for g in gates if g["type"] == "snap")["phases"])


def fid(d, piece):
    T = TARGETS[piece]; N = T.shape[0]
    out = []
    if d.get("gates_b"):
        gb = d["gates_b"]; ds = stored_dim(gb[0])
        for dim in (ds, 120):
            Vj = joint([build(g, dim)[:27, :27] for g in gb])
            out.append((abs(np.trace(T.conj().T @ Vj)) / 108) ** 2)
        return ds, out
    gates = d["gates"]; ds = stored_dim(gates)
    for dim in (ds, 120):
        Vm = build(gates, dim)[:N, :N]
        out.append((abs(np.trace(T.conj().T @ Vm)) / N) ** 2)
    return ds, out


def nlayers(gates):
    return sum(g["type"] != "snap" for g in gates)


if __name__ == '__main__':
    SRC = []  # (piece, source_tag, path)
    RJ = {"uconj": "UCONJ", "cuconj": "CUCONJ", "inv27": "INV27", "MP": "MP", "MQ": "MQ", "MR": "MR", "FFT_Z3": "FFT_Z3",
          "T27": "T27", "DFT27": "DFT27", "tw54": "T54", "LU": "LU", "LV": "LV", "LVB": "LVB"}
    for d, p in RJ.items():
        for f in glob.glob(str(ROOT / "recompile_joint/circuits" / d / "L*.json")):
            SRC.append((p, "rj", f))
    RF = {"fft_z3": "FFT_Z3", "tw27": "T27", "dft27": "DFT27", "tw54": "T54", "H_bhi": "H54", "H_blo": "HS", "U": "LU",
          "V": "LV", "Vbar": "LVB"}
    for d, p in RF.items():
        for f in glob.glob(str(ROOT / "recompile_fft/circuits" / d / "L*.json")):
            SRC.append((p, "rf", f))
        for f in glob.glob(str(ROOT / "recompile_fft/circuits_seeds" / d / "L*.json")):
            SRC.append((p, "rfseed", f))
    for f in glob.glob(str(ROOT / "analysis/resources/compiled/X4p1_L*.json")):
        SRC.append(("X4", "local", f))
    ARCH = {"Calcolo_inversa/Calcolo inversa h ququart": "INV4",
            "Calcolo Multiplication gate/controlled by p": "MP", "Calcolo Multiplication gate/controlle by q": "MQ",
            "Calcolo Multiplication gate/controlled by r": "MR",
            "Calcolo Multiplication gate/multiplication_ququart_shift_cd_ab": "X4SQ",
            "Calcolo_FFT_27/FFT_Z3": "FFT_Z3", "Calcolo_FFT_54/dft (on ququart: Hadamard)": "H54",
            "Calcolo_FFT_108/dft ququart gate hadamard": "HS", "Calcolo_FFT_108/twiddle_108_v_gate": "LV",
            "Calcolo_FFT_108/twiddle_108_v_inverse_gate": "LVB", "Calcolo_inversa/Calcolo inversa": "INV27"}
    # every archive circuit file whose immediate parent is a depth folder directly under one of these folders
    for folder, p in ARCH.items():
        base = DEN / folder
        for sub in sorted(base.iterdir()) if base.exists() else []:
            if not sub.is_dir(): continue
            N = TARGETS[p].shape[0]
            f = sub / ("circuit_su4.json" if N == 4 else "circuit_su27.json")
            if f.exists():
                SRC.append((p, "archive", str(f)))

    rows = []
    for piece, tag, f in sorted(SRC):
        try:
            d = json.load(open(f))
        except Exception as e:
            print("skip", f, e); continue
        gates = d.get("gates") or d["gates_b"][0]
        L = nlayers(gates)
        if piece in ("INV4", "X4", "X4SQ", "H54", "HS") and stored_dim(gates) < 4: continue
        try:
            ds, (Fs, F120) = fid(d, piece)
        except Exception as e:
            print("fail", f, e); continue
        m = d.get("metadata", {})
        rows.append(dict(piece=piece, src=tag, L=L, dim=ds, F_stored=Fs, F120=F120,
                         F_meta=m.get("F_his35", m.get("fidelity", d.get("fidelity", ""))), F120_meta=m.get("F_his120", ""),
                         file=os.path.relpath(f, ROOT)))
        print(f"{piece:7s} {tag:7s} L={L:3d} dim={ds:3d} F={Fs:.6f} F120={F120:.6f}  {os.path.relpath(f, ROOT)}", flush=True)

    with open(HERE / "fid_scan.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)

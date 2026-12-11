"""numpy/scipy-only helpers shared by run_one/polish/export (no jax)."""
import os
import numpy as np
from scipy.linalg import expm

# logical dimension D (27 for |a>; SNAP_D=4 for the |b>_4 pieces, round 13) and the SNAP levels N_PHYS = D + 8 guards
D = int(os.environ.get("SNAP_D", 27))
N_PHYS = D + 8


def ann(N):
    return np.diag(np.sqrt(np.arange(1, N, dtype=float)), 1).astype(complex)


def evaluate(p, targets, L, N):
    """F_his and Denis's leakage ||U[27:, :27]||_F^2 (mean over b) at dimension N, numpy/scipy only."""
    nb = len(targets); r = p[:L]; th = p[L:].reshape(L + 1, nb, N_PHYS)
    a = ann(N); Ds = [expm(x * (a.conj().T - a)) for x in r]
    tr, leak, trlin = 0.0, 0.0, 0.0
    for b, T in enumerate(targets):
        ph = np.zeros((L + 1, N)); ph[:, :N_PHYS] = th[:, b, :min(N, N_PHYS)] if N >= N_PHYS else th[:, b, :N]
        U = np.diag(np.exp(1j * ph[0]))
        for l in range(L):
            U = np.exp(1j * ph[l + 1])[:, None] * (Ds[l] @ U)
        tr += np.trace(T.conj().T @ U[:D, :D]); leak += np.linalg.norm(U[D:, :D]) ** 2
    return (abs(tr) / (D * nb)) ** 2, leak / nb, abs(tr) / (D * nb)


def to_denis_json(p, nb, L, meta):
    """Denis's circuit JSON (recompile_fft/run_one.py format), at dim 35.  Joint pieces: 'gates' holds the
    b = 0 circuit and 'gates_b' the four b circuits (identical displacements)."""
    r = p[:L]; th = p[L:].reshape(L + 1, nb, N_PHYS)
    def gl(b):
        g = [{"type": "snap", "phases": th[0, b].tolist(), "dim": N_PHYS}]
        for l in range(L):
            x = float(r[l])
            g.append({"type": "disp", "amplitude": {"re": x, "im": 0.0, "abs": abs(x), "arg": float(np.angle(x + 0j))}, "dim": N_PHYS})
            g.append({"type": "snap", "phases": th[l + 1, b].tolist(), "dim": N_PHYS})
        return g
    out = {"metadata": dict(meta, n_layers=L, N=D, N_phys=N_PHYS, n_ctrl=nb), "gates": gl(0)}
    if nb > 1:
        out["gates_b"] = [gl(b) for b in range(nb)]
    return out


def evaluate_gates(gates, targets, L, N):
    """Same as evaluate() for a single-mode gate list in Denis's JSON format (complex displacements allowed)."""
    a = ann(N); U = np.eye(N, dtype=complex); T = targets[0]
    for g in gates:
        if g["type"] == "snap":
            ph = np.zeros(N); n = min(N, len(g["phases"])); ph[:n] = g["phases"][:n]; U = np.exp(1j * ph)[:, None] * U
        else:
            x = complex(g["amplitude"]["re"], g["amplitude"]["im"]); U = expm(x * a.conj().T - np.conj(x) * a) @ U
    tr = np.trace(T.conj().T @ U[:D, :D])
    return (abs(tr) / D) ** 2, np.linalg.norm(U[D:, :D]) ** 2, abs(tr) / D

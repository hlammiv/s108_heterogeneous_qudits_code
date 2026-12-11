"""Fast evaluation of a SNAP-displacement gate list (Denis's JSON format) at n Fock levels, the same evaluator as
analysis/resources/derive_costs.py: D(r e^{i phi}) = e^{i phi n} exp(r(a^dag - a)) e^{-i phi n}, with exp(r(a^dag - a)) =
W diag(e^{-i r lam}) W^dag from one eigendecomposition of K = i(a^dag - a) per n, and only the first `cols` columns
(the logical inputs) propagated.  Replaces sd_compiler.circuit_matrix (scipy expm of the full n x n generator per
displacement) in the plot-data builders: same numbers (self-test against expm below), ~50x faster."""
import numpy as np
from scipy.linalg import expm

_EIG = {}


def amp(g):
    a = g["amplitude"]
    return complex(a["re"], a["im"]) if isinstance(a, dict) else complex(a[0], a[1])


def propagate(gl, n, cols):
    """First `cols` columns of the circuit at n Fock levels; SNAP phases beyond the stored ones are 0."""
    if n not in _EIG:
        A = np.diag(np.sqrt(np.arange(1, n)), 1).astype(complex)
        lam, W = np.linalg.eigh(1j * (A.conj().T - A)); _EIG[n] = (lam, W, W.conj().T, np.arange(n))
    lam, W, Wd, nn = _EIG[n]
    M = np.eye(n, dtype=complex)[:, :cols]
    for g in gl:
        if g["type"] == "snap":
            ph = np.zeros(n); p = np.asarray(g["phases"], float)[:n]; ph[:len(p)] = p
            M = np.exp(1j * ph)[:, None] * M
        else:
            x = amp(g); r, phi = abs(x), np.angle(x); e = np.exp(1j * phi * nn)[:, None]
            M = e * (W @ (np.exp(-1j * r * lam)[:, None] * (Wd @ (e.conj() * M))))
    return M


def _selftest():
    rng = np.random.default_rng(0); n = 40; A = np.diag(np.sqrt(np.arange(1, n)), 1).astype(complex)
    gl, Mref = [], np.eye(n, dtype=complex)
    for _ in range(4):
        x = complex(*rng.normal(0, 0.7, 2)); ph = rng.uniform(0, 2 * np.pi, 35)
        gl += [{"type": "disp", "amplitude": {"re": x.real, "im": x.imag}}, {"type": "snap", "phases": ph.tolist()}]
        Mref = expm(x * A.conj().T - np.conj(x) * A) @ Mref; P = np.zeros(n); P[:35] = ph; Mref = np.exp(1j * P)[:, None] * Mref
    err = np.abs(propagate(gl, n, 27) - Mref[:, :27]).max()
    assert err < 1e-10, err


_selftest()

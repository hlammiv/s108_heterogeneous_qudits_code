"""Cavity photon loss on compiled SNAP-displacement circuits (round 19).

Each layer is D(alpha_k) followed by S(theta_k).  Photon loss with rate kappa acts for the whole layer time t_L,
split as loss(t_L/2) S loss(t_L/2) around the SNAP (the displacement, ~50 ns, is taken as instantaneous).
The loss over a time t is the exact amplitude-damping channel with gamma = 1 - exp(-kappa t),
K_k = sum_n sqrt(C(n,k)) (1-gamma)^{(n-k)/2} gamma^{k/2} |n-k><n|.
We evolve the Choi state of the 27 logical levels (cavity truncated at NC Fock levels) and report the process
fidelity F = <Phi_T| rho |Phi_T> to the target T, with T the 27x27 target embedded in the cavity.
Not modelled: transmon decay and dephasing during the SNAP, cavity dephasing, self-Kerr.
Output: analysis/lindblad_loss.csv and a printed table of the effective error per layer
p_eff = -ln(F/F_0)/N, compared with kappa t_L <n>, where <n> is the mean photon number during the circuit.
Run from s108_qudits:  python3 analysis/lindblad_loss.py"""
import json, math, pathlib
import numpy as np
from scipy.linalg import expm

ROOT = pathlib.Path(__file__).resolve().parents[1]
CIRC = ROOT / "recompile_joint" / "circuits"
NC, D = 64, 27
KT = [0.0, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3]           # kappa * t_L
CASES = [("uconj", 20), ("uconj", 24), ("MP", 24), ("MP", 44), ("inv27", 30)]
a = np.diag(np.sqrt(np.arange(1, NC)), 1).astype(complex)
nop = np.arange(NC)


def kraus(gamma, kmax=10):
    Ks = []
    for k in range(kmax + 1):
        K = np.zeros((NC, NC))
        for n in range(k, NC):
            K[n - k, n] = math.sqrt(math.comb(n, k)) * (1 - gamma) ** ((n - k) / 2) * gamma ** (k / 2)
        if np.abs(K).max() < 1e-14: break
        Ks.append(K)
    S = sum(K.T @ K for K in Ks)
    assert np.allclose(S, np.eye(NC), atol=1e-10), "Kraus truncation"
    return Ks


def load(piece, L):
    return json.load(open(CIRC / piece / f"L{L}.json"))["gates"]


def target(piece):
    t = json.load(open(CIRC / piece / f"target_{piece}.json"))
    return np.array(t["real"]) + 1j * np.array(t["imag"])


def run(gates, T, kt):
    # Choi state rho[(c,r),(c',r')], c cavity (NC), r reference (D); stored as array (NC, D, NC, D)
    rho = np.zeros((NC, D, NC, D), complex)
    for i in range(D):
        for j in range(D):
            rho[i, i, j, j] = 1 / D
    Ks = kraus(1 - math.exp(-kt / 2)) if kt > 0 else None
    op = lambda M, r: np.einsum("ab,bjcl,dc->ajdl", M, r, M.conj(), optimize=True)
    def loss(r):
        return r if Ks is None else sum(op(K.astype(complex), r) for K in Ks)
    nbar, nl = [], 0
    for g in gates:
        if g["type"] == "snap":
            ph = np.zeros(NC); m = min(NC, len(g["phases"])); ph[:m] = g["phases"][:m]
            if nl == 0:                                  # initial SNAP: no loss window before the first layer
                rho = op(np.diag(np.exp(1j * ph)), rho)
            else:
                rho = loss(op(np.diag(np.exp(1j * ph)), loss(rho)))
            nbar.append(np.einsum("ajaj,a->", rho, nop).real)
        else:
            x = complex(g["amplitude"]["re"], g["amplitude"]["im"]); nl += 1
            rho = op(expm(x * a.conj().T - np.conj(x) * a), rho)
    Te = np.zeros((NC, D), complex); Te[:D] = T
    phi = Te / math.sqrt(D)                              # |Phi_T> = (T (x) 1)|Phi>, as (NC, D)
    F = np.einsum("aj,ajbl,bl->", phi.conj(), rho, phi).real
    return F, nl, float(np.mean(nbar[1:]))


rows = []
print(f"{'piece':6} {'N':>3} {'kappa t_L':>9} {'1-F':>10} {'p_eff':>10} {'<n>':>6} {'p_eff/(kt<n>)':>13}")
for piece, L in CASES:
    gates = load(piece, L); T = target(piece); F0 = None
    for kt in KT:
        F, N, nb = run(gates, T, kt)
        if kt == 0: F0 = F
        pe = -math.log(F / F0) / N if kt > 0 else 0.0
        rows.append(dict(piece=piece, N=N, kappa_tL=kt, F=F, one_minus_F=1 - F, p_eff=pe, nbar=nb))
        print(f"{piece:6} {N:3d} {kt:9.0e} {1-F:10.3e} {pe:10.3e} {nb:6.2f} {pe/(kt*nb) if kt else float('nan'):13.3f}", flush=True)
import csv
with open(ROOT / "analysis" / "lindblad_loss.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

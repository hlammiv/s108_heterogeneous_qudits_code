"""Levenberg-Marquardt polish (round 12): re-optimize the best stored circuit of (PIECE, L) with LM.
usage: python lm_polish.py PIECE L [--N 64] [--minutes 8] [--outdir results_lm] [--src params.npy]
Source: the stored circuit of (PIECE, L) with the best F120 over results*/ (not results_bench, results_diag, results_lm).
Residual (V - e^{i phi} [T; 0]) / sqrt(27 nb) over all N rows of every block, so |R|^2 = 2(1 - |ov|) = 1 - F to leading
order, leakage out of the 27 levels included; no wall term (N = 64 agrees with 120 and 200 levels, checked on MP L76).
Analytic Jacobian (one forward, one backward sweep), step d = -(J^T J + mu)^-1 J^T R, mu adapted (/3 on success, x4 on
failure). Hardware model as everywhere: real displacements, SNAP phases on the 35 levels of Denis's model only.
Benchmark (MP L76, 15 min, results_bench): L-BFGS 4.6e-6, L-BFGS maxcor 100 7.2e-7, trust-krylov 1.0e-5, LM 9.6e-9.
--pad (round 13): seed from the best stored circuit of any shallower depth, padded with identity layers, so the
result is never worse than that circuit (results_lm2).
Writes OUTDIR/PIECE_L{L}_lm.json (+ _params.npy) with F35/F120 from circuit_io.evaluate and the LM history."""
import argparse, glob, json, os, time
import numpy as np
from targets import TARGETS
from circuit_io import N_PHYS, D, ann, evaluate

ap = argparse.ArgumentParser()
ap.add_argument("piece"); ap.add_argument("L", type=int)
ap.add_argument("--N", type=int, default=64); ap.add_argument("--minutes", type=float, default=8)
ap.add_argument("--outdir", default="results_lm"); ap.add_argument("--src", default=None)
ap.add_argument("--pad", action="store_true", help="seed from the best stored circuit at any depth < L, padded with D(0) S(0) layers")
a = ap.parse_args()
T = np.stack(TARGETS[a.piece]).astype(complex); nb = len(T); L = a.L; N = a.N; t0 = time.time()

Lsrc = L
if a.pad:   # round 13: fix depths that are worse than a shallower circuit of the same piece
    cands = []
    for f in glob.glob(f"results*/{a.piece}_L*.json"):
        if f.split("/")[0] in ("results_bench", "results_diag"): continue
        r = json.load(open(f)); pf = f.replace(".json", "_params.npy")
        if "F120" in r and r.get("L", L) < L and os.path.exists(pf): cands.append((r["F120"], r["L"], pf))
    if not cands: raise SystemExit(f"no shallower circuit for {a.piece} L={L}")
    F0, Lsrc, a.src = max(cands)
elif a.src is None:
    cands = []
    for f in glob.glob(f"results*/{a.piece}_L{L}_*.json"):
        if f.split("/")[0] in ("results_bench", "results_diag", "results_lm"): continue
        r = json.load(open(f)); pf = f.replace(".json", "_params.npy")
        if "F120" in r and os.path.exists(pf): cands.append((r["F120"], pf))
    if not cands: raise SystemExit(f"no stored circuit for {a.piece} L={L}")
    F0, a.src = max(cands)
p = np.load(a.src)
if Lsrc < L:   # identity padding: S D(0) S(0) ... leaves the circuit unchanged; small noise on the new entries breaks the symmetry
    rng = np.random.default_rng(L); k = L - Lsrc
    th0 = p[Lsrc:].reshape(Lsrc + 1, nb, N_PHYS)
    p = np.concatenate([p[:Lsrc], 1e-3 * rng.standard_normal(k),
                        np.concatenate([th0, 1e-3 * rng.standard_normal((k, nb, N_PHYS))]).ravel()])

G = (ann(N).conj().T - ann(N)).real                       # D(r) = exp(r G), G = a^dag - a
lam, W = np.linalg.eigh(1j * G); Wd = W.conj().T
Dr = lambda r: (W * np.exp(-1j * r * lam)) @ Wd
s = np.sqrt(D * nb); Tp = np.concatenate([T, np.zeros((nb, N - D, D))], axis=1)
npar = L + (L + 1) * nb * N_PHYS


def residual(p, phi, jac=False):
    r = p[:L]; th = np.concatenate([p[L:].reshape(L + 1, nb, N_PHYS), np.zeros((L + 1, nb, N - N_PHYS))], axis=2)
    Ds = [Dr(x) for x in r]
    R = np.zeros((nb, N, D), complex); J = np.zeros((nb, N, D, npar + 1), complex) if jac else None
    for b in range(nb):
        X = [np.exp(1j * th[0, b])[:, None] * np.eye(N, D, dtype=complex)]; Y = [None]
        for l in range(1, L + 1):
            Y.append(Ds[l - 1] @ X[-1]); X.append(np.exp(1j * th[l, b])[:, None] * Y[-1])
        R[b] = (X[L] - np.exp(1j * phi) * Tp[b]) / s
        if not jac: continue
        B = np.eye(N, dtype=complex)
        for l in range(L, -1, -1):
            col = L + (l * nb + b) * N_PHYS
            J[b, :, :, col:col + N_PHYS] = 1j * np.einsum("in,nj->ijn", B[:, :N_PHYS], X[l][:N_PHYS]) / s
            if l == 0: break
            Bs = B * np.exp(1j * th[l, b])[None, :]
            J[b, :, :, l - 1] += Bs @ G @ Y[l] / s
            B = Bs @ Ds[l - 1]
        J[b, :, :, -1] = -1j * np.exp(1j * phi) * Tp[b] / s
    Rv = np.concatenate([R.real.ravel(), R.imag.ravel()])
    if not jac: return Rv
    Jr = J.reshape(nb * N * D, npar + 1)
    return Rv, np.concatenate([Jr.real, Jr.imag])


Rc = (lambda v: v[:len(v) // 2] + 1j * v[len(v) // 2:])(residual(p, 0.0))
phi = float(np.angle(np.sum(np.conj(Tp).ravel() * (Rc * s + Tp.ravel()))))
R, J = residual(p, phi, True); cost = cost0 = float(R @ R); mu = 1e-6; it = 0; hist = [(0.0, cost)]
while time.time() - t0 < 60 * a.minutes and cost > 1e-11 and mu < 1e8:
    A = J.T @ J; A[np.diag_indices_from(A)] += mu
    try:
        d = -np.linalg.solve(A, J.T @ R)
    except np.linalg.LinAlgError:
        mu *= 10; continue
    pn, phin = p + d[:-1], phi + d[-1]; Rn = residual(pn, phin); cn = float(Rn @ Rn); it += 1
    if cn < cost:
        p, phi, cost = pn, phin, cn; mu = max(mu / 3, 1e-15); R, J = residual(p, phi, True)
        hist.append((time.time() - t0, cost))
    else:
        mu *= 4
res = dict(piece=a.piece, L=L, src=a.src, L_src=Lsrc, stage="lm", N_loss=N, iters=it, mu_end=mu, cost_start=cost0, cost_end=cost,
           hist=hist[::max(1, len(hist) // 40)])
for n in (N_PHYS, N, 120):
    F, lk, Fl = evaluate(p, list(T), L, n); res[f"F{n}"] = F; res[f"leak{n}"] = lk; res[f"Flin{n}"] = Fl
res["elapsed"] = time.time() - t0
os.makedirs(a.outdir, exist_ok=True); tag = f"{a.outdir}/{a.piece}_L{L}_lm"
np.save(tag + "_params.npy", p); json.dump(res, open(tag + ".json", "w"), indent=1)
print(f"DONE {a.piece}_L{L}_lm |R|^2 {cost0:.2e} -> {1 - res['F120']:.3e} (1-F{N} {1 - res[f'F{N}']:.3e}) "
      f"it={it} t={res['elapsed']:.0f}s", flush=True)

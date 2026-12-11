"""Optimizer benchmark for the SNAP/displacement compiler (does the slow L-BFGS descent come from conditioning?).
usage: python bench_opt.py PIECE L SRC MODE [--minutes 20] [--N 56]
  lbfgs10  : L-BFGS-B, maxcor 10 (as grow48.py), loss 1 - F(N) + 0.01 wall (dualcomp)
  lbfgs100 : the same with maxcor 100
  tr       : scipy trust-krylov (Newton, exact Hessian-vector products by jax) on the same loss
  lm       : Levenberg-Marquardt on the residual (V - e^{i phi} [T; 0])/sqrt(27 nb), all N rows (so leakage out of the
             27 levels counts at first order, |R|^2 = 2(1 - |ov|)); no wall term, use N = 64;
             analytic Jacobian from one forward and one backward sweep, step -J^T (J J^T + mu)^-1 R.
Logs (seconds, 1-F(N), 1-F(120)) and writes results_bench/PIECE_L{L}_{MODE}.json (+ _params.npy)."""
import argparse, json, os, time
import numpy as np
import dualcomp
from targets import TARGETS
from circuit_io import N_PHYS, D, ann

ap = argparse.ArgumentParser()
ap.add_argument("piece"); ap.add_argument("L", type=int); ap.add_argument("src"); ap.add_argument("mode")
ap.add_argument("--minutes", type=float, default=20); ap.add_argument("--N", type=int, default=56)
a = ap.parse_args()
T = np.stack(TARGETS[a.piece]); nb = len(T); L = a.L; N = a.N
p0 = np.load(a.src); t0 = time.time(); tmax = 60 * a.minutes
ev = dualcomp.DualCompiler(list(T), L, dims=[N, 120], lam_wall=0.0)
log = []


def record(p, tag=""):
    f = 1 - np.array(ev.fids(p)); log.append((time.time() - t0, float(f[0]), float(f[1])))
    print(f"t={log[-1][0]:7.1f}s  1-F({N})={f[0]:.3e}  1-F(120)={f[1]:.3e} {tag}", flush=True)


record(p0, "start")


class Out(Exception):
    pass


if a.mode in ("lbfgs10", "lbfgs100", "tr"):
    import jax, jax.numpy as jnp
    c = dualcomp.DualCompiler(list(T), L, dims=[N], lam_wall=0.01)
    fg = lambda x: (lambda v, g: (float(v), np.array(g, dtype=np.float64)))(*c.vg(jnp.array(x)))
    last = [time.time()]; best = [p0]

    def cb(x, *_):
        best[0] = np.array(x)
        if time.time() - last[0] > 30: record(x); last[0] = time.time()
        if time.time() - t0 > tmax: raise StopIteration

    if a.mode == "tr":
        hvp = jax.jit(lambda x, v: jax.jvp(jax.grad(c.loss), (x,), (v,))[1])
        try:
            dualcomp.minimize(fg, p0, jac=True, hessp=lambda x, v: np.array(hvp(jnp.array(x), jnp.array(v))),
                              method="trust-krylov", callback=cb, options={"maxiter": 10 ** 6, "gtol": 1e-14})
        except StopIteration:
            pass
    else:
        mc = 10 if a.mode == "lbfgs10" else 100
        try:
            dualcomp.minimize(fg, p0, jac=True, method="L-BFGS-B", callback=cb,
                              options={"maxiter": 10 ** 7, "maxfun": 10 ** 7, "ftol": 1e-18, "gtol": 1e-14, "maxcor": mc})
        except StopIteration:
            pass
    p = best[0]

elif a.mode == "lm":
    G = (ann(N).conj().T - ann(N)).real                       # a^dag - a (real antisymmetric), D(r) = exp(r G)
    lam, W = np.linalg.eigh(1j * G); Wd = W.conj().T
    Dr = lambda r: (W * np.exp(-1j * r * lam)) @ Wd
    s = np.sqrt(D * nb); Tc = T.astype(complex)
    Tp = np.concatenate([Tc, np.zeros((nb, N - D, D))], axis=1)            # target padded to N rows
    npar = L + (L + 1) * nb * N_PHYS

    def phases(th):  # (L+1, nb, 35) -> (L+1, nb, N), zero above the SNAP range
        return np.concatenate([th, np.zeros((L + 1, nb, N - N_PHYS))], axis=2)

    def residual(p, phi, jac=False):
        r, th = p[:L], phases(p[L:].reshape(L + 1, nb, N_PHYS))
        Ds = [Dr(x) for x in r]
        R = np.zeros((nb, N, D), complex)
        J = np.zeros((nb, N, D, npar + 1), complex) if jac else None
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

    # Jacobian check against finite differences on a few columns
    p = p0.copy()
    Rv = residual(p, 0.0); Rc = Rv[:len(Rv) // 2] + 1j * Rv[len(Rv) // 2:]
    phi = float(np.angle(np.sum(np.conj(Tp).ravel() * (Rc * s + Tp.ravel()))))
    R, J = residual(p, phi, True); rng = np.random.default_rng(0)
    for k in list(rng.integers(0, L, 2)) + list(rng.integers(L, npar, 3)) + [npar]:
        h = 1e-6; pp = p.copy(); ph = phi
        if k < npar: pp[k] += h
        else: ph += h
        fd = (residual(pp, ph) - R) / h; err = np.abs(fd - J[:, k]).max() / max(np.abs(J[:, k]).max(), 1e-12)
        print(f"  jac check col {k}: rel err {err:.1e}", flush=True); assert err < 1e-4
    mu = 1e-6; cost = R @ R; it = 0; last = time.time()
    while time.time() - t0 < tmax:
        A = J.T @ J; A[np.diag_indices_from(A)] += mu          # parameter-side normal equations (npar+1 square)
        try:
            d = -np.linalg.solve(A, J.T @ R)
        except np.linalg.LinAlgError:
            mu *= 10; continue
        pn, phin = p + d[:-1], phi + d[-1]
        Rn = residual(pn, phin); cn = Rn @ Rn; it += 1
        if cn < cost:
            p, phi = pn, phin; mu = max(mu / 3, 1e-15); R, J = residual(p, phi, True); cost = cn
        else:
            mu *= 4
        if time.time() - last > 30 or it < 5:
            record(p, f"it={it} mu={mu:.1e} |R|^2={cost:.3e}"); last = time.time()
        if mu > 1e8: break
else:
    raise SystemExit("unknown mode")

record(p, "final")
os.makedirs("results_bench", exist_ok=True); tag = f"results_bench/{a.piece}_L{L}_{a.mode}"
np.save(tag + "_params.npy", p)
json.dump(dict(piece=a.piece, L=L, src=a.src, mode=a.mode, N=N, log=log), open(tag + ".json", "w"), indent=1)
print("DONE", a.mode, log[-1], flush=True)

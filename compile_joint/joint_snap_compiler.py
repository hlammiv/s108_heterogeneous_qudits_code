"""
Joint-SNAP + displacement variational compiler.

Ansatz on (mode a, Fock-truncated to N_a = d_a + n_guard) x (mode b, d_b levels):

    U = S(theta_L) D(alpha_L) ... S(theta_1) D(alpha_1) S(theta_0)

  * D(alpha) = exp(alpha a^dag - alpha^* a) acts on mode a only, identical for every b.
  * S(theta) = diag(exp(i theta_{n_a, b})) is a joint SNAP (one transmon dispersively
    coupled to both cavities).

U = sum_b |b><b| (x) U_b; every U_b is a single-mode SNAP/D circuit with the SAME
displacements and b-dependent SNAP phases.  n_ctrl = 1 is the ordinary single-mode
compiler (VariationalCompiler / GuardLevelCompiler of snap_displacement_compiler.py).

Implementation notes
--------------------
* D(r e^{i phi}) = R(phi) D(r) R(-phi) with R(phi) = exp(i phi n_a) diagonal and
  b-independent, so R(+-phi) can be absorbed into the neighbouring (joint) SNAPs.
  Hence real displacements r_l lose no generality; complex_disp=True keeps the
  phase explicitly (gives identical expressivity, used only as a check).
* D(r) = exp(r (a^dag - a)) is evaluated exactly in the N_a-dim truncated space via a
  single eigendecomposition of the Hermitian i(a^dag - a) = W diag(lam) W^dag:
  D(r) = W diag(exp(-i r lam)) W^dag.
* Optimiser is the one of snap_displacement_compiler.VariationalCompiler: Adam
  (here jitted with lax.scan, cosine-decayed LR, vmapped over a batch of random
  restarts) followed by scipy L-BFGS polish on the best restarts.
* Truncation-wall penalty: with a hard Fock cutoff the optimiser learns to bounce
  population off level N_a-1, which is unphysical (fidelity collapses when the same
  circuit is evaluated with more levels).  The loss therefore adds
  lam_wall * sum_layers (population in the top k_wall levels)/D, and every result is
  re-evaluated with N_a + 30 levels (F_check), which is the number to trust.
* Loss = 1 - |Tr(P T^dag U P)|^2 / D^2 on the d_a*d_b logical subspace (P projects onto
  n_a < d_a).  Leakage into guard levels makes P U P non-unitary and so counts as error.
  Reported fidelity: F = |Tr(P T^dag U P)| / D  (D = d_a * d_b), and F_sq = F^2.
"""
import os
import time
from typing import Dict, List, Optional

import numpy as np
from scipy.linalg import expm as scipy_expm
from scipy.optimize import minimize as sp_minimize

os.environ.setdefault("JAX_ENABLE_X64", "1")
import jax
jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp

from snap_displacement_compiler import _annihilation_np


def _disp_eig(N):
    a = _annihilation_np(N)
    H = 1j * (a.conj().T - a)          # Hermitian;  a^dag - a = -i H
    lam, W = np.linalg.eigh(H)
    return lam, W                       # D(r) = W exp(-i r lam) W^dag


class JointSnapVariationalCompiler:
    def __init__(self, d_a: int = 27, n_guard: int = 6, n_ctrl: int = 4,
                 n_layers: int = 40, adam_iters: int = 4000, lbfgs_iters: int = 4000,
                 lr: float = 0.02, n_restarts: int = 16, batch: int = 8,
                 n_polish: int = 4, init_r: float = 0.6, complex_disp: bool = False,
                 lam_wall: float = 1.0, k_wall: int = 2,
                 seed: int = 0, verbose: bool = True):
        self.d_a, self.n_guard, self.n_ctrl = d_a, n_guard, n_ctrl
        self.N = d_a + n_guard
        self.L = n_layers
        self.adam_iters, self.lbfgs_iters, self.lr = adam_iters, lbfgs_iters, lr
        self.n_restarts, self.batch, self.n_polish = n_restarts, batch, n_polish
        self.init_r, self.complex_disp = init_r, complex_disp
        self.seed, self.verbose = seed, verbose
        self.lam_wall, self.k_wall = lam_wall, k_wall
        self.nd = 2 if complex_disp else 1
        self.n_params = self.L * self.nd + (self.L + 1) * n_ctrl * self.N

    # -- parameter layout -------------------------------------------------
    def unpack(self, p):
        L, nd = self.L, self.nd
        disp = p[:L * nd].reshape(L, nd)
        th = p[L * nd:].reshape(L + 1, self.n_ctrl, self.N)
        return disp, th

    def _build(self, targets):
        N, d, nc = self.N, self.d_a, self.n_ctrl
        lam, W = _disp_eig(N)
        lam = jnp.array(lam); W = jnp.array(W); Wd = W.conj().T
        nvec = jnp.arange(N, dtype=jnp.float64)
        T = jnp.array(np.stack(targets))           # (nc, d, d)
        Dnorm = d * nc
        cplx = self.complex_disp

        kw = self.k_wall

        def forward(p):
            disp, th = self.unpack(p)
            V0 = jnp.zeros((nc, N, d), dtype=jnp.complex128)
            V0 = V0.at[:, jnp.arange(d), jnp.arange(d)].set(jnp.exp(1j * th[0][:, :d]))

            def step(V, xs):
                dl, tl = xs
                r = dl[0]
                if cplx:
                    ph = jnp.exp(1j * dl[1] * nvec)[None, :, None]
                    V = jnp.conj(ph) * V
                X = jnp.einsum("ij,bjk->bik", Wd, V)
                X = jnp.exp(-1j * r * lam)[None, :, None] * X
                V = jnp.einsum("ij,bjk->bik", W, X)
                if cplx:
                    V = ph * V
                V = jnp.exp(1j * tl)[:, :, None] * V
                wall = jnp.sum(jnp.abs(V[:, N - kw:, :]) ** 2) if kw > 0 else 0.0
                return V, wall

            V, walls = jax.lax.scan(step, V0, (disp, th[1:]))
            return jnp.sum(jnp.conj(T) * V[:, :d, :]) / Dnorm, jnp.sum(walls) / Dnorm

        def overlap(p):
            return forward(p)[0]

        lam_wall = self.lam_wall

        def loss(p):
            ov, wall = forward(p)
            return 1.0 - jnp.abs(ov) ** 2 + lam_wall * wall

        vg = jax.value_and_grad(loss)
        self._loss_vg = jax.jit(vg)
        self._overlap = jax.jit(overlap)

        lr0, n_it = self.lr, self.adam_iters

        def adam_run(p0):
            def body(carry, i):
                p, m, v = carry
                val, g = vg(p)
                t = i + 1.0
                lr = lr0 * 0.5 * (1 + jnp.cos(jnp.pi * i / n_it)) + 1e-4
                m = 0.9 * m + 0.1 * g
                v = 0.999 * v + 0.001 * g * g
                mh = m / (1 - 0.9 ** t); vh = v / (1 - 0.999 ** t)
                p = p - lr * mh / (jnp.sqrt(vh) + 1e-10)
                return (p, m, v), val
            z = jnp.zeros_like(p0)
            (p, _, _), hist = jax.lax.scan(body, (p0, z, z),
                                           jnp.arange(n_it, dtype=jnp.float64))
            return p, loss(p), hist[::max(1, n_it // 20)]
        self._adam_batch = jax.jit(jax.vmap(adam_run))

    def _init_batch(self, rng, B):
        L, nd = self.L, self.nd
        P = np.empty((B, self.n_params))
        for k in range(B):
            disp = np.zeros((L, nd))
            disp[:, 0] = rng.normal(0, self.init_r, L)
            if nd == 2:
                disp[:, 1] = rng.uniform(0, 2 * np.pi, L)
            th = rng.uniform(0, 2 * np.pi, (L + 1) * self.n_ctrl * self.N)
            P[k] = np.concatenate([disp.ravel(), th])
        return jnp.array(P)

    def compile(self, targets: List[np.ndarray]) -> Dict:
        assert len(targets) == self.n_ctrl
        t0 = time.time()
        self._build(targets)
        rng = np.random.default_rng(self.seed)
        results = []
        n_done = 0
        while n_done < self.n_restarts:
            B = min(self.batch, self.n_restarts - n_done)
            P0 = self._init_batch(rng, B)
            P, losses, hist = self._adam_batch(P0)
            P = np.array(P); losses = np.array(losses)
            for k in range(B):
                results.append((float(losses[k]), P[k]))
            if self.verbose:
                print(f"  adam batch {n_done}-{n_done+B-1}: 1-Fsq = "
                      + " ".join(f"{x:.2e}" for x in losses), flush=True)
            n_done += B
        results.sort(key=lambda x: x[0])
        adam_losses = [r[0] for r in results]

        def fn(p):
            val, g = self._loss_vg(jnp.array(p))
            return float(val), np.array(g, dtype=np.float64)

        best = None
        for k in range(min(self.n_polish, len(results))):
            res = sp_minimize(fn, results[k][1], jac=True, method="L-BFGS-B",
                              options={"maxiter": self.lbfgs_iters, "maxfun": 2 * self.lbfgs_iters,
                                       "ftol": 1e-16, "gtol": 1e-12})
            if self.verbose:
                print(f"  lbfgs on restart rank {k}: {results[k][0]:.3e} -> {res.fun:.3e}",
                      flush=True)
            if best is None or res.fun < best[0]:
                best = (float(res.fun), res.x)
        p = best[1]
        F = float(abs(self._overlap(jnp.array(p))))
        out = dict(F=F, F_sq=F ** 2, params=p, adam_losses=adam_losses,
                   elapsed=time.time() - t0)
        out.update(self.diagnostics(p, targets))
        return out

    # -- diagnostics ------------------------------------------------------
    def circuit_blocks(self, p, N_eval: Optional[int] = None):
        """Full (N_eval x N_eval) matrices U_b, using exact truncated expm in N_eval
        dims.  SNAP phases on levels >= N are set to zero."""
        N = self.N
        Ne = N if N_eval is None else N_eval
        a = _annihilation_np(Ne)
        disp, th = self.unpack(np.asarray(p))
        nvec = np.arange(Ne)
        Ds = []
        for l in range(self.L):
            r = disp[l, 0]
            D = scipy_expm(r * (a.conj().T - a))
            if self.complex_disp:
                R = np.diag(np.exp(1j * disp[l, 1] * nvec))
                D = R @ D @ R.conj().T
            Ds.append(D)
        blocks = []
        for b in range(self.n_ctrl):
            def S(l):
                ph = np.zeros(Ne); ph[:min(N, Ne)] = th[l, b, :min(N, Ne)]
                return np.exp(1j * ph)
            U = np.diag(S(0))
            for l in range(self.L):
                U = S(l + 1)[:, None] * (Ds[l] @ U)
            blocks.append(U)
        return blocks

    def diagnostics(self, p, targets, extra_levels: int = 30):
        d = self.d_a; Dn = d * self.n_ctrl
        out = {}
        for tag, Ne in (("trunc", self.N), ("check", self.N + extra_levels)):
            Us = self.circuit_blocks(p, Ne)
            ov = sum(np.sum(np.conj(T) * U[:d, :d]) for T, U in zip(targets, Us)) / Dn
            # leakage: population leaving the logical subspace, averaged over inputs
            leak = 1 - np.mean([np.sum(abs(U[:d, :d]) ** 2) / d for U in Us])
            out[f"F_{tag}"] = float(abs(ov))
            out[f"leak_{tag}"] = float(leak)
        disp, _ = self.unpack(np.asarray(p))
        out["max_r"] = float(np.max(abs(disp[:, 0])))
        return out

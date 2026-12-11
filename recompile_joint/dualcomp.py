"""Multi-restart joint-SNAP/displacement compiler scored in Denis's model.

Circuit (Denis's gate list): S(th_0) D(r_1) S(th_1) ... D(r_L) S(th_L), real r_l, SNAP phases on the
N_PHYS = 35 levels of his GuardLevelCompiler (27 + 8 guards).  Joint pieces: same D for all b, SNAP phases
th_{l,b,n} depend on b (U = sum_b |b><b| (x) U_b).

F_his(N) = (|sum_b Tr(T_b^dag U_b^(N)[:27,:27])| / (27 nb))^2 with U^(N) the same circuit built in an
N-level Fock space (SNAP phases 0 on levels >= 35).  N = 35 is Denis's model; N > 35 is the physical check.

Loss = sum_{N in DIMS} (1 - F_his(N)) + lam_wall * sum_layers pop(top k_wall levels of max(DIMS)) / (27 nb)
       [+ lam_mid * sum_layers pop(levels >= mid_from of max(DIMS)) / (27 nb), polish stage only].
Optimizing at 35 alone lets the optimizer bounce population off level 34 (see review/adversarial/conj_trap,
eval_joint.txt); requiring the same circuit to be good at 35 and at a larger dimension removes that.
"""
import os
os.environ.setdefault("JAX_ENABLE_X64", "1")
import numpy as np
import jax
jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp
from scipy.optimize import minimize
from circuit_io import N_PHYS, D, ann, evaluate, to_denis_json  # noqa: F401


class DualCompiler:
    def __init__(self, targets, L, dims=(35, 64), lam_wall=1.0, k_wall=4, lam_mid=0.0, mid_from=33):
        self.T = np.stack(targets); self.nb = len(targets); self.L = L
        self.dims, self.lam_wall, self.k_wall = tuple(dims), lam_wall, k_wall
        self.lam_mid, self.mid_from = lam_mid, mid_from
        self.n_params = L + (L + 1) * self.nb * N_PHYS
        self._build()

    def unpack(self, p):
        L = self.L
        return p[:L], p[L:].reshape(L + 1, self.nb, N_PHYS)

    def _build(self):
        T = jnp.array(self.T); nb = self.nb; Dn = D * nb
        eig = {}
        for N in self.dims:
            a = ann(N); lam, W = np.linalg.eigh(1j * (a.conj().T - a))   # a^dag - a = -i H
            eig[N] = (jnp.array(lam), jnp.array(W))
        Nmax = max(self.dims); kw = self.k_wall; mf = self.mid_from

        def fwd(p, N):
            r, th = self.unpack(p)
            lam, W = eig[N]; Wd = W.conj().T
            thp = jnp.concatenate([th, jnp.zeros((self.L + 1, nb, N - N_PHYS))], axis=2) if N > N_PHYS else th
            V0 = jnp.zeros((nb, N, D), complex).at[:, jnp.arange(D), jnp.arange(D)].set(jnp.exp(1j * thp[0][:, :D]))

            def step(V, xs):
                rl, tl = xs
                X = jnp.einsum("ij,bjk->bik", Wd, V)
                X = jnp.exp(-1j * rl * lam)[None, :, None] * X
                V = jnp.einsum("ij,bjk->bik", W, X)
                V = jnp.exp(1j * tl)[:, :, None] * V
                return V, (jnp.sum(jnp.abs(V[:, N - kw:, :]) ** 2), jnp.sum(jnp.abs(V[:, mf:, :]) ** 2))
            V, (walls, mids) = jax.lax.scan(step, V0, (r, thp[1:]))
            ov = jnp.sum(jnp.conj(T) * V[:, :D, :]) / Dn
            return jnp.abs(ov) ** 2, jnp.sum(walls) / Dn, jnp.sum(mids) / Dn

        def loss(p):
            tot = 0.0
            for N in self.dims:
                F, wall, mid = fwd(p, N)
                tot = tot + 1.0 - F
                if N == Nmax: tot = tot + self.lam_wall * wall + self.lam_mid * mid
            return tot

        self.loss = jax.jit(loss)
        self.vg = jax.jit(jax.value_and_grad(loss))
        self.fids = jax.jit(lambda p: jnp.array([fwd(p, N)[0] for N in self.dims]))

    def adam(self, p0, iters=1500, lr0=0.02):
        vg = jax.value_and_grad(self.loss)

        def body(c, i):
            p, m, v = c
            val, g = vg(p)
            lr = lr0 * 0.5 * (1 + jnp.cos(jnp.pi * i / iters)) + 1e-4
            m = 0.9 * m + 0.1 * g; v = 0.999 * v + 0.001 * g * g
            t = i + 1.0
            p = p - lr * (m / (1 - 0.9 ** t)) / (jnp.sqrt(v / (1 - 0.999 ** t)) + 1e-10)
            return (p, m, v), val
        z = jnp.zeros_like(p0)
        (p, _, _), hist = jax.jit(lambda p0: jax.lax.scan(body, (p0, z, z), jnp.arange(iters, dtype=jnp.float64)))(p0)
        return np.array(p), np.array(hist)

    def lbfgs(self, p, iters=3000):
        f = lambda x: (lambda v, g: (float(v), np.array(g, dtype=np.float64)))(*self.vg(jnp.array(x)))
        res = minimize(f, p, jac=True, method="L-BFGS-B",
                       options={"maxiter": iters, "maxfun": 2 * iters, "ftol": 1e-16, "gtol": 1e-12})
        return res.x, float(res.fun)

    def init(self, seed, init_r=0.6):
        rng = np.random.default_rng(seed)
        return np.concatenate([rng.normal(0, init_r, self.L),
                               rng.uniform(0, 2 * np.pi, (self.L + 1) * self.nb * N_PHYS)])



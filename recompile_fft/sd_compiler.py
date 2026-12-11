"""
SNAP-Displacement Compiler for SU(N)
=====================================
Compiles an arbitrary SU(N) unitary into a sequence of SNAP and Displacement
gates. Three compilation strategies are provided:

  ┌─────────────────┬────────────────────────────────────────────────────────┐
  │ Strategy        │ Description                                            │
  ├─────────────────┼────────────────────────────────────────────────────────┤
  │ 'analytic'      │ Reck-Zeilinger → N(N-1)/2 Givens rotations, each      │
  │                 │ compiled to a SNAP-Disp-SNAP sandwich + local refine.  │
  │                 │ Gate count: O(N²). Best for N ≤ 6.                    │
  ├─────────────────┼────────────────────────────────────────────────────────┤
  │ 'variational'   │ Fixed-depth alternating SNAP/Disp layers optimised     │
  │                 │ with Adam + L-BFGS. Uses JAX autodiff for fast exact   │
  │                 │ gradients. Gate count: O(N). Best for N ≤ 16.         │
  ├─────────────────┼────────────────────────────────────────────────────────┤
  │ 'layerwise'     │ Layer-by-layer greedy growth: adds one Disp+SNAP at a  │
  │                 │ time, optimising after each addition to avoid barren    │
  │                 │ plateaus. Final L-BFGS polish. Scales to SU(32)+.      │
  └─────────────────┴────────────────────────────────────────────────────────┘

Gate definitions
----------------
  SNAP(θ):  S = diag(e^{iθ_0}, ..., e^{iθ_{N-1}})
              Selective Number-state Arbitrary Phase gate. Applies independent
              phases to each Fock basis state. N free real parameters.

  Disp(ξ):  D(ξ) = exp(ξ a† - ξ* a),  ξ ∈ ℂ
              Displacement in the N-dimensional truncated Fock space.
              a = Σ_{n=0}^{N-2} √(n+1) |n⟩⟨n+1| is the truncated ladder op.
              2 free real parameters (Re ξ, Im ξ).

Circuit layout (all strategies)
--------------------------------
  SNAP_0 · Disp_0 · SNAP_1 · Disp_1 · ... · SNAP_{L-1} · Disp_{L-1} · SNAP_L

  State |ψ⟩ → SNAP_0 |ψ⟩ → Disp_0 SNAP_0 |ψ⟩ → ...

Parameter count
---------------
  (L+1) × N  (SNAP phases)  +  L × 2  (displacement amplitudes)
  For SU(N):  need L ≳ N(N-1)/(N+2) ≈ N layers for full expressibility.

Requirements
------------
  numpy, scipy, jax  (pip install jax[cpu])
  JAX is used for exact reverse-mode autodiff gradients.
  Set JAX_ENABLE_X64=1 or call jax.config.update('jax_enable_x64', True)
  for double-precision arithmetic (required for high fidelity).

Quick start
-----------
  from snap_displacement_compiler import SnapDispCompiler, random_su

  U = random_su(32, seed=0)
  compiler = SnapDispCompiler(method='layerwise')
  gates, info = compiler.compile(U)
  compiler.print_circuit(gates)
  print(info)
"""

# ── stdlib ──────────────────────────────────────────────────────────────────
import os
import time
import warnings
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

# ── numerics ────────────────────────────────────────────────────────────────
import numpy as np
from scipy.linalg import expm as scipy_expm
from scipy.optimize import minimize as sp_minimize

# ── JAX (required for variational + layerwise) ───────────────────────────────
os.environ.setdefault("JAX_ENABLE_X64", "1")
try:
    import jax
    jax.config.update("jax_enable_x64", True)
    import jax.numpy as jnp
    from jax import jit, value_and_grad
    _JAX_AVAILABLE = True
except ImportError:
    _JAX_AVAILABLE = False
    warnings.warn(
        "JAX not found. Install with `pip install jax[cpu]`. "
        "Only the 'analytic' compiler will be available.",
        ImportWarning,
    )


# ============================================================================
#  Gate dataclasses
# ============================================================================

@dataclass
class SnapGate:
    """
    SNAP gate — diagonal unitary.
    S|j⟩ = e^{iθ_j}|j⟩
    """
    phases: np.ndarray   # shape (N,), real

    @property
    def dim(self) -> int:
        return len(self.phases)

    def matrix(self) -> np.ndarray:
        return np.diag(np.exp(1j * self.phases))

    def __repr__(self) -> str:
        return f"SNAP(θ={np.round(self.phases, 4)})"


@dataclass
class DisplacementGate:
    """
    Truncated-Fock displacement gate.
    D(ξ) = exp(ξ a† - ξ* a)
    """
    amplitude: complex
    dim: int

    def matrix(self) -> np.ndarray:
        a = _annihilation_np(self.dim)
        G = self.amplitude * a.conj().T - np.conj(self.amplitude) * a
        return scipy_expm(G)

    def __repr__(self) -> str:
        xi = self.amplitude
        return f"Disp(ξ={xi.real:+.4f}{xi.imag:+.4f}j)"


Gate = SnapGate | DisplacementGate


# ============================================================================
#  Shared utilities
# ============================================================================

def _annihilation_np(N: int) -> np.ndarray:
    """Truncated annihilation operator, NumPy."""
    return np.diag(np.sqrt(np.arange(1, N, dtype=float)), k=1).astype(complex)


def random_su(N: int, seed: int = None) -> np.ndarray:
    """Return a Haar-random SU(N) matrix."""
    rng = np.random.default_rng(seed)
    A = rng.standard_normal((N, N)) + 1j * rng.standard_normal((N, N))
    Q, R = np.linalg.qr(A)
    Q *= np.sign(np.diag(R))
    Q /= np.linalg.det(Q) ** (1.0 / N)
    return Q


def is_unitary(U: np.ndarray, tol: float = 1e-8) -> bool:
    N = U.shape[0]
    return np.allclose(U @ U.conj().T, np.eye(N), atol=tol)


def gate_fidelity(U: np.ndarray, V: np.ndarray) -> float:
    """Average gate fidelity |Tr(U† V)|² / N²."""
    N = U.shape[0]
    return (np.abs(np.trace(U.conj().T @ V)) / N) ** 2


def circuit_matrix(gates: List[Gate]) -> np.ndarray:
    """Evaluate the full circuit (gates[0] applied first to state)."""
    N = gates[0].dim
    U = np.eye(N, dtype=complex)
    for g in gates:
        U = g.matrix() @ U
    return U


def _merge_snaps(gates: List[Gate]) -> List[Gate]:
    """Merge adjacent SNAP gates by summing their phase vectors."""
    merged: List[Gate] = []
    for g in gates:
        if merged and isinstance(g, SnapGate) and isinstance(merged[-1], SnapGate):
            merged[-1] = SnapGate(phases=merged[-1].phases + g.phases)
        else:
            merged.append(g)
    return merged


def fix_global_phase(gates: List[Gate]) -> List[Gate]:
    """
    Correct the residual global phase so that det(circuit) = 1 (SU(N)).

    After variational optimisation the compiled circuit V satisfies
        V = e^{iφ} U
    for some residual scalar phase φ, because the phase-blind infidelity
    |Tr(U†V)|²/N² treats e^{iφ}U and U as identical.

    This is harmless for an isolated qudit, but becomes a physically
    observable relative phase when this gate is part of a larger circuit
    (controlled operations, entangled registers, etc.).

    Fix (exact, free):
        φ  = angle(det(V)) / N
        θ_j → θ_j - φ  for all j in SNAP_0

    Since det(diag(e^{iθ})) = e^{i·Σθ_j}, subtracting φ from every phase
    of the first SNAP shifts det(V) by e^{-iφN}, yielding det(V_new) = 1.

    Parameters
    ----------
    gates : compiled gate list

    Returns
    -------
    gates : new list with SNAP_0 phases corrected (input is not mutated)
    """
    gates = list(gates)   # shallow copy — don't mutate caller's list
    V   = circuit_matrix(gates)
    N   = V.shape[0]
    phi = np.angle(np.linalg.det(V)) / N

    first_snap_idx = next(i for i, g in enumerate(gates) if isinstance(g, SnapGate))
    old = gates[first_snap_idx]
    gates[first_snap_idx] = SnapGate(phases=old.phases - phi)
    return gates


# ============================================================================
#  Reck-Zeilinger decomposition
# ============================================================================

def reck_decomposition(U: np.ndarray) -> Tuple[List[Tuple], np.ndarray]:
    """
    Decompose U ∈ U(N) into Givens rotations via column nulling.

    Returns
    -------
    givens_list : [(j, k, theta, phi), ...]
        U = G_0 · G_1 · ... · G_{last} · SNAP(diag_phases)
        Each G_i is a Givens rotation in the (j, k) subspace.
    diag_phases : ndarray (N,)
        Residual diagonal phases after all rotations.
    """
    N = U.shape[0]
    V = U.copy()
    givens_rev = []

    for col in range(N - 1):
        for row in range(N - 1, col, -1):
            j, k = row - 1, row
            a, b = V[j, col], V[k, col]
            if abs(b) < 1e-14:
                continue
            theta = np.arctan2(abs(b), abs(a) + 1e-300)
            phi = np.angle(b) - np.angle(a) if abs(a) > 1e-14 else np.angle(b)
            G = np.eye(N, dtype=complex)
            c, s = np.cos(theta), np.sin(theta)
            G[j, j] = c;                  G[j, k] = np.exp( 1j * phi) * s
            G[k, j] = -np.exp(-1j * phi) * s;  G[k, k] = c
            V = G.conj().T @ V
            givens_rev.append((j, k, theta, phi))

    return list(reversed(givens_rev)), np.angle(np.diag(V))


# ============================================================================
#  Analytic compiler  (Reck + SNAP-Disp-SNAP per Givens + local refine)
# ============================================================================

def _compile_givens_analytic(N: int, j: int, k: int,
                              theta: float, phi: float) -> List[Gate]:
    """
    Compile G_{jk}(θ,φ) → SNAP · Disp(iξ) · SNAP.

    The pre-SNAP removes the off-diagonal phase φ, reducing G to a real
    rotation. A purely imaginary displacement D(iξ) then generates
    cos/sin mixing between Fock levels j and k.  ξ is found numerically.
    The post-SNAP corrects residual diagonal phases from the truncated ladder.
    """
    a_op = _annihilation_np(N)
    generator = 1j * (a_op.conj().T - a_op)  # anti-Hermitian, generates real rotations

    # Pre-SNAP: strip the phase φ
    pre = np.zeros(N)
    pre[j] = -phi / 2.0
    pre[k] =  phi / 2.0

    # Find ξ such that exp(ξ * generator)[j,k] ≈ sin θ
    if abs(theta) < 1e-10:
        xi_r = 0.0
    else:
        def residual(xi_r_val):
            D = scipy_expm(xi_r_val * generator)
            return (abs(D[j, j]) - abs(np.cos(theta))) ** 2 + \
                   (abs(D[j, k]) - abs(np.sin(theta))) ** 2

        from scipy.optimize import minimize_scalar
        res = minimize_scalar(residual, bounds=(-np.pi, np.pi), method="bounded")
        xi_r = float(res.x)

    D_mat = scipy_expm(xi_r * generator)

    # Post-SNAP: correct residual phases
    post = np.zeros(N)
    if abs(D_mat[j, j]) > 1e-10:
        post[j] =  phi / 2.0 - np.angle(D_mat[j, j])
    if abs(D_mat[k, k]) > 1e-10:
        post[k] = -phi / 2.0 - np.angle(D_mat[k, k])

    return [
        SnapGate(phases=pre),
        DisplacementGate(amplitude=1j * xi_r, dim=N),
        SnapGate(phases=post),
    ]


def _refine_analytic(gates: List[Gate], target: np.ndarray,
                     max_iter: int = 800) -> List[Gate]:
    """Local L-BFGS refinement of an existing gate list."""
    N = target.shape[0]
    a_op = _annihilation_np(N)

    # Pack all parameters into a single real vector
    def pack(gs):
        parts = []
        for g in gs:
            if isinstance(g, SnapGate):
                parts.append(g.phases)
            else:
                parts.append(np.array([g.amplitude.real, g.amplitude.imag]))
        return np.concatenate(parts)

    def unpack(params, template):
        result, idx = [], 0
        for g in template:
            if isinstance(g, SnapGate):
                N_ = len(g.phases)
                result.append(SnapGate(phases=params[idx:idx + N_].copy()))
                idx += N_
            else:
                result.append(DisplacementGate(
                    amplitude=complex(params[idx], params[idx + 1]),
                    dim=g.dim))
                idx += 2
        return result

    def loss_and_grad(params):
        gs = unpack(params, gates)
        V = circuit_matrix(gs)
        f = 1.0 - gate_fidelity(target, V)
        # Numerical gradient (fast enough for small N)
        g = np.zeros_like(params)
        eps = 1e-5
        for i in range(len(params)):
            p2 = params.copy(); p2[i] += eps
            g[i] = (1.0 - gate_fidelity(target, circuit_matrix(unpack(p2, gates))) - f) / eps
        return f, g

    p0 = pack(gates)
    res = sp_minimize(loss_and_grad, p0, jac=True, method="L-BFGS-B",
                      options={"maxiter": max_iter, "ftol": 1e-20, "gtol": 1e-10})
    return unpack(res.x, gates)


class AnalyticCompiler:
    """Reck decomposition + SNAP-Disp-SNAP per Givens rotation."""

    def compile(self, U: np.ndarray,
                refine: bool = True) -> Tuple[List[Gate], Dict[str, Any]]:
        U = np.array(U, dtype=complex)
        N = U.shape[0]
        phase = np.angle(np.linalg.det(U)) / N
        U_su = U * np.exp(-1j * phase)

        givens_list, diag_phases = reck_decomposition(U_su)

        gates: List[Gate] = []
        for j, k, theta, phi in givens_list:
            gates.extend(_compile_givens_analytic(N, j, k, theta, phi))
        gates.append(SnapGate(phases=diag_phases))
        gates = _merge_snaps(gates)

        if refine:
            gates = _refine_analytic(gates, U)

        gates = fix_global_phase(gates)
        fid = gate_fidelity(U, circuit_matrix(gates))
        det_err = abs(np.linalg.det(circuit_matrix(gates)) - 1.0)
        return gates, {
            "method": "analytic" + ("+refine" if refine else ""),
            "total_gates": len(gates),
            "snap_gates": sum(1 for g in gates if isinstance(g, SnapGate)),
            "displacement_gates": sum(1 for g in gates if isinstance(g, DisplacementGate)),
            "fidelity": fid,
            "det_error": det_err,
        }


# ============================================================================
#  JAX-based circuit builder (shared by Variational and Layerwise)
# ============================================================================

def _build_jax_circuit(N: int, L: int):
    """
    Return JIT-compiled (value, gradient) function for the L-layer circuit.

    Parameters layout:
      params[0 : N]                  → SNAP_0 phases
      params[N + l*(N+2)]            → Re(ξ_l)   displacement l
      params[N + l*(N+2) + 1]        → Im(ξ_l)
      params[N + l*(N+2) + 2 : +N]  → SNAP_{l+1} phases
    """
    if not _JAX_AVAILABLE:
        raise RuntimeError("JAX is required for variational/layerwise compilation.")

    a_jax = jnp.array(_annihilation_np(N))
    adag_jax = a_jax.conj().T

    def circuit(params):
        U = jnp.diag(jnp.exp(1j * params[:N]))
        stride = N + 2
        for l in range(L):
            base = N + l * stride
            xi = params[base] + 1j * params[base + 1]
            G = xi * adag_jax - jnp.conj(xi) * a_jax
            D = jax.scipy.linalg.expm(G)
            S = jnp.diag(jnp.exp(1j * params[base + 2: base + 2 + N]))
            U = S @ D @ U
        return U

    def infidelity(params, target):
        V = circuit(params)
        return 1.0 - (jnp.abs(jnp.trace(target.conj().T @ V)) / N) ** 2

    return jit(value_and_grad(infidelity))


def _params_to_gates(params: np.ndarray, N: int, L: int) -> List[Gate]:
    """Convert parameter vector to a list of Gate objects."""
    gates: List[Gate] = [SnapGate(phases=np.array(params[:N]))]
    stride = N + 2
    for l in range(L):
        base = N + l * stride
        gates.append(DisplacementGate(
            amplitude=complex(params[base], params[base + 1]), dim=N))
        gates.append(SnapGate(phases=np.array(params[base + 2: base + 2 + N])))
    return gates


def _adam_step(params, grads, state, lr=0.02, b1=0.9, b2=0.999, eps=1e-8):
    """One Adam update. state = (m, v, t)."""
    m, v, t = state
    t = t + 1
    m = b1 * m + (1 - b1) * grads
    v = b2 * v + (1 - b2) * grads ** 2
    m_hat = m / (1 - b1 ** t)
    v_hat = v / (1 - b2 ** t)
    params = params - lr * m_hat / (jnp.sqrt(v_hat) + eps)
    return params, (m, v, t)


def _lbfgs_polish(f_grad_jax, params_np: np.ndarray,
                  target_jax, max_iter: int = 2000) -> Tuple[np.ndarray, float]:
    """L-BFGS polish using JAX gradients wrapped for scipy."""
    def scipy_fn(p):
        pj = jnp.array(p)
        val, g = f_grad_jax(pj, target_jax)
        return float(val), np.array(g, dtype=np.float64)

    res = sp_minimize(scipy_fn, params_np, jac=True, method="L-BFGS-B",
                      options={"maxiter": max_iter, "ftol": 1e-20, "gtol": 1e-12})
    return res.x, res.fun


# ============================================================================
#  Variational compiler  (fixed-depth, Adam + L-BFGS)
# ============================================================================

class VariationalCompiler:
    """
    Directly optimise L alternating SNAP/Disp layers with Adam + L-BFGS.

    Best for N ≤ ~16. For larger N use LayerwiseCompiler.
    """

    def __init__(
        self,
        n_layers: Optional[int] = None,
        adam_iters: int = 1000,
        lbfgs_iters: int = 2000,
        lr: float = 0.02,
        n_restarts: int = 2,
        seed: int = 0,
        verbose: bool = False,
    ):
        self.n_layers = n_layers
        self.adam_iters = adam_iters
        self.lbfgs_iters = lbfgs_iters
        self.lr = lr
        self.n_restarts = n_restarts
        self.seed = seed
        self.verbose = verbose

    def _auto_layers(self, N: int) -> int:
        # Enough layers to cover all SU(N) degrees of freedom with margin
        dof = N * N - 1
        params_per_layer = N + 2
        return max(int(np.ceil(dof / params_per_layer)) + N // 2, 4)

    def compile(self, U: np.ndarray) -> Tuple[List[Gate], Dict[str, Any]]:
        U = np.array(U, dtype=complex)
        N = U.shape[0]
        L = self.n_layers if self.n_layers is not None else self._auto_layers(N)
        n_params = N + L * (N + 2)

        target_jax = jnp.array(U)
        f_grad = _build_jax_circuit(N, L)
        key = jax.random.PRNGKey(self.seed)

        best_params, best_loss = None, np.inf

        for restart in range(self.n_restarts):
            key, subkey = jax.random.split(key)
            params = jax.random.normal(subkey, (n_params,), dtype=jnp.float64) * 0.3

            # Adam warm-up
            m = jnp.zeros(n_params, dtype=jnp.float64)
            v = jnp.zeros(n_params, dtype=jnp.float64)
            t = jnp.array(0, dtype=jnp.float64)
            for i in range(self.adam_iters):
                val, g = f_grad(params, target_jax)
                params, (m, v, t) = _adam_step(params, g, (m, v, t), lr=self.lr)
                if self.verbose and i % 200 == 0:
                    print(f"    [restart {restart}] Adam iter {i:4d}: "
                          f"infidelity={float(val):.6f}")

            # L-BFGS polish
            params_np, loss_val = _lbfgs_polish(
                f_grad, np.array(params), target_jax, self.lbfgs_iters)

            if loss_val < best_loss:
                best_loss, best_params = loss_val, params_np

        gates = _params_to_gates(best_params, N, L)
        gates = fix_global_phase(gates)
        fid = 1.0 - best_loss
        det_err = abs(np.linalg.det(circuit_matrix(gates)) - 1.0)
        return gates, {
            "method": "variational",
            "n_layers": L,
            "n_params": n_params,
            "total_gates": len(gates),
            "snap_gates": L + 1,
            "displacement_gates": L,
            "fidelity": fid,
            "det_error": det_err,
            "converged": fid > 0.999,
        }


# ============================================================================
#  Layerwise compiler  (greedy growth, scales to SU(32)+)
# ============================================================================

class LayerwiseCompiler:
    """
    Layer-by-layer greedy circuit growth.

    Algorithm
    ---------
    1. Start with a single SNAP_0 (L=0).
    2. Append one Disp + SNAP block (L → L+1), initialised near zero.
    3. Run a short Adam optimisation on the now-L-layer circuit.
    4. Repeat until target depth L_max is reached.
    5. Final heavy Adam + L-BFGS polish for high-fidelity convergence.

    This avoids barren plateaus: at each growth step the new layer is a
    small perturbation of the identity, so gradients through the existing
    layers remain informative.

    Scaling
    -------
    SU(N) needs approximately N layers (each with 1 displacement).
    SU(32): ~40 layers, ~1400 parameters, ~5-10 min on CPU.
    """

    def __init__(
        self,
        n_layers: Optional[int] = None,
        iters_per_layer: int = 150,
        final_adam_iters: int = 2000,
        lbfgs_iters: int = 3000,
        lr_grow: float = 0.02,
        lr_final: float = 0.01,
        init_scale: float = 0.05,
        seed: int = 0,
        verbose: bool = True,
    ):
        self.n_layers = n_layers
        self.iters_per_layer = iters_per_layer
        self.final_adam_iters = final_adam_iters
        self.lbfgs_iters = lbfgs_iters
        self.lr_grow = lr_grow
        self.lr_final = lr_final
        self.init_scale = init_scale
        self.seed = seed
        self.verbose = verbose

    def _auto_layers(self, N: int) -> int:
        # Conservative: a bit more than N layers for reliable convergence
        return max(N + N // 2, 8)

    def compile(self, U: np.ndarray) -> Tuple[List[Gate], Dict[str, Any]]:
        if not _JAX_AVAILABLE:
            raise RuntimeError("JAX required for layerwise compilation.")

        U = np.array(U, dtype=complex)
        N = U.shape[0]
        L_max = self.n_layers if self.n_layers is not None else self._auto_layers(N)
        target_jax = jnp.array(U)

        key = jax.random.PRNGKey(self.seed)
        t_start = time.time()

        # ── Phase 1: greedy layer growth ───────────────────────────────────
        key, sk = jax.random.split(key)
        # Start: just SNAP_0 (no displacements yet, L=0)
        params = jax.random.normal(sk, (N,), dtype=jnp.float64) * self.init_scale
        m = jnp.zeros_like(params)
        v = jnp.zeros_like(params)
        t_adam = jnp.array(0, dtype=jnp.float64)

        if self.verbose:
            print(f"\n  [Layerwise] SU({N}), target layers={L_max}")
            print(f"  {'Layer':>6}  {'Infidelity':>12}  {'Elapsed':>8}")

        for L in range(1, L_max + 1):
            # Append new Disp + SNAP block near identity
            key, k_d, k_s = jax.random.split(key, 3)
            new_block = jnp.concatenate([
                jax.random.normal(k_d, (2,),  dtype=jnp.float64) * self.init_scale,
                jax.random.normal(k_s, (N,), dtype=jnp.float64) * self.init_scale,
            ])
            params = jnp.concatenate([params, new_block])
            # Extend momentum buffers
            m = jnp.concatenate([m, jnp.zeros(N + 2, dtype=jnp.float64)])
            v = jnp.concatenate([v, jnp.zeros(N + 2, dtype=jnp.float64)])

            f_grad = _build_jax_circuit(N, L)

            for _ in range(self.iters_per_layer):
                val, g = f_grad(params, target_jax)
                params, (m, v, t_adam) = _adam_step(
                    params, g, (m, v, t_adam), lr=self.lr_grow)

            if self.verbose:
                elapsed = time.time() - t_start
                print(f"  {L:>6}  {float(val):>12.6f}  {elapsed:>7.1f}s")

        # ── Phase 2: heavy Adam ────────────────────────────────────────────
        if self.verbose:
            print(f"\n  Final Adam ({self.final_adam_iters} iters)...")

        f_grad_final = _build_jax_circuit(N, L_max)
        for i in range(self.final_adam_iters):
            val, g = f_grad_final(params, target_jax)
            # Cosine-decay learning rate
            lr_i = self.lr_final * (1 + np.cos(np.pi * i / self.final_adam_iters)) / 2
            params, (m, v, t_adam) = _adam_step(
                params, g, (m, v, t_adam), lr=float(lr_i))
            if self.verbose and i % 500 == 0:
                print(f"    Adam {i:5d}: infidelity={float(val):.8f}")

        # ── Phase 3: L-BFGS polish ─────────────────────────────────────────
        if self.verbose:
            print(f"\n  L-BFGS polish ({self.lbfgs_iters} iters)...")

        params_np, final_loss = _lbfgs_polish(
            f_grad_final, np.array(params), target_jax, self.lbfgs_iters)

        elapsed = time.time() - t_start
        if self.verbose:
            print(f"\n  Done. Fidelity={1-final_loss:.8f}  Total time={elapsed:.1f}s")

        gates = _params_to_gates(params_np, N, L_max)
        gates = fix_global_phase(gates)
        fid = 1.0 - final_loss
        det_err = abs(np.linalg.det(circuit_matrix(gates)) - 1.0)
        n_params = N + L_max * (N + 2)
        return gates, {
            "method": "layerwise",
            "n_layers": L_max,
            "n_params": n_params,
            "total_gates": len(gates),
            "snap_gates": L_max + 1,
            "displacement_gates": L_max,
            "fidelity": fid,
            "det_error": det_err,
            "converged": fid > 0.999,
            "elapsed_sec": elapsed,
        }


# ============================================================================
#  Guard-level compiler  (physically faithful, leakage-suppressed)
# ============================================================================

class GuardLevelCompiler:
    """
    Physically faithful compiler that explicitly models leakage out of the
    computational subspace and suppresses it during optimisation.

    Motivation
    ----------
    The other compilers (variational, layerwise) model displacements using a
    truncated N-dimensional annihilation operator.  The resulting circuit
    matrices are unitary on C^N, but the physical displacement operator lives
    in an infinite-dimensional Fock space.  For large displacement amplitudes
    the truncated and true operators diverge — population leaks into Fock
    levels |N>, |N+1>, ... beyond the computational subspace.

    When the compiled gate is embedded in a larger circuit (entangled qudits,
    controlled operations) this leakage becomes a real physical error.

    Guard-level approach
    --------------------
    Compile in an extended space of dimension N_phys = N + k, where the k
    extra "guard" levels play three roles:

      1. Leakage detection: the circuit is evaluated on N_phys levels, so
         any displacement amplitude large enough to push population into
         |N>, ..., |N+k-1> is visible in the loss.

      2. Leakage suppression: the loss includes a penalty term
             lam_leak * ||V[N:, :N]||^2_F
         (Frobenius norm of the off-diagonal block that maps computational
         states into guard levels).  This directly penalises leakage.

      3. Amplitude regularisation: an additional term
             lam_amp * sum_l |xi_l|^2
         biases the optimiser toward small amplitudes, where the physical
         and model displacements agree best.

    The target is U_phys = block_diag(U, I_k): act as U on the computational
    levels and as identity on the guard levels.  After optimisation only the
    N x N computational block is returned as the gate sequence.

    Implementation
    --------------
    Uses jax.lax.scan for the circuit loop, which compiles to O(1) XLA ops
    regardless of depth L.  This avoids the memory explosion that occurs when
    unrolling deep loops with jit for large N_phys.

    The optimisation follows the same layerwise-growth + Adam + L-BFGS
    schedule as LayerwiseCompiler, but with the extended loss.

    Parameters
    ----------
    n_guard : int
        Number of guard levels k (default: max(N//2, 4)).
        More guard levels → more faithful leakage model but larger matrices.
    lam_leak : float
        Weight of leakage penalty in loss (default 2.0).
    lam_amp : float
        Weight of amplitude regularisation (default 0.02).
        Penalises large |xi| to keep displacements physically realistic.
    n_layers : int or None
        Number of Disp+SNAP layers.  None → auto (N + N//2).
    iters_per_layer : int
        Adam steps per growth stage (default 150).
    final_adam_iters : int
        Heavy Adam passes after full growth (default 2000).
    lbfgs_iters : int
        L-BFGS polish steps (default 2000).
    lr_grow / lr_final : float
        Adam learning rates for growth and refinement phases.
    seed : int
        JAX random seed.
    verbose : bool
        Print per-layer progress.
    """

    def __init__(
        self,
        n_guard: Optional[int] = None,
        lam_leak: float = 2.0,
        lam_amp: float = 0.02,
        n_layers: Optional[int] = None,
        iters_per_layer: int = 150,
        final_adam_iters: int = 2000,
        lbfgs_iters: int = 2000,
        lr_grow: float = 0.015,
        lr_final: float = 0.008,
        init_scale: float = 0.02,
        seed: int = 0,
        verbose: bool = True,
    ):
        self.n_guard = n_guard
        self.lam_leak = lam_leak
        self.lam_amp = lam_amp
        self.n_layers = n_layers
        self.iters_per_layer = iters_per_layer
        self.final_adam_iters = final_adam_iters
        self.lbfgs_iters = lbfgs_iters
        self.lr_grow = lr_grow
        self.lr_final = lr_final
        self.init_scale = init_scale
        self.seed = seed
        self.verbose = verbose

    def _auto_guard(self, N: int) -> int:
        return max(N // 2, 4)

    def _auto_layers(self, N: int) -> int:
        return max(N + N // 2, 8)

    def _build_fns(self, N: int, N_phys: int, L: int,
                   lam_leak: float, lam_amp: float,
                   target_N_jax):
        """
        Build (circuit_fn, f_grad) for given L and loss weights.
        Uses jax.lax.scan so XLA program size is O(1) in L.
        Cached by (N_phys, L, lam_leak, lam_amp).

        Parameter layout:
          params[:N_phys]              → initial SNAP phases (length N_phys)
          params[N_phys:].reshape(L, N_phys+2):
            layer_params[l, 0]         → Re(xi_l)
            layer_params[l, 1]         → Im(xi_l)
            layer_params[l, 2:]        → SNAP_{l+1} phases (length N_phys)
        """
        a_jax = jnp.array(_annihilation_np(N_phys))
        adag_jax = a_jax.conj().T

        def step(V, lp):
            xi = lp[0] + 1j * lp[1]
            G = xi * adag_jax - jnp.conj(xi) * a_jax
            D = jax.scipy.linalg.expm(G)
            S = jnp.diag(jnp.exp(1j * lp[2:]))
            return S @ D @ V, lp[0] ** 2 + lp[1] ** 2

        def circuit(params):
            init_snap = params[:N_phys]
            lp = params[N_phys:].reshape(L, N_phys + 2)
            V0 = jnp.diag(jnp.exp(1j * init_snap))
            V, _ = jax.lax.scan(step, V0, lp)
            return V

        def loss(params):
            init_snap = params[:N_phys]
            lp = params[N_phys:].reshape(L, N_phys + 2)
            V0 = jnp.diag(jnp.exp(1j * init_snap))
            V, amp_sqs = jax.lax.scan(step, V0, lp)
            Vc = V[:N, :N]
            infid = 1.0 - (jnp.abs(jnp.trace(target_N_jax.conj().T @ Vc)) / N) ** 2
            leakage = jnp.sum(jnp.abs(V[N:, :N]) ** 2)
            amp_reg = jnp.sum(amp_sqs)
            return infid + lam_leak * leakage + lam_amp * amp_reg

        f_grad = jit(value_and_grad(loss))
        # Warmup compile
        p0 = jnp.zeros(N_phys + L * (N_phys + 2), dtype=jnp.float64) + 0.01
        f_grad(p0)
        return circuit, f_grad

    def compile(self, U: np.ndarray) -> Tuple[List[Gate], Dict[str, Any]]:
        if not _JAX_AVAILABLE:
            raise RuntimeError("JAX required for GuardLevelCompiler.")

        U = np.array(U, dtype=complex)
        N = U.shape[0]
        k = self.n_guard if self.n_guard is not None else self._auto_guard(N)
        N_phys = N + k
        L_max = self.n_layers if self.n_layers is not None else self._auto_layers(N)
        target_N_jax = jnp.array(U)

        key = jax.random.PRNGKey(self.seed)
        t_start = time.time()

        if self.verbose:
            print(f"\n  [GuardLevel] SU({N}), guard={k}, N_phys={N_phys}, "
                  f"layers={L_max}")
            print(f"  lam_leak={self.lam_leak}, lam_amp={self.lam_amp}")
            print(f"  {'Layer':>6}  {'Infidelity':>12}  {'Leakage':>12}  "
                  f"{'Max|ξ|':>8}  {'Elapsed':>8}")

        # ── Phase 1: greedy layer growth ───────────────────────────────────
        # Cache of compiled functions keyed by L
        _fn_cache: Dict[int, Tuple] = {}

        def get_fns(L, lam_leak, lam_amp):
            cache_key = (L, lam_leak, lam_amp)
            if cache_key not in _fn_cache:
                _fn_cache.clear()   # recompile_fft patch: keep only one compiled fn (memory); numerics unchanged
                _fn_cache[cache_key] = self._build_fns(
                    N, N_phys, L, lam_leak, lam_amp, target_N_jax)
            return _fn_cache[cache_key]

        key, sk = jax.random.split(key)
        params = jax.random.normal(sk, (N_phys,), dtype=jnp.float64) * self.init_scale
        m = jnp.zeros_like(params)
        v = jnp.zeros_like(params)
        t_adam = jnp.array(0, dtype=jnp.float64)

        for L in range(1, L_max + 1):
            key, k_d, k_s = jax.random.split(key, 3)
            new_block = jnp.concatenate([
                jax.random.normal(k_d, (2,),     dtype=jnp.float64) * self.init_scale,
                jax.random.normal(k_s, (N_phys,), dtype=jnp.float64) * self.init_scale,
            ])
            params  = jnp.concatenate([params, new_block])
            m = jnp.concatenate([m, jnp.zeros(N_phys + 2, dtype=jnp.float64)])
            v = jnp.concatenate([v, jnp.zeros(N_phys + 2, dtype=jnp.float64)])

            _, f_grad = get_fns(L, self.lam_leak, self.lam_amp)
            for _ in range(self.iters_per_layer):
                val, g = f_grad(params)
                params, (m, v, t_adam) = _adam_step(
                    params, g, (m, v, t_adam), lr=self.lr_grow)

            if self.verbose:
                circ_fn, _ = get_fns(L, 0, 0)
                V_np = np.array(circ_fn(params))
                infid = 1 - (abs(np.trace(U.conj().T @ V_np[:N, :N])) / N) ** 2
                leak  = np.linalg.norm(V_np[N:, :N]) ** 2
                lp_np = np.array(params[N_phys:]).reshape(L, N_phys + 2)
                max_xi = float(np.max(np.sqrt(lp_np[:, 0]**2 + lp_np[:, 1]**2)))
                elapsed = time.time() - t_start
                print(f"  {L:>6}  {infid:>12.6f}  {leak:>12.6f}  "
                      f"{max_xi:>8.4f}  {elapsed:>7.1f}s")

        # ── Phase 2: heavy Adam with cosine-decay LR ───────────────────────
        if self.verbose:
            print(f"\n  Final Adam ({self.final_adam_iters} iters)...")

        _, f_grad_final = get_fns(L_max, self.lam_leak, self.lam_amp * 0.25)
        for i in range(self.final_adam_iters):
            val, g = f_grad_final(params)
            lr_i = self.lr_final * (1 + np.cos(np.pi * i / self.final_adam_iters)) / 2
            params, (m, v, t_adam) = _adam_step(
                params, g, (m, v, t_adam), lr=float(lr_i))
            if self.verbose and i % 500 == 0:
                print(f"    Adam {i:5d}: loss={float(val):.8f}")

        # ── Phase 3: L-BFGS on pure infidelity (no leakage penalty) ────────
        if self.verbose:
            print(f"\n  L-BFGS polish ({self.lbfgs_iters} iters, pure infidelity)...")

        circ_fn_final, f_grad_pure = get_fns(L_max, 0.0, 0.0)

        def scipy_fn(p):
            pj = jnp.array(p)
            val, g = f_grad_pure(pj)
            return float(val), np.array(g, dtype=np.float64)

        res = sp_minimize(scipy_fn, np.array(params), jac=True, method="L-BFGS-B",
                          options={"maxiter": self.lbfgs_iters,
                                   "ftol": 1e-20, "gtol": 1e-12})
        params_np = res.x

        # ── Extract computational block and build gate list ────────────────
        V_phys = np.array(circ_fn_final(jnp.array(params_np)))
        V_comp = V_phys[:N, :N]   # N×N computational block

        fid    = (abs(np.trace(U.conj().T @ V_comp)) / N) ** 2
        leakage = np.linalg.norm(V_phys[N:, :N]) ** 2
        lp_np  = params_np[N_phys:].reshape(L_max, N_phys + 2)
        xis    = np.sqrt(lp_np[:, 0]**2 + lp_np[:, 1]**2)

        # Build gate list: SNAP phases are N_phys-dimensional internally,
        # but gates act on the N-dimensional computational subspace.
        # We return the full N_phys-dimensional gates so that circuit_matrix()
        # reproduces V_phys.  The computational block is V_phys[:N,:N].
        # Users who want only the computational action should call
        # circuit_matrix(gates)[:N, :N].
        init_snap = params_np[:N_phys]
        gates: List[Gate] = [SnapGate(phases=init_snap)]
        for l in range(L_max):
            lp = lp_np[l]
            gates.append(DisplacementGate(
                amplitude=complex(lp[0], lp[1]), dim=N_phys))
            gates.append(SnapGate(phases=lp[2:]))

        # Global phase correction: drive det(V_comp) → 1.
        # det(V_comp) = e^{iφN} so φ = angle(det(V_comp))/N.
        # Subtracting φ from every one of the N_phys phases of SNAP_0
        # shifts det(V_phys) by e^{-iφ·N_phys} and det(V_comp) by e^{-iφN}.
        # We only want to shift det(V_comp), so subtract φ from only the
        # first N phases (computational) and leave guard phases unchanged.
        phi = np.angle(np.linalg.det(V_comp)) / N
        corrected_phases = gates[0].phases.copy()
        corrected_phases[:N] -= phi
        gates[0] = SnapGate(phases=corrected_phases)

        # Recompute after phase fix
        V_phys2 = circuit_matrix(gates)
        V_comp2 = V_phys2[:N, :N]
        fid2    = (abs(np.trace(U.conj().T @ V_comp2)) / N) ** 2
        det_err = abs(np.linalg.det(V_comp2) - 1.0)
        leakage2 = np.linalg.norm(V_phys2[N:, :N]) ** 2

        elapsed = time.time() - t_start
        if self.verbose:
            print(f"\n  Done. Fidelity={fid2:.8f}  Leakage={leakage2:.2e}  "
                  f"Max|ξ|={xis.max():.4f}  Time={elapsed:.1f}s")

        return gates, {
            "method":              "guard_level",
            "n_guard":             k,
            "N_phys":              N_phys,
            "n_layers":            L_max,
            "n_params":            len(params_np),
            "total_gates":         len(gates),
            "snap_gates":          L_max + 1,
            "displacement_gates":  L_max,
            "fidelity":            fid2,
            "det_error":           det_err,
            "leakage":             leakage2,
            "max_xi":              float(xis.max()),
            "mean_xi":             float(xis.mean()),
            "converged":           fid2 > 0.999 and leakage2 < 1e-3,
            "elapsed_sec":         elapsed,
        }


# ============================================================================
#  Unified interface
# ============================================================================

class SnapDispCompiler:
    """
    Unified SNAP-Displacement compiler for SU(N).

    Parameters
    ----------
    method : 'auto' | 'analytic' | 'variational' | 'layerwise' | 'guard_level'
        auto        → analytic (N ≤ 5), variational (N ≤ 12), layerwise (N > 12)
        analytic    → Reck + SNAP-Disp-SNAP + local refine. Fast, O(N²) gates.
        variational → Fixed-depth Adam+LBFGS. High fidelity for N ≤ 16.
        layerwise   → Greedy growth + Adam+LBFGS. Scales to SU(32)+.
        guard_level → Like layerwise but compiles in N+k dimensional space,
                      explicitly penalising leakage into the k guard levels.
                      Use when the compiled gate will be embedded in a larger
                      circuit (entangled registers, controlled operations).
    **kwargs : forwarded to the chosen compiler class.
    """

    def __init__(self, method: str = "auto", **kwargs):
        self.method = method
        self.kwargs = kwargs

    def compile(self, U: np.ndarray) -> Tuple[List[Gate], Dict[str, Any]]:
        U = np.array(U, dtype=complex)
        N = U.shape[0]
        if not is_unitary(U):
            raise ValueError("Input matrix is not unitary (U U† ≠ I).")

        method = self.method
        if method == "auto":
            if N <= 5:
                method = "analytic"
            elif N <= 12:
                method = "variational"
            else:
                method = "layerwise"

        if method == "analytic":
            return AnalyticCompiler().compile(U, **self.kwargs)
        elif method == "variational":
            return VariationalCompiler(**self.kwargs).compile(U)
        elif method == "layerwise":
            return LayerwiseCompiler(**self.kwargs).compile(U)
        elif method == "guard_level":
            return GuardLevelCompiler(**self.kwargs).compile(U)
        else:
            raise ValueError(f"Unknown method '{method}'. "
                             "Choose 'analytic', 'variational', 'layerwise', "
                             "or 'guard_level'.")

    @staticmethod
    def print_circuit(gates: List[Gate], max_show: int = 30):
        n_s = sum(1 for g in gates if isinstance(g, SnapGate))
        n_d = sum(1 for g in gates if isinstance(g, DisplacementGate))
        bar = "═" * 66
        print(f"\n╔{bar}╗")
        print(f"║  Circuit: {len(gates)} gates  "
              f"({n_s} SNAP  +  {n_d} Displacement){'':>20}║")
        print(f"╠{bar}╣")
        for i, g in enumerate(gates):
            if i >= max_show:
                print(f"║  ... ({len(gates) - max_show} more gates not shown)"
                      + " " * max(0, 38 - len(str(len(gates) - max_show))) + "║")
                break
            tag = "SNAP" if isinstance(g, SnapGate) else "DISP"
            line = f"  [{i:03d}] {tag}  {g}"
            print(f"║{line:<66}║")
        print(f"╚{bar}╝\n")


# ============================================================================
#  Demo / self-test
# ============================================================================

if __name__ == "__main__":
    print("=" * 66)
    print("  SNAP + Displacement Compiler  ─  Demo")
    print("=" * 66)

    # ── Small N: compare all methods ──────────────────────────────────────
    print("\n── Comparison: SU(4) ──")
    U4 = random_su(4, seed=42)

    for method, kw in [
        ("analytic",    {}),
        ("variational", {"n_layers": 12, "adam_iters": 800, "n_restarts": 1}),
        ("layerwise",   {"n_layers": 10, "iters_per_layer": 100,
                         "final_adam_iters": 500, "lbfgs_iters": 500,
                         "verbose": False}),
    ]:
        t0 = time.time()
        gates, info = SnapDispCompiler(method=method, **kw).compile(U4)
        info["elapsed"] = f"{time.time()-t0:.1f}s"
        print(f"  {method:12s}: fidelity={info['fidelity']:.6f}  "
              f"gates={info['total_gates']}  "
              f"(snap={info['snap_gates']}, disp={info['displacement_gates']})  "
              f"time={info['elapsed']}")

    # ── Medium N: variational ─────────────────────────────────────────────
    print("\n── SU(8): variational ──")
    U8 = random_su(8, seed=7)
    t0 = time.time()
    gates8, info8 = VariationalCompiler(
        n_layers=12, adam_iters=600, lbfgs_iters=1000, n_restarts=1
    ).compile(U8)
    print(f"  fidelity={info8['fidelity']:.6f}  gates={info8['total_gates']}  "
          f"({time.time()-t0:.1f}s)")

    # ── Large N: layerwise ─────────────────────────────────────────────────
    print("\n── SU(16): layerwise (verbose) ──")
    U16 = random_su(16, seed=99)
    gates16, info16 = LayerwiseCompiler(
        n_layers=24,
        iters_per_layer=150,
        final_adam_iters=1500,
        lbfgs_iters=2000,
        verbose=True,
    ).compile(U16)
    print(f"\n  SU(16) result: fidelity={info16['fidelity']:.8f}  "
          f"gates={info16['total_gates']}")

    # ── Print example circuit ──────────────────────────────────────────────
    print("\n── Circuit listing (SU(8), variational) ──")
    SnapDispCompiler.print_circuit(gates8)

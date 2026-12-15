# Permutation gates on |a⟩₂₇ with the original compiler

Compiled with the original GuardLevelCompiler and settings: n_guard = 8 (N_phys = 35), lam_leak = 2.0, lam_amp = 0.02,
iters_per_layer = 150, final_adam_iters = 2000, lbfgs_iters = 3000, compiler seed 0, JAX_ENABLE_X64 = 1.
`snap_displacement_compiler.py` is the original compiler. Each depth folder holds `run_su27.py` (the original run script,
only `n_layers` changed), `target_su27.json`, and the result `circuit_su27.json`. Run a job from its folder with
`PYTHONPATH=..` pointing at the compiler.

Targets (`make_targets.py`, 27×27 permutations P[f(a), a] = 1 with a = 9p + 3q + r for h = ω^p C^q E^r):
- `inv_a`: h → h⁻¹, (p, q, r) → (2p + qr, 2q, 2r).
- `conj_a`: h → V h V⁻¹ = ω^{p+2qr} C^{2r} E^q (U_conj).
- `conj_inv_a`: h → V⁻¹ h V. Only depths 7, 10, 20; U_conj⁻¹ is otherwise the inverted U_conj circuit
  (reverse the gates, negate the SNAP phases and displacement amplitudes), with the same depth and fidelity.

`results.csv`: F = (|Tr(U† V)|/27)² of the 27×27 block and the leakage, recomputed from the stored gate lists.

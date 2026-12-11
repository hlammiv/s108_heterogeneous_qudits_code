# Joint-SNAP compilation of C𝔘_conj (Σ(36×3), |a⟩₂₇|b⟩₄)

Run on lenore in `~/s108_joint_snap` (venv with jax 0.12.1 on CPU), 2026-12-09.

## Ansatz
U = S(θ_L) D(α_L) ⋯ S(θ_1) D(α_1) S(θ_0) on (mode a, Fock-truncated to N_a) ⊗ (mode b, 4 levels).
D acts on mode a only and is the same for every b. S = diag e^{iθ_{n_a,b}} is a joint SNAP.
So U = Σ_b |b⟩⟨b| ⊗ U_b, where the four U_b share the displacements.
"n_gates" = L = number of D+SNAP layers (L displacements, L+1 SNAPs), as in the coauthor's data.
n_ctrl=1 gives the ordinary single-mode SNAP/D compiler.

Displacements are real, D(r) = exp(r(a†−a)). This loses no generality, since D(re^{iφ}) = R(φ)D(r)R(−φ) and the b-independent diagonal R(φ) = e^{iφ n_a} is absorbed into the adjacent SNAPs.

## Fidelity
F = |Tr(P T† U P)| / D, with P the projector on n_a < 27, D = 27 (single) or 108 (joint).
This is linear, not squared. Leakage out of the logical subspace makes PUP non-unitary, so it counts as error.
The optimizer minimizes 1−F², so F_sq = F² is also stored (details.csv `Fsq_model`).
The coauthor's numbers are most likely F² (the original compiler's `gate_fidelity` is |Tr|²/N²); compare with the `Fsq_model` column.

## Targets (`targets.py`)
- σ: h ↦ V h V⁻¹ on h = ω^p C^q E^r, a = 9p+3q+r, built numerically from the matrices.
  It **agrees exactly** with the closed form ω^{p+2qr} C^{2r} E^q. The V⁻¹ h V convention does not agree.
  Cycle type 1³4⁶, σ⁴ = id.
- `uconj`: single mode, P_σ (27×27).
- `cuconj`: joint, U_b = P_σ^b, b = 0..3 (108×108).
- `crand`: joint, four Haar-random U_b (seed 1234).
- `uconj_rand`: its U_0 alone, as a single-mode reference.

## Truncation, guard levels, wall penalty
With a hard Fock cutoff the optimizer learns to bounce population off the top level. That is unphysical.
Example: F = 0.9975 at N_a = 33 drops to 0.75 when the same circuit is evaluated with 30 more levels.
All physical series therefore use:
- **Stage 1** (`run_one.py`, series `*_g10`): N_a = 37 (10 guard levels). The loss adds λ=1 × Σ_layers (population in the top 4 levels)/D, so 6 guard levels are freely usable.
- **Stage 2** (`polish.py`): the best 2 stage-1 seeds per (target, L) are embedded in N_a = 47, with zero SNAP phases on the new levels. They are re-polished with L-BFGS, with the penalty (λ=0.01) on the top 4 levels.
- Every reported physical F is **F_check**: the same parameters evaluated with N_a+30 levels, with SNAP phase 0 on the extra levels.
  `check_truncation.py` confirms that +30 and +60 agree to ≤1e-7 (`truncation_check.txt`).
- `*_phys` = max(stage-1, stage-2) F_check.
- During the circuit, population above 1e-3 stays below Fock level ~44. Transient tails above N_a = 47 are ≤ 1e-3 per input (worst case).
- `*_trunc27` = hard 27-level truncation, no guards (presumably the coauthor's model). F is evaluated inside that model.
  This model is **not physical**: its F_check is 0.4–0.6.

## Optimizer
The same scheme as `VariationalCompiler`: Adam (1500 iterations, lr 0.02 cosine-decayed, jitted lax.scan) then scipy L-BFGS (3000 iterations).
16 independent random restarts per (series, L): θ ~ U(0,2π), r ~ N(0,0.6). The best one is kept.
Restarts matter a lot. At L=30 joint, the 16 restarts span 1−F = 8e-2 … 8e-4, and ~2/16 get stuck near 6e-2.

## Files
- `fidelity_vs_depth.csv`: series,n_gates,fidelity (F, best restart). Also contains the coauthor's U_conj data as `coauthor_uconj`.
- `details.csv`: every restart. Columns: F_model, Fsq_model, F_check, leakage, max|r|, time, Adam spread, N_a, #params.
- `depth_table.txt`: the 1−F table and the depth thresholds.
- `results/`, `results_polish/`: per-job JSON and parameter vectors (`*_params.npy`, layout in `JointSnapVariationalCompiler.unpack`).
- Code: `joint_snap_compiler.py` (JointSnapVariationalCompiler), `targets.py`, `run_one.py`, `polish.py`, `launcher.py`, `make_*jobs*.sh`, `aggregate.py`, `check_truncation.py`, `bench.py`.
  `snap_displacement_compiler.py` is an unmodified copy, imported for `_annihilation_np`.

## Depth needed (best of 16 restarts; grid L = 4,6,…,20,24,26,…,36,40,45,50,60,70,80,90)
| series | 1−F ≤ 0.1 | ≤ 0.01 | ≤ 0.001 | floor (large L) |
|---|---|---|---|---|
| uconj_trunc27 (single, hard 27) | 10 | 18 | 24 | 1e-14 by L=45 |
| cuconj_trunc27 (joint, hard 27) | 10 | 16 | 24 | 1e-14 by L=60 |
| uconj_phys (single, physical) | 10 | 18 | 24 | ~3e-5 |
| **cuconj_phys (joint, physical)** | **8** | **18** | **24** | ~1e-4 |
| uconj_rand_phys (single Haar) | 14 | 24 | 28 | ~2e-5 |
| crand_phys (joint, 4 Haar) | 16 | 24 | 32 | ~1e-4 |

Conclusion: the shared-displacement constraint costs **no extra depth** for C𝔘_conj, and ~0–4 layers for a generic b-controlled unitary.
Parameter counting predicts this. Joint: 108(L+1)+L parameters against 4·27² = 2916 DOF. Single: 27(L+1)+L against 729. Both give L ≳ 26.
The physical series plateau at 1−F ~ 3e-5 to 2e-4, set by leakage and the wall penalty, not by depth.

## Calibration against the coauthor (single-mode U_conj)
He reports F = 0.857 at 60 layers, 0.991 at 70, 0.9987 at 80 and 0.9996 at 90.
Here, in the same hard-27 model, U_conj reaches 1−F = 2e-3 at L=20 and 1e-13 at L=40. In the physical guard-level model it reaches 1−F ≤ 1e-3 at L=24.
So his curve is not a depth limit. His plateau at 0.8475–0.8573 for L=20–60 equals (25/27)² = 0.8573.
That is exactly the squared fidelity of a local minimum in which 25 of the 27 basis states are mapped correctly and 2 are not.
Best guess: |Tr|²/N² fidelity, plus too few restarts or iterations, so the optimizer got trapped. We see the same kind of trap (~2/16 restarts stuck near 1−F ~ 6e-2) here.

## Caveats
- Thresholds use the linear F. With F² every infidelity roughly doubles, which shifts the thresholds by ≲1–2 layers.
- For the joint targets the b=0 block is the identity, which is easy for small L. This is why cuconj crosses 0.1 slightly earlier than single uconj.
- Physical runs populate Fock levels up to ~40 during the circuit. Kerr, photon loss and SNAP selectivity over ~45 levels (both cavities) are not modelled.
- Large-L physical points are not monotone (2e-4 to 6e-5 scatter). They are limited by the optimizer budget and the leakage trade-off, not by depth.

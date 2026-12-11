# Adversarial check: "U_conj plateau at F≈0.85 is an optimizer trap, not a depth limit; U_conj reaches 1−F ≤ 1e-3 at ~24 layers"

## Verdict: PARTLY (the core claim is confirmed; two parts of the explanation are wrong or overstated)

- **Confirmed: it is not a depth limit.** Circuits with F_his = (|Tr|/27)² ≥ 0.995 exist at L = 20–30 in the coauthor's own model (27 + 8 guard levels). They stay good with 120 levels.
- **Confirmed: the plateau is (25/27)².** In the plateau, 24–25 of 27 basis states map correctly with |amp| > 0.98. The defect sits on a single 4-cycle of σ.
- **Wrong: "too few restarts".** The claim says a few more restarts would fix his runs. With his compiler unchanged, seeds do not escape: 0 of 8 at L=20 and L=24, 2 of 32 at L=30 (only partially), 1 of 8 at L=40. The trap comes from his scheme (greedy layer growth from a near-identity start, init_scale = 0.02), not from bad luck with one seed.
- **Overstated: "1−F ≤ 1e-3 at L=24".** That holds only for the linear F. In his squared F the best L=24 circuit has 1−F² = 1.15e-3 (single mode) and 1.17e-3 (controlled C U_conj). 1−F² ≤ 1e-3 is reached at L≈26, and at L=30 it is 2.1e-4 (single) and 4.5e-4 (joint).

## Task 1: his compiler, his settings, only the seed changed (target VhV⁻¹ = "inversa della coniugata", N_phys = 35)
Settings: GuardLevelCompiler(n_guard=8, lam_leak=2, lam_amp=0.02, iters_per_layer=150, final_adam_iters=2000, lbfgs_iters=3000), seeds varied.
The compiler file is an unmodified copy. It was run on lenore, one thread per job.

Sanity check: at L=2, seed 0 gives F = 0.1021881797, against 0.1021881792 in his archive (n_guard=8).

| L | seeds | F_his best | min | median | seed 0 | his leakage ‖V[27:,:27]‖², seed 0 (range) | seeds with F > 0.86 |
|---|---|---|---|---|---|---|---|
| 20 | 8 | 0.85195 | 0.84819 | 0.84951 | 0.84851 | 0.92 (0.18–1.02) | 0 |
| 24 | 8 | 0.85483 | 0.85083 | 0.85217 | 0.85285 | 0.90 (0.06–0.90) | 0 |
| 30 | 32 | 0.95664 (s3), 0.93179 (s11) | 0.85108 | 0.85467 | 0.85486 | 0.086 (0.03–0.88) | 2 |
| 40 | 8 | 0.93380 (s3) | 0.85441 | 0.85553 | 0.85550 | 0.042 (0.03–0.74) | 1 |

For the other direction (V⁻¹hV, "Calcolo coniugata"), seeds 0–3 give a best of 0.85576 at L=20 and 0.85631 at L=30.
- The plateau is reproduced at seed 0. Our seed 0 reaches 0.8485 at L=20 and 0.8549 at L=30. His archive has 0.8475 (V⁻¹hV, L=20) and 0.8549 (VhV⁻¹, L=30, n_guard=10).
- Re-evaluating every circuit with 120 levels changes F by ≤ 8e-4. The plateau is therefore not an artefact of the truncation.
- His leakage measure is large (0.03–1.0, summed over the 27 inputs) because his phase 3 (L-BFGS) drops the leakage penalty.
- Only 3 runs out of 56 for this target leave the plateau, and none reaches 0.99. The best is 0.9566 (L=30, s3).

## Task 2: compile_joint circuits in his model (`eval_joint.txt`)
The circuits were converted to his gate list: SnapGate, then DisplacementGate(r) and SnapGate per layer. His F² and his leakage were evaluated at dimension 35 (SNAP phases above level 34 dropped), at the native N_a, and at 120.

| circuit | F_his @35 | leak @35 | F_his @N_a | F_his @120 |
|---|---|---|---|---|
| uconj polish L20 (N_a=47) | 0.99517 | 0.033 | 0.99561 | 0.99561 |
| uconj polish L24 | 0.99595 | 0.088 | 0.99886 | 0.99885 |
| uconj polish L30 | 0.99954 | 0.009 | 0.99979 | 0.99977 |
| uconj stage-1 best L24 (N_a=37) | 0.99655 | 0.017 | 0.99655 | 0.99655 |
| cuconj polish L20 / L24 / L30 (F over 108) | 0.99393 / 0.99854 / 0.99947 | 0.053 / 0.014 / 0.005 | — | 0.99449 / 0.99883 / 0.99954 |

- **The circuits are genuinely good.** F barely changes between N_a and 120 levels. Cutting them to his 35 levels costs ≤ 3e-3. They do not exploit the truncation.
- **His own phase 3 does exploit the truncation.** Re-polishing these circuits with his L-BFGS at dimension 35 raises F_his@35 to 0.99934 at L=24. The same circuits then drop to 0.987 when evaluated with 120 levels (leakage 0.31). At L=30 the re-polish gives 0.99988 at 35 levels and 0.99868 at 120.

## Task 3: structure of the plateau (`structure.txt`)
- σ for VhV⁻¹ contains the 4-cycle 4→25→8→23→4. Every plateau circuit fails on that cycle.
- **Archive, V⁻¹hV, L=40** (F = 0.85637): 25 of 27 states have |V[σ(a),a]| > 0.98. The two failures:
  - input 4 stays at 4 with probability 0.989 (it should go to 23);
  - input 25 goes to 23 with probability 0.92 (it should go to 4).
  - So Tr ≈ 25 and F ≈ (25/27)² = 0.8573. The archive L=20 circuit has the same pattern, also with 25 correct.
- **Archive, VhV⁻¹, L=30/40/60, and our seed-0 runs:** 24 states are correct. Inputs 4, 23 and 25 are mixed within span{|4⟩,|8⟩,|25⟩}, with on-target amplitudes about 0.00, 0.3 and 0.7. These add up to about one extra trace unit, so the total is still Tr ≈ 25.
- Our L=24 seed-0 run has exactly 25 correct states, with failures 4→4 and 23→leakage.
- The two runs that escaped (L=30 s3 and s11) are no longer permutation-like: only 20 and 7 states are above 0.98.
- This defect involves the largest Fock-number jumps in σ (4↔25 and 8↔23, Δn up to 21). His near-identity, small-displacement layer growth locks those in early, and the runs with more layers inherit them.
- His 70-layer run (0.9915) has all 27 states correct.

## Files
In `review/adversarial/conj_trap/`:
- `make_targets.py`: builds both targets and checks them against the archive and the paper's closed form (exact match).
- `sd_compiler.py`: unmodified copy of his compiler.
- `run_one.py`, `launcher.py`: the compile runs.
- `circuits/`, `logs/`: 64 runs in his JSON format.
- `summarize.py` → `task1_summary.txt`.
- `eval_joint.py` → `eval_joint.txt`.
- `structure.py` → `structure.txt`.
- The remote copy is on lenore in `~/s108_conj_trap`.

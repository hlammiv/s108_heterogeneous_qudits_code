# Recompiled pieces with a multi-restart joint-SNAP compiler, scored in a 120-level cavity (cards CP-01, TB-03)

Pieces that Denis's GuardLevelCompiler got stuck on (or that had the wrong target), recompiled with a random-restart
SNAP/displacement compiler and stored as circuits in his gate format.
Run on lenore in `~/s108_recompile_joint` (jax 0.12.1 CPU venv of `~/s108_joint_snap`), 2026-12-09.

## Metric (every number below)
- **F_his@35** = (|Σ_b Tr(T_b† U_b[:27,:27])| / (27·n_b))², with U_b built from the stored gate list in a 35-level Fock space (27 + 8 guards, his `GuardLevelCompiler(n_guard=8)` model).
  This is his `gate_fidelity`. For the joint piece n_b = 4 (F over all 108 states).
- **leak35** = his leakage ‖U[27:, :27]‖²_F (summed over the 27 inputs, averaged over b).
- **F_his@120**: the same gates rebuilt with 120 levels, SNAP phases 0 on levels ≥ 35: the physical cavity (120 agrees with 200
  levels to 1e-6, review/adversarial/table1/VERDICT.md). **Since 2026-12-09 this is the selection metric and the reported
  fidelity** (`metadata.fidelity`, `metadata.leakage`, thresholds, Table I); F_his@35 and leak35 are kept as diagnostics. There is
  no truncation-gap rule any more: a circuit that exploits the 35-level truncation simply scores low at 120.
- **F_linear_check** (results.csv) = |Σ Tr|/(27·n_b) at 120 levels (linear, not squared; the compile_joint convention).
- Depth L = number of displacements (L+1 SNAPs), as in his data.

## Targets (`targets.py`; `python3 -I recompile_joint/targets.py` prints the checks)
| piece | unitary on \|a⟩₂₇ (a = 9p+3q+r ↔ h = ω^p C^q E^r) | checks |
|---|---|---|
| uconj | h → V h V⁻¹ | = closed form ω^{p+2qr}C^{2r}E^q; = compile_joint `uconj`; = conj_trap/targets/inv_conj.json |
| cuconj | U_b = U_conj^b, b = 0..3 (joint, 108) | = compile_joint `controlled_uconj` |
| inv27 | h → h⁻¹ | = closed form ω^{2p+qr}C^{2q}E^{2r}; = recompile/target_inv.json (Denis's archive "Calcolo inversa" target is not h⁻¹) |
| LV | Λ(V) block: iV = F (H₃) on q iff p = 1 | = recompile_fft/targets/V.json |
| LVB | Λ(V̄) block: iV̄ = −F̄ on q iff p = 2 | = recompile_fft/targets/Vbar.json |
| tw54 | T_Δ54: q → −q, r → −r iff p = 0 | = recompile_fft/targets/tw54.json |
| LU | Λ(U) block: (q,r) → (r,−q) iff p = 0 | = recompile_fft/targets/U.json |
| MP, MQ, MR | left multiplication h → ωh, Ch, Eh: (p+1,q,r), (p,q+1,r), (p+q,q,r+1) (U× pieces "controlled by p/q/r") | = left product found by matrix multiplication; = archive `Calcolo Multiplication gate/*/target_*.json` (up to phase) |
| DFT27 | I₃⊗I₃⊗F₃ (F₃ on r) | = recompile_fft/targets/dft27.json (archive "dft delta 27" target is the uncorrected stage) |
| FFT_Z3 | −F₃⊗F₃⊗I₃ | = recompile_fft/targets/fft_z3.json; = archive `Calcolo_FFT_27/FFT_Z3` target |
| T27 | (p,q,r) → (p, q+pr, r) | = recompile_fft/targets/tw27.json (archive "Twiddle Delta27" target is the uncorrected stage) |

`verify.py` rebuilds every target again from scratch (its own ω, C, E, V, F₃ and permutations; nothing imported from the compile code), and asserts both closed forms.

## Compiler (`dualcomp.py`)
- Ansatz: S(θ₀) D(r₁) S(θ₁) ⋯ D(r_L) S(θ_L). The displacements r_l are real. SNAP phases sit on the 35 levels of his model.
  The joint piece shares the displacements across b and has b-dependent SNAPs.
- Loss = Σ_{N ∈ {35, 64}} (1 − F_his(N)) + 1·Σ_layers (population in the top 4 levels of the 64-level run)/(27 n_b).
  The same parameters must be good both in his 35-level model and in a larger space. Optimizing at 35 alone lets the optimizer bounce population off level 34: see `review/adversarial/conj_trap/eval_joint.txt`, where his phase-3 L-BFGS reaches 0.9993 at 35 levels and 0.987 at 120.
- **Stage 1** (`run_one.py`): one random restart per job, θ ~ U(0,2π), r ~ N(0, 0.6). Adam runs 1500 iterations (lr 0.02, cosine decay), then L-BFGS 3000. There are 16 seeds per (piece, L).
- **Stage 2** (`polish.py`): the 2 best stage-1 restarts per (piece, L) get L-BFGS for 5000 iterations, with dims {35, 90} and wall weight 0.01.
  They are ranked by F35 − max(0, F35 − F120 − 1e-3).
  For uconj/cuconj the candidates also include the earlier compile_joint circuits, cut to 35 levels (`import_cj.py` → `results_cj/`).
- **Stage 3, single N = 48 loss** (TB-03): Loss = 1 − F_his(48) + 0.01 · (population in the top 4 of the 48 levels); SNAP phases still
  only on the 35 levels (zero above), so the stored format is unchanged. 48 levels track 120 to ~1 % in 1 − F.
  `polish48.py` re-polishes the best stored candidates (ranked by F120) → `results_p48/`, `results_p48b/`;
  `grow48.py` grows the best circuit at L0 to L > L0 by inserting near-identity layers and re-optimizing → `results_g48/`, `results_g48b/`;
  `run_one.py --dims 48 --lam_wall 0.01` fresh restarts → `results_s48/`. Jobs: `jobs_p48.txt`, `jobs_g48*.txt`, `jobs_s48.txt` (lenore).
- **Selection** (`export.py`): for each (piece, L), take the max F_his@120 over all candidates (stage 1, stage 2, compile_joint,
  Denis's LV/LVB seeds, stage 3).
- Benchmark (uconj, L=24, three seeds): stage-1 F35 = 0.9965–0.9968, polished 0.9984, F120 within 2e-4.
  The adversarial note in the brief (L=24: 1−F² = 1.15e-3 for the best compile_joint circuit in his model) is superseded by these numbers.

## Files
- `circuits/PIECE/L{L}.json`: Denis's circuit JSON (`metadata` + `gates`, dim 35; `metadata.fidelity` = F_his@120, `candidate` = winning run). For cuconj, `gates_b` holds the four b-circuits (identical displacements) and `gates` = `gates_b[0]`.
  `circuits/PIECE/target_PIECE.json` is the target in his target format. For cuconj it is the 108×108 matrix Σ_b |b⟩⟨b| ⊗ U_b in the 4a+b basis of analysis/s108.py.
- `results.csv`: piece, L, F_his120, leak120, F_his35, leak35, F_linear_check, restarts (stage-1 seeds), best_seed (winning candidate), plus candidate counts.
- `verify.py` → `verify.txt`: independent re-check of every stored circuit with sd_compiler's `circuit_matrix` (365 circuits, 0 hard failures; TRUNC_GAP = F35 − F120 > 1e-3 is now only a diagnostic).
- `thresholds.py` → `thresholds.md`: the threshold table below.
- `results/`, `results_polish/`, `results_cj/`, `results_p48/`, `results_p48b/`, `results_g48/`, `results_g48b/`, `results_s48/`:
  every candidate (JSON + parameter vector, layout r[0:L], θ[(L+1), n_b, 35]).
- `launcher.py`, `jobs_stage1.txt`, `jobs_polish.txt`, `logs/`: the lenore runs.
- CP-01b (MP, MQ, MR, DFT27, FFT_Z3, T27): `jobs_stage1_cp01b.txt` (L = 2..20, 22..36 step 2, 40, 45, 50, 60; MQ 2..20, 22..30 step 2; T27 2..20, 24, 30;
  16 restarts each, 2704 jobs), `jobs_polish_cp01b.txt` (top 2), `run_cp01b.sh` (lenore driver, 31 slots, ~2 h),
  `finish_cp01b.sh` (local: pull, export, verify, thresholds, derive_costs). Same settings as above.

## Thresholds (`thresholds.md`; first depth with 1 − F ≤ ε; ours at F_his@120, the selection metric)
Denis's rows are recomputed from his stored circuits in his own F_his@35 metric. Depths above 60 (MP, MR, FFT_Z3, cuconj) are
`grow48.py` runs.

| piece | compiler / metric | 1-F<=0.1 | <=0.01 | <=0.001 | best 1-F (L) | depths compiled |
|---|---|---|---|---|---|---|
| uconj | **ours, F_his@120** | 12 | 18 | 26 | 4.3e-05 (45) | 4-60 |
| uconj | ours, F_his@35 (Denis's model, same circuits) | 12 | 18 | 26 | 1.2e-05 (60) | 4-60 |
| uconj | Denis (F@35): archive (his runs, V^-1hV inverted), analysis/conj_inverse_from_circuits.csv | 70 | 70 | 90 | 2.3e-04 (100) | 2-100 |
| uconj | Denis (F@35): his compiler re-run, seed 0, recompile/results.csv conj_a | 90 | 90 | 90 | 2.2e-04 (90) | 30-90 |
| cuconj | **ours, F_his@120** | 12 | 18 | 24 | 2.6e-05 (61) | 4-61 |
| cuconj | ours, F_his@35 (Denis's model, same circuits) | 12 | 18 | 24 | 2.1e-04 (46) | 4-61 |
| cuconj | Denis: not compiled (joint piece) | - | - | - | - | - |
| inv27 | **ours, F_his@120** | 12 | 18 | 26 | 4.8e-05 (54) | 4-60 |
| inv27 | ours, F_his@35 (Denis's model, same circuits) | 12 | 18 | 26 | 8.9e-05 (50) | 4-60 |
| inv27 | Denis (F@35): his compiler re-run, seed 0, correct target, recompile/results.csv inv_a | 30 | 30 | - | 2.2e-03 (70) | 10-70 |
| LV | **ours, F_his@120** | 4 | 7 | 11 | 5.6e-05 (16) | 2-30 |
| LV | ours, F_his@35 (Denis's model, same circuits) | 4 | 7 | 11 | 5.1e-05 (24) | 2-30 |
| LV | Denis (F@35): his compiler, seed 0, recompile_fft/results.csv | 12 | 12 | 15 | 1.3e-04 (15) | 1-15 |
| LV | Denis (F@35): his compiler, best of seeds 0 and 1 (recompile_fft/circuits_seeds/) | 12 | 12 | 15 | 1.3e-04 (15) | 1-15 |
| LVB | **ours, F_his@120** | 5 | 8 | 10 | 3.2e-05 (20) | 2-30 |
| LVB | ours, F_his@35 (Denis's model, same circuits) | 5 | 8 | 10 | 2.7e-05 (20) | 2-30 |
| LVB | Denis (F@35): his compiler, seed 0, recompile_fft/results.csv | 5 | - | - | 8.4e-02 (5) | 1-10 |
| LVB | Denis (F@35): his compiler, best of seeds 0 and 1 (recompile_fft/circuits_seeds/) | 5 | 10 | 12 | 4.9e-05 (15) | 1-15 |
| tw54 | **ours, F_his@120** | 6 | 8 | 12 | 4.1e-05 (24) | 2-30 |
| tw54 | ours, F_his@35 (Denis's model, same circuits) | 6 | 8 | 12 | 3.3e-05 (24) | 2-30 |
| tw54 | Denis (F@35): his compiler, seed 0, recompile_fft/results.csv | 6 | 8 | 15 | 2.8e-04 (20) | 3-20 |
| LU | **ours, F_his@120** | 4 | 7 | 10 | 2.5e-05 (20) | 2-30 |
| LU | ours, F_his@35 (Denis's model, same circuits) | 4 | 7 | 10 | 2.2e-05 (20) | 2-30 |
| LU | Denis (F@35): his compiler, seed 0, recompile_fft/results.csv | 4 | 10 | 10 | 1.9e-04 (15) | 1-15 |
| MP | **ours, F_his@120** | 14 | 22 | 30 | 5.6e-05 (76) | 2-76 |
| MP | ours, F_his@35 (Denis's model, same circuits) | 14 | 22 | - | 1.3e-03 (66) | 2-76 |
| MP | Denis (F@35): archive, analysis/denis_circuits.csv (controlled by p) | 30 | 40 | 60 | 4.1e-04 (60) | 15-60 |
| MQ | **ours, F_his@120** | 9 | 12 | 14 | 1.1e-05 (48) | 2-56 |
| MQ | ours, F_his@35 (Denis's model, same circuits) | 9 | 12 | 14 | 5.1e-05 (28) | 2-56 |
| MQ | Denis (F@35): archive, analysis/denis_circuits.csv (controlle by q) | 10 | 15 | 20 | 3.7e-04 (20) | 5-20 |
| MR | **ours, F_his@120** | 13 | 19 | 28 | 2.4e-05 (74) | 2-86 |
| MR | ours, F_his@35 (Denis's model, same circuits) | 13 | 22 | 36 | 7.9e-04 (36) | 2-86 |
| MR | Denis (F@35): archive, analysis/denis_circuits.csv (controlled by r) | 20 | 40 | 80 | 8.0e-04 (90) | 10-100 |
| FFT_Z3 | **ours, F_his@120** | 18 | 24 | 34 | 3.7e-05 (82) | 2-82 |
| FFT_Z3 | ours, F_his@35 (Denis's model, same circuits) | 19 | 26 | 36 | 1.4e-04 (50) | 2-82 |
| FFT_Z3 | Denis (F@35): archive, analysis/denis_circuits.csv (Calcolo_FFT_27/FFT_Z3) | 25 | 35 | 40 | 1.5e-04 (50) | 10-50 |
| T27 | **ours, F_his@120** | 6 | 10 | 12 | 8.7e-05 (30) | 2-30 |
| T27 | ours, F_his@35 (Denis's model, same circuits) | 6 | 10 | 12 | 5.2e-05 (30) | 2-30 |
| T27 | Denis (F@35): his compiler, corrected target, recompile_fft/results.csv | 15 | 15 | 15 | 3.1e-06 (120) | 15-120 |
| DFT27 | **ours, F_his@120** | 3 | 5 | 7 | 1.8e-05 (13) | 2-60 |
| DFT27 | ours, F_his@35 (Denis's model, same circuits) | 3 | 5 | 7 | 1.8e-05 (13) | 2-60 |
| DFT27 | Denis (F@35): his compiler, corrected target, recompile_fft/results.csv | 58 | 58 | 58 | 2.1e-06 (65) | 58-80 |
| DFT27 | Denis (F@35): his compiler, corrected target, all recompile_fft/circuits/dft27/L*.json (incl. later L3-10 runs) | 3 | 5 | 7 | 2.1e-06 (65) | 3-80 |

Notes:
- Since the switch to F_his@120 (2026-12-09) there is no truncation-gap rule. `verify.py` still prints TRUNC_GAP
  (F35 − F120 > 1e-3) as a diagnostic: 29 of the 365 stored circuits, all at L ≤ 11 (FFT_Z3, MP, MQ, MR, inv27, uconj),
  where 1 − F is large anyway. Their F120 is what thresholds, Table I and the plots use.
- The N = 48 runs changed the stored circuit for most MP, MQ, MR, FFT_Z3, cuconj and inv27 depths (export.log, candidate
  column) and added depths up to L = 86. LU, LV, LVB, tw54, T27, DFT27 are unchanged (no N = 48 runs for them).
- Best 1 − F120 now ≈ 2–6e-5 for MP, MR, FFT_Z3, cuconj, inv27 (was ≈ 3–4e-4 at 120 levels for the 35-level-selected circuits).
  The per-step floor at ε = 0.001 is set jointly by MP, LV, T54, cuconj, FFT_Z3, MR (analysis/resources/derive_costs.out §10).
- The low-depth gain on DFT27 and T27 is from never having been run there, not from the compiler: Denis's compiler,
  rerun later at L = 3, 5, 7, 10 (recompile_fft/circuits/dft27/), gives the same DFT27 thresholds 3/5/7.

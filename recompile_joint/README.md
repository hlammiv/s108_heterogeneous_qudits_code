# Multi-restart SNAP–displacement compiler and the circuits used in the paper

`circuits/PIECE/L{L}.json` holds, for each piece and depth L (number of displacements), the circuit with the highest
fidelity over all runs, in the original gate-list format (`metadata` + `gates`, SNAP phases on 35 levels).
`metadata.fidelity` is F at 120 Fock levels. For the joint piece `cuconj`, `gates_b` holds the four b-circuits, which
share their displacements. `circuits/PIECE/target_PIECE.json` is the target; `targets.py` builds all targets from
`analysis/s108.py` and prints their checks. `results.csv` lists F and leakage at 35 and 120 levels for every stored circuit.

Pieces: `uconj` (h → VhV⁻¹), `cuconj` (Σ_b |b⟩⟨b| ⊗ U_conj^b, joint), `inv27` (h → h⁻¹), `MP`, `MQ`, `MR` (left
multiplication by ω, C, E), `FFT_Z3`, `T27`, `DFT27`, `tw54`, `LU`, `LV`, `LVB` (FFT stages), and on |b⟩₄ `INV4`,
`X4`, `X4SQ`, `Hbhi`, `Hblo`.

Compiler (`dualcomp.py`, jax). Ansatz S(θ₀) D(r₁) S(θ₁) ⋯ D(r_L) S(θ_L) with real r.
1. `run_one.py PIECE L SEED`: random restart (θ uniform, r ~ N(0, 0.6)), Adam 1500 steps, then L-BFGS 3000;
   16 seeds per (piece, L). The loss uses 35 and 64 levels plus a penalty on the population of the top levels.
2. `polish.py`: L-BFGS on the best two restarts in a larger Fock space.
3. `polish48.py`, `grow48.py`: re-optimization with a single 48-level loss; `grow48.py` grows a circuit to a larger
   depth by inserting near-identity layers.
4. `lm_polish.py`: Levenberg–Marquardt refinement (Sec. IV of the paper).
5. `export.py` (`export_d4.py`, `pick_d4.py` for the |b⟩₄ pieces): keep the best candidate per (piece, L) by F at
   120 levels and write `circuits/`.

`verify_params.py` checks an optimized parameter vector independently. The fidelities in the paper are recomputed from
`circuits/` by `plots/data/build_*_csvs.py` and `analysis/resources/derive_costs.py`.

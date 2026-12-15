# Layer counts of the primitives and of one Trotter step

`python3 -I analysis/resources/derive_costs.py` (from the repository root, numpy + scipy, ~2 min) prints and writes
`derive_costs.out`. It rebuilds every compiled piece from its stored gate list at 120 Fock levels, checks each target
against the unitary its decomposition needs, assembles every primitive from its pieces on all inputs, and computes the
layer counts of Tables III and IV.

Rules:
- A compiled piece at depth n costs n layers; an exact diagonal (a SNAP, possibly value-controlled) costs one layer.
- The inverse of a compiled piece is the inverted circuit, with the same depth and fidelity.
- Each compiled circuit carries an unknown global phase, which becomes a relative phase once the piece is controlled;
  the script inserts the exact diagonal that restores the primitive and counts it.
- The entry at budget ε is min Σᵢ nᵢ subject to Σᵢ (1 − Fᵢ) ≤ ε over the measured depths of every compiled copy,
  plus the exact layers (exact dynamic program over the total depth).

The data sources of each piece are listed in `SOURCES` at the top of the script. `compile_powers.py` (jax) compiled the
shifts X₄ and X₄² on |b⟩₄ (`compiled/`).

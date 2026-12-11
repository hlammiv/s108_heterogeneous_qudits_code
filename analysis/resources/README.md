# Resource cost of the Σ(36×3) primitives (Table I and the per-step total)

```
python3 -I analysis/resources/derive_costs.py          # ~2 min, numpy + scipy; prints and writes derive_costs.out
recompile_fft/venv/bin/python analysis/resources/compile_powers.py NAME L [SEED [INIT]]   # X7^k, X4 pieces (jax)
```
Run both from `s108_qudits/`. `derive_costs.py` reads whatever data is newest (table `SOURCES` at the top). Rerun it when
`recompile/` (true h⁻¹ on |a⟩, U_conj) and `recompile_fft/` (corrected FFT stages) finish. If `recompile/` uses other
folder names, edit the `("rc", glob)` entries for `INV27` and `UCONJ`.

## Rules

* **Layers.** A compiled piece at depth n costs n SNAP+D layers (the compiler's `n_layers`). An exact diagonal
  (a SNAP, possibly value-controlled) costs 1 layer, with F = 1.
* **Controls.** A control is a conjunction of digit values of other registers: p, q, r of |a⟩₂₇ (a = 9p+3q+r) and
  b0, b1 of |b⟩₄ (b = b0 + 2b1). Examples are "b1 = 1", "r = 2", or the full value (a,b). Conditioning is free. Every
  value-controlled gate in the paper's figures has this form.
* **Powers.** U⁻¹ for a compiled U is the inverted circuit, with the same depth and F. So U_conj⁻¹, M_p⁻¹ (p = 2),
  X₄³ = X₄⁻¹, and X₇^k for k = 4, 5, 6 are free once U is compiled. U_conj² counts as 2 copies of U_conj. X₇² and
  X₇³ are their own compiled pieces (here, with `compile_powers.py`).
* **Global phases.** The compiler fixes only |Tr U†V|, so each compiled circuit carries an unknown global phase. Once
  the piece is controlled, that phase becomes a relative phase. The script gives every piece a random phase
  (the inverse circuit gets the negative phase). It then inserts the exact diagonal that restores the primitive, and
  counts that diagonal in SNAP layers.
* **Table I (replaces "Gates/Inf").** For a primitive with compiled copies i, the entry at ε is
  **min Σᵢ nᵢ subject to Σᵢ (1 − Fᵢ) ≤ ε**, plus the exact layers. The minimum is over the measured depths, chosen
  independently for every copy. It is computed by an exact DP over the integer total depth (best[n] = min Σ(1−F)
  over choices with Σnᵢ = n), with no rounding of the infidelities (the earlier ε/10⁵ grid rounded each copy up and
  made the plaquette step one layer high).
* **Fidelity = 120-level cavity.** Every circuit (recompile_joint, recompile_fft, archive, compiled/) is rebuilt from its
  gate list at 120 Fock levels, SNAP phases 0 above the stored dimension (35 = 27 + 8, or 12 for ququart pieces);
  120 agrees with 200 to 1e-6. No truncation-gap rule. recompile_joint circuits are selected by F_his@120 and were
  optimized with a 48-level loss (recompile_joint/README.md).
* **Data.** Use only fidelities recomputed from stored circuits: `analysis/denis_circuits.csv`,
  `analysis/conj_inverse_from_circuits.csv`, recompiled circuits, and `compiled/`. Plotted values with no circuit are
  not used (the typed U_conj⁻¹ series, U_conj at 50, inv_a at 30).


## Pieces and data (see `SOURCES` in the script; "best of" = max F per depth over the listed sources)

All F are F_his = (|Tr|/N)² recomputed from the stored gate lists at 120 Fock levels (phases 0 above the stored
dimension). Independent check: review/adversarial/table1/VERDICT_120.md.

| piece | unitary needed | data used now | target check |
|---|---|---|---|
| UCONJ | h → VhV⁻¹ on a | `recompile_joint/circuits/uconj` | equal |
| CUCONJ | Σ_b \|b⟩⟨b\| ⊗ U_conj^b (joint, one circuit) | `recompile_joint/circuits/cuconj` | equal |
| INV27 | h → h⁻¹ on a | `recompile_joint/circuits/inv27` | equal |
| INV4 | s → −s on b | archive `Calcolo inversa h ququart` | equal |
| MP, MQ, MR | left mult. by ω, C, E on a′ | best of `recompile_joint/circuits/{MP,MQ,MR}` and archive "controlled by p/q/r" (MR 70–100 still archive) | equal |
| X4 | +1 mod 4 on b′ | `compiled/X4p1` (compile_powers.py) | equal |
| X4SQ | +2 mod 4 on b′ | archive `shift_cd_ab` | equal |
| FFT_Z3 | −F₃⊗F₃⊗I₃ | best of `recompile_joint/circuits/FFT_Z3` and archive `FFT_Z3` (25, 35 from archive) | equal |
| T27 | (p,q,r) → (p,q+pr,r) | best of `recompile_joint/circuits/T27` and `recompile_fft/circuits/tw27` | equal |
| DFT27 | I₃⊗I₃⊗F₃ | best of `recompile_joint/circuits/DFT27` and `recompile_fft/circuits/dft27` | equal |
| T54 | T_Δ54 | best of `recompile_joint/circuits/tw54` and `recompile_fft/circuits/tw54` | equal |
| LU | Λ(U) block | best of `recompile_joint/circuits/LU` and `recompile_fft/circuits/U` | equal |
| LV, LVB | iV, iV̄ blocks | `recompile_joint/circuits/{LV,LVB}` | equal |
| H54, HS | Hadamards on b | archive | equal |

Thresholds per piece (ours vs Denis): `recompile_joint/thresholds.md`.

## Verified decompositions (the product equals the primitive exactly, with random compiled phases and the fixes)

* **U₋₁** on (a,b). From g = hV^s, g⁻¹ = U_conj^{−s}(h⁻¹) V^{−s}. Steps: U⁻¹₂₇(a); C U_conj⁻¹ = Σ_b |b⟩⟨b| ⊗ U_conj^{−b}
  (the joint CUCONJ circuit, inverted); U⁻¹₄(b). **Copies: INV27 1, CUCONJ 1, INV4 1, no exact layers.**
  (With three bit-controlled U_conj⁻¹ copies instead it needs 1 exact fix layer and costs more; printed as "alternative".)
  The paper's figure needs U_conj^{−b} with the paper's U_conj = VhV⁻¹.
* **U×** |g⟩|g′⟩ = |g⟩|gg′⟩, from gg′ = [h·U_conj^s(h′)] V^{s+s′}. Steps: CUCONJ on a′ controlled by the value of b;
  M_r(a′ | r=1), M_r⁻¹(a′ | r=2); M_q, M_q⁻¹ (q = 1, 2); M_p, M_p⁻¹ (p = 1, 2); X₄(b′ | b0=1); X₄²(b′ | b1=1);
  phase-fix SNAPs on a and on b. M_r must act before M_q; the other order fails.
  **Copies: CUCONJ 1, MR 2, MQ 2, MP 2, X4 1, X4SQ 1, plus 2 exact layers.**
  The paper's figure (circ_mult_full / circ_mult_decomp) conjugates the control register a and never restores it.
* **U_F** uses the stage list of the paper's FFT figures, corrected as in `analysis/uf_assembly_check.py`:
  FFT_Z3, T_Δ27, DFT_Δ27, Φ_Δ27 (SNAP); T_Δ54 (a | b1=1); fix; H(b1); Φ_Δ54 (SNAP a | b1=1); Λ(S) (SNAP b);
  Λ(U), Λ(V), Λ(V̄) (a | b0=1); fix; H(b0); CZ (SNAP b). The product block-diagonalizes L_g and R_g for all 108 g
  into blocks 1×4, 3×24, 4×8. **Copies: 1 of each of the 9 stages, plus 6 exact layers.** U_F† has the same cost.
* **U_phase**: 4 SNAPs on a, controlled by b = 0..3. U_F† U_phase U_F = e^{−18iθ} e^{iθH_E} holds exactly.
  **4 exact layers, F = 1.**
* **U_Tr**: four SNAPs on a controlled by b = 0..3, phases θ Re Tr g(a,b). Exact, no ancilla, no X₇ pieces.
  **4 exact layers, F = 1.** (The old |c⟩₇ compute/uncompute scheme is no longer used.)
* **Trotter step** (Lamm:2019bik Fig. 1 and Eqs. 11–12). The script runs Fig. 1 on Σ(36×3) for 20000 random link
  configurations. It restores all registers and applies Re Tr(U₁₃⁻¹U₃₄⁻¹U₂₄U₁₂). Primitive counts:
  per plaquette 6 U₋₁, 6 U×, 1 U_Tr; per link U_F, U_phase, U_F†.
  One 2+1D plaquette with 4 links therefore needs 6 U₋₁, 6 U×, 1 U_Tr, 8 U_F, and 4 U_phase.
  A periodic 2+1D lattice needs per site (2 links, 1 plaquette) 6 U₋₁, 6 U×, 1 U_Tr, 4 U_F, and 2 U_phase.
  The coauthor's implied {U₋₁ 6, U× 12, U_F 2, U_Tr 1} matches one plaquette for U₋₁ and U_Tr. It has twice too
  many U×, the U_F count of a single link (one plaquette has 4 links, so 8), and no U_phase.

## Table I (rule above; exact layers included; derive_costs.out section 9)

| primitive | ε = 0.1 | 0.01 | 0.001 | paper |
|---|---|---|---|---|
| U₋₁ (INV27, CUCONJ, INV4) | 32 | 44 | 56 | 88 / 104 / 145 |
| U× (CUCONJ, 2 MR, 2 MQ, 2 MP, X4, X4SQ, +2) | 125 | 163 | 239 | 154 / 473 / 702 |
| U_F (= U_F†; 9 stages, +6) | 74 | 98 | 128 | 221 / 267 / 313 |
| U_phase | 4 | 4 | 4 | — |
| U_Tr (four b-controlled SNAPs, exact) | 4 | 4 | 4 | 145 / 217 / 289 |

## Per Trotter step, global DP (section 10)

| setup | Σ(1−F) ≤ 0.1 | 0.01 | 0.001 |
|---|---|---|---|
| one plaquette, 4 links (6 U₋₁, 6 U×, U_Tr, 8 U_F, 4 U_phase) | 2188 | 3297 | infeasible |
| 2+1D periodic lattice, per site | 1697 | 2455 | infeasible |
| per link (U_F + U_phase + U_F†) | 165 | 219 | 320 |
| per plaquette (6 U₋₁ + 6 U× + U_Tr) | 1239 | 1719 | infeasible |

At 0.001 the floor Σᵢ minₙ(1−Fᵢ) over the 144 compiled copies of one plaquette step is 3.3·10⁻³ (per site 2.5·10⁻³).
The largest terms: 12 MP (best 1−F 5.6·10⁻⁵), 8 LV (5.6·10⁻⁵), 8 T54 (4.1·10⁻⁵), 12 CUCONJ (2.6·10⁻⁵),
8 FFT_Z3 (3.7·10⁻⁵), 12 MR (2.4·10⁻⁵). Every piece would need 1 − F ≲ 7·10⁻⁶ on average. LV, LVB, T54, LU, T27
have had no 48-level runs yet.
The paper gives 15063; the notebook's printed choice gives 14583.

## Reproducing the coauthor's numbers from his own data (section 11 of the output)

* **U₋₁ 88/104/145**: equals the commented-out rows in main.tex (U_conj 60/70/90 + U⁻¹₂₇ 25/30/50 + U⁻¹₄ 3/4/5).
  Each piece is taken at its own first depth below ε, with one U_conj copy. But U_conj at 60 layers has
  1 − F = 0.143 > 0.1; the correct first depth gives 98. The U⁻¹₂₇ data is for the wrong target.
* **U× 154/473/702**: reproduced as ctrl p, q, r × 1, cd_ab × 2, ba_dc × 2, U_conj⁻¹ × 4 (his weights ÷ 12, except
  U_conj⁻¹ at 4 instead of 6). Each piece is at its own first depth, giving 154/475/702. The 0.01 entry is 2 lower,
  so one shift piece was taken at a depth with 1 − F > 0.01.
* **U_Tr 145/217/289**: equals 36L + 1 with the X₇ depths L = 4, 6, 8. That is 36 X₇ in total, not 72 + 72, with
  each X₇^k counted as one X₇.
* **U_F 221/267/313**: not reproducible. An exhaustive search over 0–3 copies per stage finds no plausible
  copy vector. The row equals 129 + 23L with the same L = 4, 6, 8 as the trace row.
* **15063**: not reachable at all with the notebook's weights and depths (exhaustive check). The notebook's
  printed choice gives 14583, and the true minimum under its own budget is 14548.

## Bugs and inconsistencies

Notebook (`minimizzazione.ipynb`; the printed result comes from cell 28):
1. The trace weight is 1. With a weight consistent with the trace circuit (144 controlled X₇, or 2×311 single
   shifts), the chosen set has Σw(1−F) = 0.29 (or 0.94), so it breaks the 0.1 budget.
2. The per-step weights are inconsistent with Lamm:2019bik. U× gets 12, where one plaquette has 6. U_F gets 2,
   where 4 links need 8. U_phase is missing.
3. The internal copy counts are wrong:
   * U_conj⁻¹ gets 6 per U×, where 3 are needed.
   * ctrl p/q/r get 1 each per U×. The value 2 needs a second (inverse) copy, so 2 each.
   * U_conj gets 4 per U₋₁ (3 with bit controls).
   * The SUM on |b⟩₄ uses ba_dc = (01)(23), which is XOR, not addition in Z₄. The +1 shift X₄ is missing (needed:
     1 X₄ + 1 X₄²).
4. The U_conj⁻¹ series (a19/b19f, plotted inv_conj) is typed numbers with no circuits. The real inverted circuits
   have the U_conj fidelities (F ≈ 0.857 up to 60 layers). This piece is 9360 of the 14583.
5. The search maximizes the weighted infidelity below the budget (`parametro >= massimo`) instead of minimizing
   the gate count. Its choice (14583) is not the minimum (14548).
6. The arrays omit archive depths (trace 5, 6; conj 8, 80, 100; ctrl r 30, 50–70, 90, 100; …) and filter each
   piece at 1 − F < 0.1 on its own.
7. Cells 31 and 33 are broken (v[14] typo, weight 6), but they never ran, so they do not affect the result.

Paper (`main.tex`):
1. Table I: the header "Gates/Inf" does not state a rule. Every row is built from a wrong per-piece copy count or
   wrong data (see above), and the U_F row cannot be reproduced.
2. "15063 layers for a real time simulation" does not say per what (it is the notebook's per-Trotter-step
   weighting). It is not derivable from the notebook.
3. Fig. circ_inverse_full shows U_conj^{b}. With the paper's U_conj(h) = VhV⁻¹ it must be U_conj^{−b}.
4. Figs. circ_mult_decomp and circ_mult_full conjugate the control register a, controlled by b′, and never restore
   it. The conjugation must be U_conj^{b} on the target a′, controlled by the control register's b. Fig.
   circ_mult_decomp also controls only on b′ = 1.
5. The d = 27 product is written ω^{p+p′+r′q} (Sec. V text, Fig. circ_mult_d27 caption). The correct form is
   ω^{p+p′+rq′}.
6. h⁻¹: ω^{−p−qr}C^{−q}E^{−r} (equations after the conjugate-gate cycles, and the U⁻¹ map) is wrong. The correct
   form is ω^{2p+qr}C^{2q}E^{2r} (Sec. IV.B). The circuit circ_uinv_d27 as I read it (D020, D200, PT, D002) gave
   2p+2qr; the coordinator reports that main.tex is now fixed.
7. Trace: Table II's class sizes (1, 2, 24, 9, 18, 18, 36 on c = 0..6) disagree with H′ = diag(3, −3/2, −1, −1/2,
   0, 1, 1/2). In that order the sizes are 1, 2, 9, 36, 24, 18, 18. "|6⟩ = the 36-element class" holds with
   Table II's labels, not with H′'s order.
8. Trace: the figure's X₇^{(k)} are powers. X₇² and X₇³ cost more than X₇ (about 8–10 vs 7–8 layers at 10⁻³).
9. FFT stage targets T_Δ27, DFT_Δ27, T_Δ54, Λ(U), Λ(S) control, and Λ(V)/Λ(V̄) phases: see
   `analysis/uf_assembly_check.py` and review/denis_questions.md item 8.

Archive: the U⁻¹₂₇ target is (p,q,r) → (p+1,r,q), not h⁻¹. Several folders hold F ≈ 0 saddle runs (ctrl p at
15/18/19, cd_ab at 3); the DP never selects them.

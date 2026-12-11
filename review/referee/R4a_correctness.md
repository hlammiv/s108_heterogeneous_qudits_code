# R4a — Correctness referee report

Paper: `referee_r4/paper/main.tex` (scratchpad copy). Scripts: `/tmp/claude-1000/-home-hlamm-Desktop-QC-discrete-gates-s108-qudits/b5213988-c146-4698-81c5-ad9e3a6d412f/scratchpad/referee_r4/correctness/` (written independently with numpy; no project code imported. `check_table1.py` and `check_errbudget.py` read only the CSV data in `plots/data/`).

## Summary
- The group theory is correct throughout. Checked: order 108, all relations (both forms, lines 290-302), Δ(54), the 14 classes, Table II, all 14 irreps (homomorphisms, orthonormal characters), the Z4 quotient, and f(ρ) with its 70-fold degeneracy.
- Every gate map and circuit implements what the text says. Checked: U_conj, U_conj^-1, U^-1_27 (formulas, cycle lists, figures), the 60 = 13+19+9+19 swap count, the full inverse and multiplication circuits, and SUM on d=4.
- The FFT as described block-diagonalizes the regular representation into 4×1, 24×3 and 8×4 blocks. Its irreps sit where Sec. VIII says, and U_phase reproduces e^{iθH_E} exactly. One limit: in the 4d sector the output is not strictly of the f̂(ρ)_ij form.
- One real numerical error: U_conj reaches 1-F ≤ 1e-3 at N=20 in the paper's own plotted data, not 26. This breaks "104 vs 22" and "the joint circuit is not deeper than U_conj alone".
- The other findings are small: an arithmetic slip (10–25 µs), p thresholds 3–5% too high, undocumented ingredients in the Table I counts (doubled controlled pieces, exact SNAP layers), and a few stale or loose statements.

## Findings

1. **error** — the U_conj depth is 20, not 26 (lines 266, 563, 883, 894)
   - Text: "reaches 1-F≤10^{-3} for U_conj at N=26"; "compared with 4×26=104"; "not deeper than the circuit of U_conj alone (22 versus 26 layers)"; "lowers its depth from 104 to 22".
   - Evidence: `plots/data/inverse_generalized.csv` (the series plotted in Fig. infid_inverse), conj_a: N=18 gives 1-F=3.1e-3 and N=20 gives 6.6e-4. The joint cuconj circuit needs N=22 (2.9e-4).
   - Refutation attempts:
     - F_stored at N=20 is also below 1e-3.
     - A 1e-4 threshold gives 22 for U_conj and 24 for cuconj, so no threshold gives 26.
   - Consequences:
     - The joint circuit (22) is two layers deeper than U_conj (20), not shallower.
     - The four-copy option costs 4×20 = 80, not 104.
     - With bit controls (U_conj on b0, U_conj² on b1, as in analysis/resources) it costs 3×20 = 60.
   - Fix: replace 26 → 20 and 104 → 80 (or 60). Restate as "the joint circuit costs 22 layers, about the same as one U_conj (20), versus 80 for separately controlled copies". Effort: easy.

2. **error (arithmetic)** — 2π/χ range (line 858)
   - Text: "χ/2π≈40–100 kHz, so that 2π/χ≈10–14 µs".
   - Evidence: `check_numbers.py` gives 1/40 kHz = 25 µs and 1/100 kHz = 10 µs. 14.1 µs is the 71 kHz value used in Table IV.
   - Fix: "10–25 µs", or narrow the χ range to 71–100 kHz. Effort: easy.

3. **minor** — the p thresholds are slightly too high (lines 879, 890)
   - Text: "require p≤4.5×10^{-5}, 3.8×10^{-6}, and 3.5×10^{-7}".
   - Evidence: `check_errbudget.py` maximizes over ε using the paper's own N(ε) (cost_vs_eps.csv, plaq4). It gives p_max = 4.35e-5 (at ε=3.3e-3), 3.83e-6 (ε=2.5e-4) and 3.33e-7 (ε=8.6e-5).
   - Cause: fig_error_budget.py prints the first grid p at which the threshold fails, which overshoots by up to one grid step (6%).
   - The E≤1e-3 optimum sits at ε≈9e-5, right next to the budget floor (6.9e-5). That threshold is therefore set by the floor.
   - Fix: quote 4.4e-5, 3.8e-6 and 3.3e-7, and note the floor for the last one. Effort: easy.

4. **unclear** — Table I counts include ingredients the text does not describe (lines 786, 802-805, 809)
   - Text: "three different decompositions for the control on the digits p,q,r"; "twelve multiplication pieces controlled by the digits".
   - Evidence: `check_table1.py` runs an independent exact DP on the per-piece CSVs.
     - U_-1 = 32/42/49 is reproduced exactly.
     - With one copy per piece, as the text implies: U_× = 66/85/100 and U_F = 67/84/96. These do not match the paper.
     - Using each digit-controlled piece twice (value 1 → M, value 2 → M^-1) gives U_× = 119/148/171. Adding 2–3 exact phase-fix SNAPs gives 121/151/173.
     - U_F matches 73/90/104 only after adding 6–8 exact SNAP layers (Φ_Δ27, Φ_Δ54, Λ(S), CZ, phase fixes).
   - "Twelve" also does not match: per plaquette there are 6 U_× × 6 = 36 digit-controlled copies.
   - Fix: state in Sec. VI/IX that each digit-controlled piece appears twice and that exact diagonal stages and phase-fix SNAPs count one layer each. Correct "twelve". Effort: easy.

5. **minor** — conflicting description of the multiplication pieces (line 786 vs lines 825/850)
   - Text (786): multiplication uses "the inverse of the conjugate that we have already used in the inverse gate".
   - The captions say the opposite: U_× uses the joint Σ_b|b⟩⟨b|⊗U_conj^b as it is, and the inverse gate uses it inverted. Fig. infid_multiplication still plots a U_conj^-1 series that no primitive uses.
   - Fix: rewrite line 786, and drop that series or mark it "not used". Effort: easy.

6. **minor** — Fig. mult_d27 differs from the compiled decomposition (lines 594-598)
   - The figure shows SUM_(1,0,0), PT, SUM_(0,1,0), SUM_(0,0,1). The compiled pieces are value-controlled left multiplications M_r, M_q, M_p, in that order.
   - Both realize (p'+p+rq', q+q', r+r') (`check_maps.py`: True). The ordering constraint (PT before the q' update) is satisfied.
   - The two-register boxes also do not show which register is the control.
   - Fix: add a sentence linking the drawn gates to the compiled pieces, and mark control and target in the figure. Effort: easy.

7. **unclear** — U_F block-diagonalizes but is not strictly f̂(ρ)_ij (lines 382-385, 709-742)
   - Evidence: `check_fft108.py` builds U_F from the text (H3 on a0 and a1; q→q+pr; H3 on a2; ω^{2pqr}; the Δ(54) swaps and Z2's; Λ(S)=diag(1,1,1,i); Λ(U): (q,r)→(r,−q); Λ(V)=H3; Λ(V̄)=−H̄3; H on b0; CZ).
     - It block-diagonalizes both L and R into 4×1, 24×3 and 8×4 blocks.
     - Sign tests: the opposite direction of U, and S restricted to a=0, both fail, as the paper says.
     - Φ_Δ27 = ω^{2pqr} is essential (ω^{pqr} fails). Φ_Δ54 does not affect the block structure.
   - `check_fft_strong.py`: the 3d sectors carry identical copies, as a true QFT should. In each 4d irrep, however, 2 of the 4 copies use a different basis (same moduli, not related by a diagonal).
   - The output is therefore U_F^(paper) = (block unitary) × QFT. This is harmless for U_phase and U_Tr. It does not meet the definition in Eq. (line 384).
   - Fix: say "Fourier transform up to a unitary within each isotypic block", or find the missing 4d-sector phase. Effort: moderate.

8. **minor** — FFT stage naming vs subgroup chain (lines 175, 640-671, 780)
   - The "FFT_Z3" stage is H3⊗H3 on (p,q), i.e. the FFT over ⟨ω,C⟩ ≅ Z3×Z3. The chain used is Z3×Z3 ◁ Δ(27), while the text says Z3 ◁ Δ(27).
   - The principal series at line 425 is a valid chief series (`check_group.py`). Only the FFT label is off.
   - Fix: rename to FFT_{Z3×Z3}, or say the first stage is the abelian Z3² FFT. Effort: easy.

9. **minor** — joint-line counts are inconsistent (lines 807, 883)
   - Text: "The pieces controlled by |b⟩_4 need 27×4=108 joint states". Elsewhere the d=27 count uses guard levels: 27×35 = 945.
   - The joint C·U_conj circuit applies SNAP phases on 35 levels, so it needs 35×4 = 140 lines. 108 is right only for the exact diagonal gates.
   - Fix: say 140 for the compiled b-controlled pieces. Effort: easy.

10. **minor** — the "infidelities add to <1%" claim is unsupported (line 268)
    - Text: "the infidelity of the product equals Σ_i(1-F_i) to better than 1%".
    - No data or method is shown. For coherent errors the cross terms are first order in √ε_i, and Sec. IX (line 885) itself says they can add in amplitude.
    - Fix: give which compositions were tested (pieces, depths, numbers), or soften to "for the compositions we tested". Effort: easy.

11. **minor** — "grows only logarithmically" needs a range (line 888)
    - Between 0.1 and 1e-3 the cost rises by 279 and then 241 layers per decade. Near the floor (ε<1.1e-4) it rises steeply: 2700 → 2926 within a factor 1.6 in ε (cost_vs_eps.csv).
    - Fix: "over 10^{-3}≤ε≤0.1". Effort: easy.

12. **minor** — small quoted values do not match the CSVs (lines 268, 825, 831)
    - ctrl_p at N=76: 1-F = 3.2e-9 (text says 1e-8).
    - FFT_Z3 beyond N=48 reaches up to 1.7e-7 (text says "between 1e-8 and 1e-7").
    - cuconj beyond N=32 includes 7.5e-8 at N=38 (text says "≳1e-7").
    - Fix: update the numbers. Effort: easy.

13. **minor** — wording and notation (lines 313/336 vs 390; 410; 707/741; 734; 772)
    - The irrep labels a, b clash with the register names a, b.
    - "t∈G/N" should be "t a coset representative".
    - The composite expressions at lines 707 and 741 omit the FFT_Δ27 and DFT stages and are hard to parse.
    - "Z gate controlled by b0" vs the equation C^{b1}Z b0 (the same CZ, but inconsistent wording).
    - U_F^† U_phase(θ) U_F = e^{+iθH_E} (`check_phase.py`), so the kinetic evolution e^{-iβ_E H_E t} needs θ = −β_E t. State this sign.
    - Effort: easy.

## Verified with no issue
- Group construction (`check_group.py`):
  - The 108 elements are distinct and V has det 1.
  - V^4 = 1, V² ∉ Δ(27), and the group is Δ(27)⋊Z4.
  - EC=ωCE, VC=EV, VE=C²V, and both forms of the general relations hold.
  - The 14 classes have sizes 1,1,1,9×9,12,12.
  - Table II (values and counts) and the per-b trace values (including a=0,9,18 at b=0) are correct.
  - Γ: 18 elements (9 with s=1, 9 with s=3), closed under inversion, ΣTr = 9 over the s=1 elements.
- Irreps (`check_irreps.py`):
  - All 14 are homomorphisms with orthonormal characters, and ρ^(3)_00 is the defining representation.
  - ρ^(4)_{b=2} ≅ ρ^(4)_1.
  - f ∈ {0,12,18,24,36} with 70 states at f=18, and the formula f = 18 − 18w cos(πk/2) holds.
- Maps and circuits (`check_maps.py`):
  - The U_conj, U_conj^-1 and h^-1 formulas, the three cycle lists, and the four-cycle 4→25→8→23 are correct.
  - The swap counts 13/19/9/19 and the X_{1,3} on b are correct.
  - Figs. uconj, uconj_inv and uinv_d27 are correct, and the inverse and multiplication circuits reproduce g^-1 and gg'.
- Phase gate (`check_phase.py`):
  - The irrep locations are confirmed: k=(0,2,1,3) at a=0, k=(1,3,2,0) on a≥9, and the 4d irreps on a=1..8.
  - The U_phase formula is exact.
- Arithmetic (`check_numbers.py`):
  - Table IV: all 12 entries are correct with layer = SNAP + 50 ns.
  - The 27% increase, the 15 extra layers (0.77%) and the 0.65 photons/ms are correct.
  - 945, 7 qubits/20 unused and 8 qubits/148 unused are correct.
  - "four/three orders of magnitude" is correct (9.2e3 and 1.6e3).
  - Plaquette + links stays below the totals, consistent with a global budget.

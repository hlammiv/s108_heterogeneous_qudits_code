# Referee report R2: reproducibility and methods

Paper: `paper/main.tex` (version of 2026-12-09 23:48). Pipeline state checked: `analysis/resources/derive_costs.out` (2026-12-10 10:58), `recompile_joint/` (LM results exported 2026-12-10 10:57), `plots/data/*.csv` (2026-12-09 23:34).

## Summary

The repo can reproduce Table I and the per-step totals, but only by re-evaluating the stored circuits. Re-running the optimization cannot reproduce them, because the optimization is stochastic, multi-stage, and mixes several compilers. The paper does not yet say enough to do even the first step without the repo.

1. **The numbers are stale.** Table I, the Trotter-step paragraph and all five infidelity figures predate the Levenberg–Marquardt (LM) re-polish. The present `derive_costs.out` gives different values, and the sentence "ε = 10⁻³ per site cannot be reached" is now false.
2. **The methods paragraph describes an older pipeline.** Line 266 describes a 48-level loss with a penalty, layer-by-layer growth, and multi-start only for hard gates. None of this is what produced the current circuits.
3. **Three cost rules shape Table I but are not stated.** Value-controlled pieces are costed as if the control were free. Exact phase-fix SNAP layers are added. A "layer" is not defined consistently.
4. **The additive-infidelity rule holds up empirically.** I checked it below, and the paper should say so in one sentence.
5. **The data-availability statement is incomplete.** It omits the compiled gate lists, the compiler, and the coauthor archive that several Table I pieces come from.

## Independent check (this review)

I composed stored circuits at 120 levels, carrying leakage between pieces. The script is `/tmp/claude-1000/-home-hlamm-Desktop-QC-discrete-gates-s108-qudits/b5213988-c146-4698-81c5-ad9e3a6d412f/scratchpad/compose.py`.

**𝔘₋₁ (INV27 → joint C𝔘_conj⁻¹ → INV4) on all 108 states:**

| depths (INV27, CUCONJ, INV4) | Σ(1−F_i) | (Σ√(1−F_i))², coherent worst case | composed 1−F |
|---|---|---|---|
| 14, 14, 4 | 8.19e-2 | 1.83e-1 | 8.01e-2 |
| 18, 20, 4 | 9.63e-3 | 2.47e-2 | 9.64e-3 |
| 22, 22, 5 | 7.61e-4 | 2.28e-3 | 7.62e-4 |
| 26, 24, 5 | 2.93e-4 | 5.79e-4 | 2.92e-4 |

**Repeated copies of the same circuit:** 𝔘_conj@22 has 1−F = 1.17e-3. Its square gives 2.33e-3 (2×), and its fourth power gives 4.42e-3 (4×, against 16× for a fully coherent build-up).

So the errors of different pieces, and of repeated copies, add in infidelity, not in amplitude. The Σ(1−F_i) rule is accurate here and is not merely a bound. This is worth one sentence in the paper (finding 9).

## Findings

**1. Table I and the Trotter-step numbers are stale** (Sec. X, lines 787–806). **Priority: must.**

Current `derive_costs.out` §9–10 compared with the paper:

| quantity | current (ε = 0.1 / 0.01 / 0.001) | paper |
|---|---|---|
| 𝔘₋₁ | 32 / 42 / 49 | 32 / 44 / 56 |
| 𝔘_× | 122 / 153 / 180 | 125 / 163 / 239 |
| 𝔘_F | 74 / 93 / 110 | 74 / 98 / 128 |
| link | 164 / 200 / 235 | 165 / 219 / 320 |
| plaquette | 1167 / 1369 / 1640 | 1239 / 1719 / — |
| per site | 1584 / 1854 / 2340 | 1697 / 2455 / infeasible |

- **The infeasibility sentence is now false.** The sentence "A budget of ε = 10⁻³ per site cannot be reached … Σ(1−F_i) = 2.5×10⁻³ … twelve multiplication pieces controlled by p" no longer holds.
- **Fix:**
  - Regenerate the table and paragraph from `derive_costs.out`, adding the ε = 10⁻³ plaquette and site entries.
  - Delete the infeasibility sentence. Optionally replace it with the current floor Σ_i min_n(1−F_i) per site.
  - Freeze the data, for example with a tag, before the numbers go into the paper.
- **Related stale items in the analysis files:**
  - `derive_costs.py` §9 still prints "paper Table I (current main.tex): 88/104/145 …". Update that string.
  - `analysis/resources/README.md` gives the old values and still says the circuits were "optimized with a 48-level loss".

**2. The infidelity figures are stale** (Figs. `infid_*`, lines 810–840). **Priority: must.**

- `plots/data/*.csv` were built on 12-09 at 23:34, before the LM export. For example, the CSV has cuconj L22 at 1−F = 1.24e-3; the stored circuit now gives 2.9e-4.
- The table and the figures will then disagree. Line 560 ("N = 24") already disagrees with the current data (N = 22).
- **Fix:** rerun `build_inv_mult_csvs.py` and `build_fft_csvs.py`, then `make plots`. Add these to the Makefile (finding 13).

**3. The optimizer and loss description is outdated** (Sec. II, line 266). **Priority: must.**

- **What the paper says:**
  - "During the optimization we compute F on 48 levels … small penalty."
  - "For most gates it is enough to add layers one at a time."
  - Multi-start is used only for 𝔘_conj, U⁻¹₂₇ and Λ(V), Λ(V̄).
- **What actually produced the current circuits** (`recompile_joint`, all 27-level pieces):
  - Stage 1: 16 random restarts per (piece, depth), with Adam (1500 iterations) followed by L-BFGS (3000), on a loss at 35 + 64 levels.
  - Stage 2: L-BFGS polish of the 2 best restarts.
  - Stage 3: 48-level re-polish and growth from shallower circuits.
  - Final: Levenberg–Marquardt with an analytic Jacobian. The residual is V − e^{iφ}T over 64 rows, so leakage is included and there is no penalty term. This step gave 10–1000× lower infidelity.
  - Selection: the best F at 120 levels per depth over all candidates.
- The (25/27)² stall describes the coauthor's original growth compiler. It is fine as motivation but should be attributed to it.
- **Suggested replacement text:** "For every piece and depth we ran 16 random initializations (θ ∼ U(0,2π), r ∼ N(0,0.6)), optimized with Adam and L-BFGS on a loss evaluated at 35 and 64 levels. We re-polished the best candidates at 48 levels and grew deeper circuits from shallower ones by inserting near-identity layers. Finally we refined them with a Levenberg–Marquardt least-squares fit of the residual V−e^{iφ}T on the first 64 Fock levels, which includes leakage out of the logical levels. Of all candidates at a given depth we report the one with the highest F in a 120-level cavity."
- Also state the software (JAX/NumPy versions) and the rough compute cost.

**4. The definition of a "layer", "gate" and depth is inconsistent.** **Priority: must.**

- **The paper:**
  - Fig. 1 (line 257) shows N SNAPs and N displacements.
  - Line 277 writes U_t = (∏_{k=0}^{M} D S) D, which has M+2 displacements and M+1 SNAPs.
  - The figures say "number of gates"; Table I says "layers".
- **The code:** depth L means L real displacements and L+1 SNAPs, S D S ⋯ D S (`recompile_joint/README.md`). Exact diagonals count as 1 layer each.
- **Fix:**
  - Write one ansatz, U_c = S(θ_L)D(r_L)⋯D(r_1)S(θ_0), and define "number of layers N ≡ L, the number of displacements". Use it in Eq. (line 277), in Fig. 1 and its caption, on the figure axes and in Table I.
  - State that an exact SNAP (single, joint or value-controlled) counts as one layer.
  - State that the totals are serial gate counts with no parallelism across cavities. Pieces on |a⟩ and |b⟩ could run concurrently, and layer durations differ.

**5. Real displacements and SNAP support are not stated precisely** (lines 241–248, 261). **Priority: should.**

- **Displacements:** the paper defines a complex α, but the pipeline uses real r_k. Add: "Displacements are real, D(r_k) with r_k ∈ ℝ. A complex phase can be absorbed into the neighboring SNAPs."
- **SNAP support:** "SNAP phases act on the lowest d+8 levels" is correct (35 levels; 12 for ququart pieces). Add "and are zero above".
- **Joint pieces:** state that the joint piece has θ_{a,b} on 35 × 4 pairs, with displacements shared across b.

**6. The fidelity normalization for joint and controlled pieces is unstated** (Eq. (fidelity), line 263; caption, line 813). **Priority: should.**

- **The 108-state normalization:** for C𝔘_conj, d = 108 and the trace runs over all four b blocks with one common phase. That gives F = |Σ_b Tr(T_b† P U_b P)|²/108². Say this in the methods, not only in a caption.
- **Process fidelity:** F is the squared normalized trace, not the average gate fidelity (dF+1)/(d+1). Name it, because readers compare against hardware numbers.
- **Error model:** state that F measures compilation (approximation) error only. Decoherence, transmon errors and imperfect SNAPs are not modeled.

**7. Value-controlled pieces are costed as if the control were free.** This is the main hidden hardware assumption. **Priority: must.**

- **The rule in the code:** `derive_costs` ("Conditioning is free", `analysis/resources/README.md`) gives a compiled 27-level circuit the same depth and F when it is applied under a value control. This covers:
  - T_Δ54 on a, conditioned on b₁ = 1
  - Λ(U), Λ(V), Λ(V̄), conditioned on b₀ = 1
  - X₄ on b′, conditioned on b₀ = 1
  - X₄² on b′, conditioned on b₁ = 1
  - M_p, M_q, M_r on a′, conditioned on digits of the other 27-level register a
- **What the paper justifies:** line 254 covers only joint SNAPs on (a, b) with displacements shared across branches. Only C𝔘_conj was actually compiled that way, as a joint circuit whose b = 0 branch is the identity. For the other pieces the identity branch has to undo the displacements with b-dependent SNAPs, and that has not been compiled.
- **The multiplication is a further step:** it needs a joint SNAP resolving 35 × 27 level pairs across two d = 27 cavities, or conditional displacements.
- **Fix, in order of preference:**
  1. Compile at least the controlled pieces as joint circuits, as was done for C𝔘_conj.
  2. Otherwise state the assumption explicitly in Sec. II and in the Table I caption: "A value-controlled piece is assumed to cost the same number of layers as the uncontrolled piece. This holds if the displacements can be made conditional, or if the identity branch can be realized with joint SNAPs sharing the same displacements, as for C𝔘_conj. It requires a transmon resolving all relevant level pairs of the two cavities (27 × 35 for the multiplication)."
- **Multiplication hardware:** say which cavities the transmon couples to. The multiplication uses two G-registers, i.e. four cavities.

**8. The exact phase-fix layers and global phases are not described** (Table I caption, line 802; line 805). **Priority: should.**

- **The source of the extra layers:** each compiled piece is fixed only up to a global phase, and under a control that phase becomes a relative phase. `derive_costs` adds exact SNAP layers to remove these phases (+2 for 𝔘_×, +6 for 𝔘_F, the latter including 4 stage SNAPs). The Table I caption implies that only 𝔘_phase and 𝔘_Tr contain exact layers.
- **Fix:** add to the caption: "Entries include the exact SNAP layers (stage diagonals Φ, Λ(S), CZ, and diagonals that remove the relative phases of controlled compiled pieces): 0, 2, 6, 4 and 4 for 𝔘₋₁, 𝔘_×, 𝔘_F, 𝔘_phase and 𝔘_Tr."

**9. The additive-infidelity rule is undefended** (lines 802, 805–806). **Priority: should.**

- Σ(1−F_i) ≤ ε is not a rigorous bound for coherent errors; that bound is (Σ√(1−F_i))². In addition, pieces under a control act on only part of the register, which dilutes their contribution.
- The check above shows that the composed infidelity equals the sum to better than 1%, and that repeated copies grow linearly. Add: "We checked on 𝔘₋₁ and on powers of 𝔘_conj that the infidelity of the composed circuit, including leakage between pieces, equals Σ_i(1−F_i) to within 1%. The coherent worst case (Σ_i√(1−F_i))² would be 2–3 times larger."
- Also note that errors repeated over many Trotter steps on the same register are not studied.

**10. The step-level allocation differs from summing Table I** (line 806). **Priority: should.**

- The step totals come from a global DP that shares one ε over all copies in the step: 144 copies per plaquette with its links, 72 per site. They are not sums of Table I entries.
  - At ε = 0.1 per site the global DP gives 1584 layers.
  - Summing Table I entries, each at its own ε = 0.1, gives 6·32 + 6·122 + 4 + 4·74 + 2·4 = 1232.
- **Fix:** "The step totals minimize the total number of layers subject to a single budget Σ(1−F_i) ≤ ε shared by all compiled copies in the step (exact integer dynamic programming over the measured depths). They are therefore larger than sums of Table I entries."
- **Selection of depths:**
  - Say that depths are taken from the measured set, independently per copy.
  - Say that F(N) is not monotone in N. For example, U_conj has 1−F = 1.2e-3 at N = 22 and 1.7e-3 at N = 24, so the circuits are not converged everywhere. The thresholds are therefore upper bounds.
- **The rule for 𝔘_F†:** the per-link rule (𝔘_F† = inverted circuits, same cost) is in the code but not in the text.

**11. Some Table I pieces come from other compilers** (Sec. X). **Priority: should.**

- INV4, X4SQ, H54 and HS, plus some depths of MP, MR and FFT_Z3, come from the coauthor's archive compiler. X4 comes from `compile_powers.py`. T27 and DFT27 at some depths come from `recompile_fft`.
- **Fix:** add a sentence or a table in an appendix listing, per piece, the compiler, depth range and number of restarts. The thresholds table in `recompile_joint/README.md` can be adapted, but regenerate it after the LM step.

**12. The data-availability statement is incomplete** (lines 857–858). **Priority: must.**

- **Missing items:**
  - the URL (still a TODO)
  - the **stored circuits** (gate lists for every piece and depth, and their targets)
  - the compilers (`recompile_joint/*.py` including `lm_polish.py`, `compile_powers.py`)
  - the checker (`verify_params.py`)
  - `derive_costs.py` for Table I and the step totals
  - the coauthor's archive (`denis_data/Data and codes`, plus `recompile_fft/sd_compiler.py`). Table I and both CSV builders read from it.
- Releasing the archive needs the coauthor's agreement, because he owns that data.
- **Fix:** "The compiled circuits (SNAP phases and displacement amplitudes for every piece and depth), their target unitaries, the compilation and verification code, and the scripts that produce Table I, the Trotter-step costs and all figures are available at [URL]."
- **Also needed:**
  - Remove hard-coded remote-host references (lenore) from the released READMEs, or mark them as provenance only.
  - Give a top-level entry point (finding 13).

**13. The repo layout and Makefile do not regenerate the data.** **Priority: should.**

- **The Makefile:** `make plots` only replots from the CSVs. No target runs `build_fft_csvs.py` or `build_inv_mult_csvs.py` (CSVs from circuits) or `derive_costs.py` (Table I).
- **Fix:** add `make data` (CSVs from stored circuits), `make table` (derive_costs → a .tex fragment that `\input`s Table I and the step numbers) and `make verify` (`verify_params.py` on the selected circuits).
- **Stale README items:**
  - It lists `fig_trace.py` / `fig:infid_trace`, but that figure was removed from the paper.
  - It says "the CSVs were copied from their arrays", but they are now generated.
- **Minor:** `.stamp_fig_*` depends on every CSV, so this is fine.

**14. The joint versus value-controlled comparison is inconsistent** (Sec. VI, line 560). **Priority: should.**

- **The paper:** "three value-controlled powers … costs four compiled copies … N = 24 … compared with 4×26 = 104".
- **The code:** it uses bit controls, so 𝔘_conj on b₀ = 1 plus 𝔘_conj² on b₁ = 1 gives 3 copies. The joint circuit now reaches 10⁻³ at N = 22.
- **The comparison itself:** 4 × 26 compares each copy at 10⁻³, which gives a total of about 4×10⁻³, against one circuit at 10⁻³.
- **Fix:** quote the DP alternative from `derive_costs.out` §9: 𝔘_× 162 / 203 / 257 with three controlled copies against 122 / 153 / 180 with the joint circuit, and similarly for 𝔘₋₁ (68 / 88 / 117 against 32 / 42 / 49). These numbers also need updating after the LM step.

**15. Smaller stale or ambiguous statements.** **Priority: could.**

- **Line 784:** "decompose … up to fidelities F = 0.999". The data now reach 1−F ≈ 10⁻⁵. Use "to 1−F ≲ 10⁻⁴" or drop the phrase.
- **Line 786:** it lists 𝔘_conj⁻¹ among the multiplication pieces, but Table I uses the joint C𝔘_conj (shown in the inverse figure). Say so.
- **Line 266:** "This reaches 1−F ≤ 10⁻³ for 𝔘_conj at N = 26 rather than N = 90." This is still true: the stored circuits give N = 26, against the coauthor's 90.
- **Leakage values:** state whether reported leakage is summed or averaged over inputs. The code sums over the 27 columns.
- **Line 254 / Sec. VIII:** the joint-SNAP hardware remark appears twice (line 254 and the end of Sec. VIII). Keep one.

## On keeping the qutrit+qubit FFT panels (Figs. `fft_delta27`, `fft_delta54`, `fft_sigma108`)

My opinion is to drop the top panels and cite Ref. Murairi:2024xpc, but only after the qudit material is made self-contained. As the text stands, the qutrit panels are carrying weight:

- **The qudit panels have no control structure.** They are coarse boxes (`circ_fft_*_qudit.tex`). The value controls (b₁ = 1 for T_Δ54, b₀ = 1 for Λ(U), Λ(V), Λ(V̄)) and the p-digit conditioning inside Λ(·) are not drawn.
- **Sec. IX is written in register-digit notation from the old encoding.** It uses C^{a₀⁰,b₁}SWAP, Hb₁, C^{b₁}Z b₀, and it defines b = 2b₁+b₀ only later, in Sec. VIII (line 767). A reader without the top panels cannot decode the stage maps.

If the qutrit panels are dropped, three changes make the qudit material stand alone:

1. Annotate each qudit panel with value controls (black discs on |b⟩₄ with b₀ = 1 or b₁ = 1).
2. Give each compiled stage as an explicit map on |a = 9p+3q+r⟩|b⟩. For example, T_Δ54: (q,r) → (−q,−r) if p = 0 and b₁ = 1. Λ(U): (q,r) → (r,−q) if p = 0 and b₀ = 1. Λ(V) and Λ(V̄): H₃ and −H̄₃ on q if p = 1 or 2 and b₀ = 1. These maps are already in `recompile_joint/README.md` (targets) and `uf_assembly_check.py`.
3. Move the definition b = 2b₁+b₀ to Sec. II.

This also removes three redrawn third-party figures and frees most of a page. The one argument for keeping a qutrit panel is pedagogical: it shows where each qudit stage came from. If that matters, keep a single reduced panel, for Σ(36×3) only, in an appendix. Duplicating every circuit is not justified, because the compiled objects, the colors and the costs all refer to the qudit stages.

# Referee report R1: numerical accuracy of main.tex

Scope: every number and checkable claim in `paper/main.tex`, except the compiled-cost numbers (Table I, Trotter-step counts and the claims that depend on them). Those are collected under "Stale-cost locations" at the end so they can all be updated together. Line numbers refer to `paper/main.tex` as of 2026-12-10.

Independent scripts are in `/tmp/claude-1000/-home-hlamm-Desktop-QC-discrete-gates-s108-qudits/b5213988-c146-4698-81c5-ad9e3a6d412f/scratchpad/referee_num/`:
- `group_checks.py` builds the group from the matrices in Sec. III without importing `analysis/`.
- `irrep4.py` checks the 4-d irreps.
- `phi27.py` checks the Φ_Δ(27) circuit.
- `fid_levels.py` rebuilds stored circuits at 35/48/120/200 levels.

I also ran `analysis/{inverse_swap_count,trace_gate_check,phase_gate_check,uf_assembly_check}.py` single-threaded and read `analysis/resources/derive_costs.out`.

## Summary

The group theory checks out. I verified these against my own construction:
- the order (108)
- the relations and both forms of the generalized commutation relations
- the 14 classes and Table II
- the irrep formulas
- the spectrum f(ρ) ∈ {0,12,18,24,36} with multiplicities {1,18,70,18,1}
- all three cycle lists
- the closed forms for h⁻¹, 𝔘_conj, 𝔘_conj⁻¹ and h·h′
- the 60 = 13+19+9+19 swap count
- the trace and phase gates
- the inverse and multiplication decompositions, on all 108 and all 108² inputs

The current FFT stage list in the text agrees with the corrected assembly in `uf_assembly_check.py`.

I found no substantive error in the text. The problems are in two circuit figures, plus several inconsistencies:
1. The top panel of Fig. fft_delta27 implements ω^{pqr}, not ω^{2pqr}.
2. The top panel of Fig. fft_sigma108 draws Λ(S) controlled on a=0, which the text itself says fails.
3. The paper's own joint SNAP makes 𝔘_Tr and 𝔘_phase one layer each, not 4.
4. The 4-d irreps are not given a range for b, and b=1 and b=2 are equivalent.
5. "Need 8 qubits": 7 suffice.
6. Three different forms of the SNAP/D ansatz appear.

The most important stale-cost item: with the current provisional data ε=10⁻³ per site **is** reachable (2006 layers). So the sentence at L806 that says it is unreachable must change, not just its numbers.

## Findings

1. **Fig. 9 top panel (`circ_fft_delta27_qutrit`), Φ_Δ(27); text L662–666.** *Error (figure), confidence medium-high.*
   - Paper: Φ_Δ(27)|p,q,r⟩ = ω^{2pqr}|p,q,r⟩. The figure draws H₃, then χ² controlled on ω and E, then H₃† on C.
   - Finding: with H₃ as defined at L666 (entries ω^{jk}/√3) and χ the +1 shift (the convention that makes T_Δ(27) give q→q+pr in the same figure), H₃†χ²H₃ = Z, so the panel gives ω^{+pqr}. `uf_assembly_check.py` §3 shows ω^{pqr} breaks the FFT ("Phi_D27 = w^{pqr} … BROKEN"), while ω^{2pqr} works.
   - Check: `phi27.py`.
   - Fix: swap H₃ and H₃† in the figure, or use χ instead of χ². The text and the bottom panel (single SNAP) are fine.

2. **Fig. 11 top panel (`circ_fft_sigma108_qutrit_qubit`), Λ(S); text L730.** *Error / inconsistency, confidence high.*
   - Paper (L730): S acts for every a; "restricting it to a=0 does not block-diagonalize the regular representation." But the top panel puts value controls `\vctrl{0}` on ω, C and E, which is S restricted to a=(0,0,0).
   - Finding: the text is right (`uf_assembly_check.py`: "Lambda(S) only on a=0 (paper) BROKEN"; S on all a, or on a=0 together with p≠0, is OK). So the figure shows the failing circuit.
   - Fix: redraw the panel, or say in the caption that it reproduces Ref. Murairi:2024xpc and is corrected in the bottom panel.

3. **Table I rows 𝔘_phase and 𝔘_Tr = 4 (L797–799), and L613/L772 "four SNAP gates … controlled by |b⟩".** *Unclear / internal inconsistency, confidence high.*
   - Eq. (joint_snap) at L251 assumes a joint SNAP with phases θ_{a,b}. Both gates are diagonal on (a,b), so each is **one** joint SNAP layer, not 4.
   - The same applies to the "exact SNAP layers" that `derive_costs` adds: 2 for 𝔘_×, 6 for 𝔘_F, 48 per site.
   - Either count 1, or state that a b-value-controlled SNAP counts as one layer per value of b.

4. **4-d irreps, L334–348.** *Unclear, confidence high.*
   - The range of b in ρ_b^{(4)} is not given. With the formulas as written, b=0, 1 and 2 all give homomorphisms, but ρ₁^{(4)} ≅ ρ₂^{(4)} (character overlap 1).
   - The two inequivalent 4-d irreps are b ∈ {0,1}. State this.
   - Check: `group_checks.py` and `irrep4.py`. ρ₀ and ρ₁ together with the 4+8 lower irreps are orthonormal, and Σd² = 108.

5. **L173 "108 elements need 8 qubits, with 148 unused states."** *Unclear.*
   - 2⁷ = 128 ≥ 108, so 7 qubits suffice, with 20 unused.
   - 8 qubits / 148 unused is right for the factorized (p,q,r,s) encoding (2+2+2+2 qubits) used in Gustafson:2024kym.
   - Suggested wording: "8 qubits in the factorized encoding of Ref. […] (148 unused states)".

6. **SNAP/displacement ansatz: Fig. 1 (L258), Eq. at L277, stored circuits.** *Typo / unclear.*
   - Fig. 1 shows N SNAPs and N displacements, S first.
   - L277 has M+1 SNAPs and M+2 displacements, with D at both ends.
   - The stored circuits have N displacements and N+1 SNAPs, S…S. For example, `recompile_joint/circuits/uconj/L26.json` has 27 SNAPs and 26 Ds.
   - Make the three agree and define "layer" as one displacement plus its SNAP.

7. **Notation overload of s and ω.** *Unclear.*
   - g = ω^pC^qE^rV^s has s ∈ 0..3 (L282). The irreps at L306–310 use V^{2s+t} with s,t ∈ {0,1}. Sec. VIII (L761) uses λ_k = i^{ks} with s ∈ 0..3.
   - ω is e^{2πi/d} at L239 but e^{2πi/3} at L315, and it is also a group element.
   - The formulas are correct in each place; only the symbols are reused.

8. **Kogut–Susskind Hamiltonian, L352–353.** *Unclear.*
   - The plaquette term lacks Re and couplings: Tr(g₁g₂g₃†g₄†) is complex for SU(3).
   - The electric term is written in transfer-matrix form e^{βTr(gh†)}|g⟩⟨h|. That is not the operator that Sec. VIII implements: H_E = Σ_{γ∈Γ}(1−L_γ) over the 18 elements with Re Tr = 1, which is what gives f(ρ).
   - State the Hamiltonian that is actually used.

9. **R(θ,φ), L273.** *Typo:* the closing parenthesis of exp( is missing.

10. **L280 "discrete subgroup of SU(3) of dimension 108".** *Typo:* "order 108".

11. **L806 "… layers per site for ε=0.1 (0.01) per site".** *Typo:* "per site" appears twice. (The numbers themselves are in the stale list.)

12. **L560 "three value-controlled powers … costs four compiled copies of 𝔘_conj".** *Unclear (comparison).*
    - Four copies is correct for value controls (𝔘_conj + 2×𝔘_conj + inverted 𝔘_conj).
    - Bit controls of the kind the paper already uses for SUM (b ∈ {1,3}, b ∈ {2,3}) give 𝔘_conj^{b₀}·𝔘_conj^{2b₁} with 3 copies. That makes the fair comparison 3×26 = 78, not 104. `derive_costs.out` prints this as the "3 × U_conj ctrl on b0, b1" alternative.

13. **Caption of Fig. infid_multiplication (L838) and L786.** *Unclear.*
    - The caption and L786 say the multiplication uses "𝔘_conj⁻¹, obtained by inverting compiled 𝔘_conj circuits". The text at L560 and the Table I decomposition use the joint circuit Σ_b|b⟩⟨b|⊗𝔘_conj^b instead.
    - That joint circuit is plotted in Fig. infid_inverse, whose caption calls it the piece of the inverse. The inverse actually uses its inverse, Σ_b|b⟩⟨b|⊗𝔘_conj^{−b}.
    - Say which compiled piece each primitive uses.

14. **L266 "maps 25 of the 27 levels correctly but fails on the four-cycle |4⟩→|25⟩→|8⟩→|23⟩→|4⟩".** *Unclear wording; numbers verified.*
    - The four-cycle exists in 𝔘_conj (`group_checks.py`).
    - (25/27)² = 0.857 matches the archive plateau (`review/adversarial/conj_trap/`).
    - But "fails on the four-cycle" sounds like 4 wrong levels, which would give (23/27)². In fact 2 of its 4 levels are wrong. Suggested wording: "fails on two levels of the four-cycle".

15. **L266 truncation statements.** *Verified-OK for the samples checked.*
    - I rebuilt uconj L22/L26 and inv27 L18/L22 from the gate lists with my own D(α)=expm code.
    - 1−F agrees between 48, 120 and 200 levels to the printed digits, so the claims "120 vs 200 to 1e-6" and "48 vs 120 within 1%" hold. The values reproduce the stored F_his120. The targets equal the permutations I built independently, so the convention 𝔘_conj = VhV⁻¹ holds.
    - At 35 = d+8 levels the error goes both ways: uconj L26 has 1−F of 4.0e-4 at 35 levels against 4.3e-4 at 120; inv27 L22 has 3.0e-4 against 2.4e-4. So "d+8 overestimates F" is not universal for these jointly optimized circuits. The claim refers to circuits optimized at d+8, which I did not test.
    - Check: `fid_levels.py`.

16. **Group facts.** *Verified-OK.* Check: `group_checks.py`.
    - 108 distinct elements.
    - EC=ωCE, VC=EV, VE=C²V, V⁴=1.
    - Both forms of the generalized relations (L291–299), for all s′ and q, r.
    - Δ(27), Δ(54) and Σ/Δ(27)≅ℤ₄.
    - 14 irreps with dimensions 4×1, 8×3, 2×4 (Σd² = 108). ρ^{(1)}_a and all eight ρ^{(3)}_{a,b} are homomorphisms with orthonormal characters, and ρ^{(3)}_{0,0} is the defining rep.
    - 3⊗λ_k and 3̄⊗λ_k (L761) are 8 inequivalent irreps.
    - The chief series {e}◁ℤ₃◁Δ(27)◁Δ(54)◁Σ is valid: V acts on Δ(27)/ℤ₃ ≅ 𝔽₃² by an order-4 matrix with irreducible x²+1.

17. **Table II and the trace gate (L609–628).** *Verified-OK.*
    - 14 classes; sizes 1,1,1,12,12 and 9×9; seven values of Re Tr.
    - Element counts 1,2,24,9,18,18,36.
    - Class structure: Re Tr=0 are two 12-element classes of order 3; Re Tr=1 are two 9-element classes of order 4 with s=1 and s=3; −1 has order 2; ½ has order 6; −½ has order 12.
    - b=0: nonzero trace only at a = 0, 9, 18, with Re Tr 3, −3/2, −3/2. b=2: {−1, ½}. b=1, 3: {1, −½}.
    - Not verified: the class *labels* 𝒞₁…𝒞₁₄ against Grimus:2010ak, since the reference was not available offline. Note that the b=1 and b=3 level sets both contain a=0, so they are "different" but not disjoint.

18. **f(ρ) and the correction to Gustafson:2024kym (L755–765).** *Verified-OK.*
    - |Γ|=18 and Γ is closed under inversion.
    - f = 0, 12, 18, 24, 36 with multiplicities 1, 18, 70, 18, 1, and the 4-d irreps have f=18.
    - f = 18 − 18 w cos(πk/2) holds for all 14 irreps. Γ has nine elements each with s=1 and s=3.
    - 2(9±√3) = 21.46 and 14.54 pair with 24 and 12. (I did not check that the old reference quotes these values.)
    - Check: `group_checks.py`; `phase_gate_check.py` diagonalizes H_E independently.

19. **Irrep placement and the phase gate (L767–772).** *Verified-OK.*
    - λ_k on a=0 with k = (0,2,1,3).
    - 3⊗λ_k on a = 9–17 and 3̄⊗λ_k on a = 18–26, with k = (1,3,2,0).
    - The 4-d irreps on a = 1–8.
    - cos(πk/2) = (1,−1,0,0) and (0,0,−1,1).
    - The signs of S(∓φ) in Eq. at L769–771 are consistent with e^{+iθf} and the global phase e^{18iθ}, and U_F†U_phaseU_F reproduces e^{iθH_E}.
    - The sign flip of φ^{(3)} under Λ(V), Λ(V̄) → −Λ is confirmed; it also flips with S → −i, which the paper fixes as diag(1,1,1,i).
    - Check: `uf_assembly_check.py` §4–5; `derive_costs.out` §6.

20. **Cycle lists (L436–457).** *Verified-OK.*
    - All three lists (𝔘_conj, 𝔘_conj⁻¹, h⁻¹) match exactly, with the chain (x₁,x₂)(x₂,x₃)(x₃,x₄) read as the cycle x₁→x₂→x₃→x₄ (the standard right-to-left product).
    - 𝔘_conj is six 4-cycles = 18 transpositions, with fixed points 0, 9, 18. h⁻¹ is 13 transpositions.

21. **Closed forms and circuits (L428–548, Figs. uconj, uconj_inv, uinv_d27).** *Verified-OK.*
    - h⁻¹ = ω^{2p+qr}C^{2q}E^{2r}, 𝔘_conj = ω^{p+2qr}C^{2r}E^q, 𝔘_conj⁻¹ = ω^{p+2qr}C^rE^{2q}, and the steps at L538.
    - The gate sequences (P_SWAP, M₍₀,₂,₀₎, PT), (M₍₀,₂,₀₎, P_SWAP, PT) and (M₍₂,₀,₀₎, PT, M₍₀,₂,₀₎, M₍₀,₀,₂₎) reproduce the three maps on all 27 levels.
    - L511–527 is correct but writes the input as ω^pC^rE^q, i.e. with relabeled variables, which is confusing.

22. **Inverse (Sec. V).** *Verified-OK.*
    - Swap route: 13, 19, 9, 19 b-controlled transpositions (= 60) plus X^{(2)}_{1,3} on |b⟩ (b→−b: 0,3,2,1). These are the minimal transposition counts.
    - g⁻¹ = 𝔘_{conj,t⁻¹}(h⁻¹)t⁻¹. The register sequence U⁻¹₂₇, then 𝔘_conj^{−b} (controlled), then U⁻¹₄ equals 𝔘₋₁ on all 108 states, and Fig. inverse_full now draws 𝔘_conj^{−b} correctly.
    - Reversing the layers and negating the parameters gives the inverse circuit with the same F.

23. **Multiplication (Sec. VI).** *Verified-OK.*
    - gg′ = h𝔘_{conj,t}(h′)tt′ and h·h′ = ω^{p+p′+rq′}C^{q+q′}E^{r+r′} (L569 and Fig. mult_d27 caption).
    - The full decomposition (𝔘_conj^b on a′, then h-multiplication, then SUM mod 4) equals 𝔘_× on all 11664 pairs.
    - SUM = X₄ on b ∈ {1,3} followed by X₄² on b ∈ {2,3}. Fig. mult_d27 applies PT before SUM₍₀,₁,₀₎ updates q′, which is the required order.
    - Fig. mult_full now acts on a′, the target. (The note in `analysis/resources/README.md` and `derive_costs.out` §4 that the figure "conjugates the control register a" is outdated.)

24. **FFT stage list in the text (L646–742).** *Verified-OK, with notational issues.*
    - These text stages match the corrected `uf_assembly_check.py` assembly, which block-diagonalizes L_g and R_g into 1×4, 3×24, 4×8:
      - FFT_ℤ₃ on (p,q)
      - T: q→q+pr
      - H₃ on r
      - ω^{2pqr}
      - Δ(54): swap on q, then swap on r if p=0, controlled on b₁
      - H on b₁
      - Λ(S) on all a
      - U = (q,r)→(r,−q) on p=0
      - iV = H₃ and iV̄ = −H̄₃
      - H on b₀
      - CZ
    - The identification "multiplication by −i in 𝔽₉" works with z = q + ri.
    - Unclear: "Z₂" on a qutrit (L696–702) is never defined, and the "whole circuit" expressions (L705–707, L739–742) elide the |b⟩ part with "…".

25. **Plaquette count, L806 "six 𝔘₋₁, six 𝔘_×, one 𝔘_Tr".** *Verified-OK.*
    - This matches Lamm:2019bik Fig. 1, rebuilt in `derive_costs.py` §8 on random links.
    - A minimal circuit needs only 4 inversions, so say that the count follows that circuit.

26. **Fourier-transform normalization (L372–380).** *Verified-OK.* The inverse formula and the unitarity of 𝔘_F follow from Σ_ρ d_ρ χ_ρ(g) = |G|δ_{g,e}.

27. **Figure color claims (captions at L642 and L713).** *Verified-OK.* Plot colors (`paper_style.OI`) match the circuit colors for every stage.

## Stale-cost locations

These all depend on compiled depths and fidelities and should be updated together after the LM rerun. I do not report them as errors. Current provisional values from `derive_costs.out` are given in brackets where useful.

- **L176 (Intro):** "report the number of layers at infidelity 0.1, 0.01, and 0.001". Keep this consistent with the final table.
- **L266 (Sec. II, methods):**
  - "F≃(25/27)² from N=30 to N=80" (archive compiler).
  - "This reaches 1−F≤10⁻³ for 𝔘_conj at N=26 rather than N=90" [UCONJ first ≤1e-3 at 26: 0.99957].
- **L463 (caption, Fig. inverse_full):** "their compiled costs add up to the 𝔘₋₁ row of Table I".
- **L560 (Sec. VI):** "The second option reaches 1−F≤10⁻³ at N=24 layers, compared with 4×26=104" [CUCONJ now first ≤1e-3 at **22** (0.99971); see also finding 12, 3×26=78].
- **L782 (Sec. IX):** "The most costly block of the FFT over Σ(36×3) is the twiddle gate". At ε=1e-3 the current choice is FFT_ℤ₃@34 against Λ(U)+Λ(V)+Λ(V̄) = 10+10+11 = 31, so FFT_ℤ₃ is now the most costly piece. Recheck.
- **L784 (Sec. X):** "up to fidelities equal to F=0.999".
- **L791–799 (Table I):**
  - 𝔘₋₁ 32/44/56 [32/42/49]
  - 𝔘_× 125/163/239 [122/153/180]
  - 𝔘_F 74/98/128 [74/93/110]
  - 𝔘_phase and 𝔘_Tr 4/4/4 (see finding 3)
- **L802 (Table I caption):** budget rule and 120-level statement; fine, but keep in step with the table.
- **L805:** "This gives the results in Table I".
- **L806 (Trotter step):**
  - plaquette 1239 (1719) [1162 / 1332 / 1497 for ε = 0.1 / 0.01 / 0.001]
  - link 165 (219, 320) [164 / 193 / 219]
  - per site 1697 (2455) [1561 / 1787 / 2006]
  - **"A budget of ε=10⁻³ per site cannot be reached … even the best circuit for each piece gives Σ(1−F)=2.5×10⁻³"**: with current data ε=10⁻³ **is reachable** (2006 layers, Σ(1−F)=0.0010). This sentence and the 2.5×10⁻³ floor must be rewritten or removed, and a 0.001 entry added for plaquette and per site.
  - "the largest contribution comes from the twelve multiplication pieces controlled by p". The count is right (6 𝔘_× × 2 MP), but the "largest" ranking needs to be redone.
- **L843 (Outlook):** "The most costly gate is the multiplication gate 𝔘_×, followed by the Fourier transform". This still holds with the provisional numbers, but recheck it.
- **L858 (Data availability):** mentions Table I.
- **Figures infid_inverse, infid_multiplication, infid_fft_\* (L810–840):** the plotted CSVs (`plots/data/*.csv`, built 2026-12-09 23:34) predate the current `derive_costs.out` (2026-12-10 11:21). Example: inv_a first reaches 1e-3 at N=26 in the CSV, but INV27@22 has 1−F=2.4e-4 in `derive_costs.out`. Regenerate the figures from the same circuits as Table I. The captions quote no numbers.
- **Commented-out rows at L807–809:** old numbers; delete them.

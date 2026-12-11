# Adversarial review of the FFT stage-target claims (C1, C2, C3, eigenvalues)

All code in this directory was written from scratch. Denis's data was only read as JSON
(`denis_data/.../target_su27.json`, plus reading notebook cell text). Nothing under `analysis/`
was read before the verdicts below were written. Run scripts with `OMP_NUM_THREADS=1`.

## References, and a correction to the brief

* arXiv:2405.05973 is **Gustafson:2024kym** (Gustafson, Ji, Lamm, Murairi, Osorio Perez, Zhu,
  "Primitive quantum gates for ... Σ(36×3)"). It has **no** staged FFT. It uses a dense U_F and is the
  source of the λ_{1,2}=2(9±√3) table (App. "Electric term", Tab. tab:electric-eval).
* The staged FFT (FFT_Z3, T, DFT, Φ for Δ(27)→Δ(54)→Σ(36×3)) is in arXiv:**2408.00075**
  (Murairi:2024xpc). I used its TeX source and figure PDFs (D27FFT, D54FFT, S108FFT, Us108) as the
  primary reference for the stages.

## Conventions and test criteria

* Group (`group.py`): ω=e^{2πi/3}·1, C=diag(1,ω,ω²), E=[[0,1,0],[0,0,1],[1,0,0]] (the E printed in
  2405.05973; it is the one for which the 2408.00075 relation
  V(ω^pC^qE^r)V⁻¹=ω^{p+2qr}C^{2r}E^q holds), V=DFT3/i. g=ω^pC^qE^rV^n, register
  a=9p+3q+r, b=n=2s+t (s = V² qubit, t = V qubit). This matches 2408.00075's f=ω^pC^qE^rV^{2s+t}
  and Denis's own ququart stages: DFT54 = H on b_hi=s, DFT108 = H on b_lo=t.
* Weakest useful FFT criterion ("isotypic"): U_F K_c U_F† is diagonal for every class sum K_c, so
  every output level lies in exactly one irrep's isotypic component. This is all the phase gate
  needs. It is blind to output phases and to permutations of output levels, and so to per-irrep
  basis changes. Stronger checks: support of U L(g) U† and U R(g) U† splits into d×d blocks.
* Labeling-independent necessary condition (`test_denis_uniform.py`): U_F must send the uniform
  superposition (trivial irrep) to ONE basis state. The uniform vector is the same under every
  relabeling of group elements and every permutation of register levels, so this test cannot be
  rescued by any digit-order, trit-sign, or qubit-order convention.

## What Denis's targets actually are (`inspect_targets.py`)

| stage | stored 27×27 (or 4×4) matrix |
|---|---|
| FFT_Z3 | −F3⊗F3⊗1 (F3 on p and q) |
| T_Δ27 | permutation (p,q,r)→(p−1,q−1,r−1): a pure shift of every digit, no control |
| DFT_Δ27 | −i·F3⊗1⊗1: F3 on the **p** digit |
| T_Δ54 | q→−q for every p, and r→−r only for **p=2** |
| Φ_Δ54 | diag(±1): −1 on a∈{0,1,3,4,5}∪{9..17} |
| DFT_Δ54 / DFT_Σ | H on b_hi / H on b_lo |
| Λ(U) | p=0 block: a→a+2 cyclically on 1..8, giving cycles (1 3 5 7)(2 4 6 8) |
| Λ(V) | p=1 block = −iF3⊗1 = **V exactly**; identity elsewhere (entries exactly 1) |
| Λ(V̄) | p=2 block = iF3*⊗1 = **V̄ exactly**; identity elsewhere |

No Λ(S), Φ_Δ27 or Φ_Σ target exists in the data.

## Verdicts

### C1: Denis's stages assembled in order give no valid FFT. **CONFIRMED**
* `test_denis_uniform.py` (output in `out_denis_uniform.txt`) scans 12288 configurations: each of
  Z3, T27, DFT27, U, V, V̄ as stored or daggered (2⁶), Φ27 ∈ {none, ω^{pqr}, ω^{2pqr}},
  Λ(S) ∈ {none, a=0, all a, a=0 or p≠0}, control sets for T54/Φ54 (b_hi=1 or 0) and U/V/V̄
  (b_lo=1 or 0), and U_F vs U_F†. The best overlap of U_F|uniform⟩ with any single basis state is
  **0.030**. A valid FFT needs 1. The test is labeling-independent, so no single consistent
  convention rescues the assembly.
* The Δ(27) part alone (Z3·T27·DFT27, any daggers) spreads the uniform state over 9 levels
  (overlap 1/9). The reason is structural: it is a product of single-digit gates that never
  Fourier-transforms r, and F3 is applied to p twice.
* `test_delta27.py`: across 9216 Δ(27) configurations (2 E conventions × 2 product orders ×
  6 digit orders × 8 trit-sign choices × 8 dagger patterns × 3 Φ27 × U/U†), Denis's Δ(27) chain
  passes the isotypic test **0** times. My reference Δ(27) chain passes for 1/3 of them,
  including the canonical labeling.
* Exact FFT vs block-diagonalizer: this does not affect C1. Denis's assembly fails even the
  weakest (isotypic) criterion, which is invariant under per-irrep basis changes.

### C2 sub-items
Method: start from a chain that passes, swap in one Denis target, and see whether any variant
passes. `test_substitution.py` and `test_vphase_phi54.py` use the canonical labeling;
`test_labelings.py` and `summarize_labscan.py` cover 576 labelings
(E up/down × product order ω^pC^qE^rV^n or V^nω^pC^qE^r × b∈{n, −n, bit-swapped} × 6 digit orders × 8 trit signs).

* **T_Δ27 is a bare shift: CONFIRMED.** Cycle type is decisive: Denis's map has nine 3-cycles and
  no fixed points. q→q±pr has 15 fixed points and four 3-cycles. Cycle type is invariant under
  any relabeling of the 27 levels and under †/transpose, so no convention makes them equal.
  It also fails every substitution test (see the labeling scan table).
* **DFT_Δ27 acts on p, not r: CONFIRMED.** Under any single digit convention, Denis's DFT digit
  is one of the two digits that FFT_Z3 already transformed. In 2408.00075 (Fig. D27FFT) the DFT
  acts on the third, untouched digit (E). No digit permutation fixes this, because the digit sets
  overlap in Denis's data and are disjoint in the reference.
* **T_Δ54 controls the r-swap on p=2, should be p=0: CONFIRMED (relative to a correct Δ(27)
  stage).** After F3 or F3† on p, the trivial-central-character sector is p=0, and the reference
  (Fig. D54FFT: X_{12} on E with a "0" control on ω) puts the r-swap there. Denis's p=2 lines up
  with the trivial sector only if his p−1 shift in T27 is kept, and that shift is itself wrong
  (above). Substituting Denis's T54 into an otherwise correct chain never passes (canonical
  labeling; see the scan table for all labelings).
* **Λ(U) cycles levels 1..8: CONFIRMED that it is wrong in the register labeling. The
  "discrete-log" explanation is correct but incomplete.** Denis's U has cycles (1 3 5 7)(2 4 6 8).
  Multiplication by ∓i on F9=F3[x]/(x²+1) with a=3q+r is (1 3 2 6)(4 5 8 7) or (1 6 2 3)(4 7 8 5).
  Denis's map is multiplication by g² (=±i) only in a discrete-log level ordering k↔g^{k−1}
  (`U_structure.py`), which is inconsistent with the a=3q+r labeling fixed by every other stage.
  **Mitigating fact:** Denis's U is exactly the inverse of the literal Fig. Us108 circuit of
  2408.00075 (with χ|x⟩=|x+1⟩). That circuit is itself a→a+2 on 1..8. So Denis faithfully
  compiled the reference circuit (up to U vs U†). It is the reference's U, not Denis's
  transcription, that fails. Neither Denis's U, its dagger, nor the literal circuit ever passes.
  Only (q,r)→(r,−q) or (−r,q) does: −i gives L-blocks 4×8, +i gives blocks of size 8 for the
  4-d irreps, which is isotypic but not multiplicity-separated.
* **Λ(V), Λ(V̄) off by a global phase "dropped in the SU(27) normalization": the PHASE ERROR is
  CONFIRMED, the stated MECHANISM is REFUTED.** Denis's blocks are exactly V=−iH3 and V̄=iH̄3,
  which is literally 2408.00075's 𝒱=1_6⊗(−iH3). No SU(27) normalization happened: the identity
  entries are exactly 1, and det(−iF3)=1 already. Numerically, every passing chain needs block
  phase ±i relative to V, i.e. blocks H3 and −H̄3 (or −H3 and H̄3). The literal phase (±1) never
  passes in the canonical labeling, for any Λ(S), U, Φ27 or Φ54 choice (`test_vphase_phi54.py`
  scans Φ54 ∈ {3 circuit readings, identity, Denis's Φ54, Denis's Φ54 with p≠0 sign flipped}).
  So this is an error in the reference formula that Denis copied, not an artifact of his
  pipeline. Choosing +i or −i is a convention: it permutes the Z4 labels k in the 3-d sector and
  flips the sign of φ^{(3)} (see C3).
* **Λ(S) on a=0 only fails: CONFIRMED.** In the canonical labeling, with all other stages
  corrected, Λ(S) passes only as "all a" or "a=0 or p≠0". "a=0 only" (the 2408.00075 Fig.
  S108FFT controls on ω=C=E=0) never passes. Denis has no Λ(S) target, so this is a
  reference/paper issue, not a Denis data issue.
* Additional findings, not claimed: (i) Φ_Δ27 must be ω^{2pqr}. ω^{pqr} and my literal reading of
  the H3·χ²·H3† circuit (which gives ω^{pqr}) fail. Denis has no Φ27 target. (ii) Denis's Φ_Δ54
  target is harmless at the isotypic level: any of the Φ54 variants, including the identity,
  pass. Φ54 affects only the per-copy phases, which the phase gate does not need.

### C3: irrep levels and phase gate. **CONFIRMED, with one convention dependence**
`test_C3.py` takes the passing corrected chain (T27: q→q+pr, DFT on r, Φ27=ω^{2pqr},
T54 r-swap on p=0, Λ(S) on all a, U=(q,r)→(r,−q), V-blocks H3 and −H̄3). It projects every output
level onto isotypic projectors built from my own characters. Results:
* The 1-d λ_k sit on a=0 with k=(0,2,1,3) on b=0..3. The **3** and **3̄**⊗λ_k sit on a=9..17 and
  a=18..26 with k=(1,3,2,0). The 4-d irreps fill a=1..8. L- and R-blocks have sizes 1×4, 3×24, 4×8.
  The label k is not stored as b=k.
* f on the levels: {0:1, 12:18, 18:70, 24:18, 36:1}. f=18−18w·cos(πk/2) holds for every irrep.
* The claimed phase gate, with φ¹=18θδ_{a0} (−,+ on b=0,1) and φ³=6θ·[a≥9] (+,− on b=2,3),
  satisfies U_F e^{iθH_E} U_F† = e^{18iθ}·(claimed gate) exactly, with H_E=18−Σ_Γ L(g).
* Convention dependence: with the opposite V-block sign (−H3, +H̄3, which is also a valid FFT),
  the 3-d k's on b=0..3 become (3,1,0,2) and the sign of φ³ flips. The paper text already says
  this. The 1-d assignment does not change.

### Eigenvalue claim: **CONFIRMED**
* `eigenvalues.py`: Γ={g: Re Tr g=1} has 18 elements (all with V-power 1 or 3), is closed under
  inversion, and is a union of classes. The spectrum of 18−Σ_Γ L(g) on the regular rep is
  {0,12,18,24,36} with multiplicities {1,18,70,18,1}.
* The operator in 2405.05973 App. "Electric term" is the same: same group, Γ = max Re Tr ≠ 1,
  f(ρ)=|Γ|−(1/d)Σ_Γ Tr ρ(g). Their printed 3-d irrep formula, evaluated literally with their
  printed E and V, is a homomorphism and gives f=12,18,24,18 for both b=0 and b=1. So their
  λ1, λ2 must be in {12,24}, and λ=2(9±√3) is wrong.
* `lambda_source.py` reproduces 2(9±√3) exactly when the "3-d irrep" mixes conventions: V*, V†
  or F3* combined with the transposed shift E. Those matrices are not a representation of the
  group, which is the likely origin of the error. Mapping λ1=24, λ2=12 matches by magnitude
  (21.46→24, 14.54→12). Their table ordering could not be checked independently.


## Labeling scan: single Denis-stage substitutions (`test_labelings.py`, `out_labscan_summary.txt`)
576 input labelings × 216 corrected-chain variants (V-block phase ∈ {1,i,−1,−i}, Λ(S) ∈ {a0, all, a0∨p≠0},
U ∈ {literal circuit, −i, +i}, Φ27 ∈ {circuit, ω^{pqr}, ω^{2pqr}}, twiddle sign ±), U_F and U_F†. The corrected
chain itself passes in 32 labelings (192 variant×labeling combinations each for V-phase +i and −i; never for ±1).

| Denis stage substituted (as stored / daggered) | passing (labeling, variant) combinations |
|---|---|
| none (corrected chain) | 384 |
| FFT_Z3 | 384 (correct) |
| T_Δ27 / T_Δ27† | 0 / 0 |
| DFT_Δ27 / DFT_Δ27† | 0 / 0 |
| T_Δ54 | 0 |
| Φ_Δ54 | 384 (harmless at isotypic level) |
| Λ(U) / Λ(U)† | 0 / 0 |
| Λ(V),Λ(V̄) / daggered | 0 / 0 |
| DFT_Δ54, DFT_Σ | 384 each (correct) |

So T27, DFT27, T54, U, and the V/V̄ phase are each wrong in every convention tried, and the other five targets are fine.

## Comparison with `analysis/uf_assembly_check.py` (read only after the verdicts above were written)
* Agrees on all identifications of Denis's targets, on C1, on every C2 substitution outcome, on the C3 level
  assignment and phase gate, and on the spectrum.
* Disagreement in framing: that script labels the stored Λ(V), Λ(V̄) as "SU phase −i/+i" with
  "SU normalisation removed". In fact the stored blocks are exactly V=F/i and V̄ (identity elsewhere, entries exactly 1,
  det already 1). The −i is the 1/i in the definition of the SU(3) generator V, which 2408.00075 writes literally as
  𝒱=1_6⊗(−iH3). The fix (block F = iV, and −F̄ = iV̄) is right, but the cause is the reference formula,
  not an SU(27) normalization step in Denis's pipeline.
* Coverage it lacks, added here: (a) the labeling-independent uniform-vector test (C1 cannot be rescued by
  ANY relabeling of register levels, not only the ±trit labelings that script tries); (b) the 576-labeling
  substitution scan; (c) Denis's Λ(U) equals the inverse of the literal Fig. Us108 circuit of 2408.00075, so Denis
  transcribed the reference faithfully and the reference U is what is wrong; (d) the source of 2(9±√3).

## Scripts
`group.py`, `stages.py`, `fftcheck.py` (library); `inspect_targets.py`, `test_denis_uniform.py`,
`test_delta27.py`, `test_substitution.py`, `test_vphase_phi54.py`, `test_labelings.py` +
`summarize_labscan.py`, `U_structure.py`, `test_C3.py`, `test_exact.py`, `eigenvalues.py`,
`lambda_source.py`, `check_denis_labeling.py` (side check of trace-gate labeling, inconclusive).

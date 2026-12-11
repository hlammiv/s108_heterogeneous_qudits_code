# Referee report R4c: obvious shortcomings and easy fixes

Paper: "Primitive Gates for Σ(36×3) on a Heterogeneous Qudit Architecture" (main.tex, 913 lines, 16 pp. PDF).
Line numbers refer to `review/referee_r4/paper/main.tex` (scratchpad copy).

## Summary

- The paper builds the primitive gate set (inverse, multiplication, trace, Fourier transform, phase) of Σ(36×3) on a d=27 ⊗ d=4 register, using Σ(36×3)/Δ(27) ≅ Z_4 and a conjugation gate. It compiles every piece into SNAP + displacement layers on bosonic modes, and gives layer counts, wall-clock times and an error budget. The construction is correct where I checked it. I verified numerically the group relations (Eq. 12), the Re Tr class counts (Table I), that Γ has 18 elements (9 with s=1, 9 with s=3), the conjugation, inverse and Δ(27) multiplication maps, the cycle structure of U_conj (six 4-cycles, 18 transpositions, including the 4→25→8→23 cycle quoted at l.266), the mean occupation 13 (l.860), and the wall-clock entries of Table III.
- The results are useful and new: the first qudit (d=27) construction of these primitives, the conjugation-based inverse and multiplication, an exact trace/phase gate as one joint SNAP, and SNAP–displacement compilation at d=27 (prior work had d<10). The resource analysis in Secs. XI–XII is careful and honest about its limits.
- The main problems are presentation and framing, plus one support issue:
  - (i) The abstract does not reflect the paper (no numbers, no compilation, no hardware analysis).
  - (ii) The dominant cost (U_×, hence the Trotter step) relies on joint two-cavity d=27 circuits that were not compiled. This is disclosed only deep in Sec. XII.
  - (iii) Sec. VI describes a SUM/PT circuit for U_× that is not the decomposition actually compiled and counted, and the counted pieces are never defined.
  - (iv) The step from compiled-circuit infidelity to a physical noise model (photon loss on idle registers, joint-SNAP error, Kerr) is a single uniform parameter p.
  - (v) Leftover drafting artifacts: a TODO in the data statement, unused definitions, repeated paragraphs, inconsistent notation and figure labels.
- Almost all fixes are text, caption or table edits using numbers the authors already have. One or two small calculations would strengthen the paper a lot.
- Recommendation: **major revision**. The science is sound, but items 1–4 must be fixed before the claims in the abstract and conclusion are supported as stated. Most of the work is easy.

## Numbered items

### 1. Abstract does not match the paper (major; easy)
- Lines 158–160: "We construct the primitive gate set ... The generalized gates as the inversion gate, the group multiplication gate, the trace gate, and the Fourier transform are realized on a 27-dimensional qudit together with a 4-dimensional one."
- Problem: two sentences with no results. The abstract omits:
  - the phase gate;
  - the conjugation-gate construction;
  - the SNAP–displacement compilation and Table II numbers;
  - the Trotter-step cost (1941/2220/2461 layers);
  - the ms wall-clock and the p ≲ 4×10⁻⁶ per-layer requirement;
  - the correction of the phase-gate eigenvalues of Ref. [37].
- It also has grammar issues ("the digital quantum simulations of 108-element Σ(36×3) discrete gauge group", "generalized gates as the ...").
- Fix: rewrite in about 150 words, roughly: "We construct the primitive gates (inversion, multiplication, trace, Fourier transform and the kinetic phase gate) for the 108-element subgroup Σ(36×3) of SU(3) on a register of a d=27 and a d=4 qudit, using Σ(36×3)/Δ(27)≅Z_4. Inversion and multiplication reduce to a conjugation gate controlled by the d=4 qudit; trace and phase gates are single joint SNAP gates. Compiling every piece into SNAP–displacement layers on bosonic modes, we find 49, 173 and 104 layers for inversion, multiplication and Fourier transform at total infidelity 10⁻³, and 1941–2461 layers per Trotter step of a single plaquette. With present SNAP gates this is ≈1 ms per step, and an error of 10⁻² per step requires an error per layer of ≈4×10⁻⁶. The multiplication counts assume joint SNAP gates on two d=27 cavities."
- Effort: easy.

### 2. Dominant cost rests on uncompiled joint d=27 ⊗ d=27 circuits (major; easy to disclose, moderate to support)
- Line 883: "In Table II we assume ... that a controlled piece costs the same number of layers as the uncontrolled one ... We have not compiled these joint circuits".
- Line 809: "The plaquette term, through the twelve multiplication pieces controlled by the digits of |a⟩27, accounts for most of the cost."
- Problem:
  - U_× is the largest entry of Table II and dominates the Trotter step, but its digit-controlled pieces (left multiplication by ω, C, E on |a'⟩ controlled by the value of p, q, r of |a⟩) were compiled only as uncontrolled single-cavity circuits.
  - The 945-line joint SNAP they would need is far beyond anything demonstrated.
  - This assumption appears only in Sec. XII and the Outlook. Table II, Fig. 15, the abstract and the first Outlook paragraph present the counts without qualification.
- Fix (easy):
  - add "The U_× entries assume value-controlled pieces between two d=27 cavities cost the same as the uncontrolled pieces (Sec. XII)" to the Table II and Fig. 15 captions, the abstract and the conclusion;
  - say what U_× would cost under the weaker assumption the authors already use for b-controlled gates. For example, give the count if each digit-controlled piece has to be split into value-controlled single-cavity pieces, or a lower bound from the parameter count (item 11).
- Fix (moderate, strongly recommended): compile one digit-controlled piece jointly, e.g. Σ_v Π_v ⊗ M_r^v with the existing joint-SNAP compiler (the one used for CU_conj). One data point would turn the assumption into evidence. Merging M_r and M_r⁻¹ (controlled on r=1, 2) into one joint circuit, as was done for CU_conj (104 → 22 layers), may also cut the U_× cost substantially.
- Effort: easy (disclosure); moderate (one compiled example).

### 3. Sec. VI circuit is not the one compiled; the compiled pieces are never defined (major; easy)
- Lines 581–598 (Fig. 8): U_× on d=27 is "SUM(1,0,0), PT, SUM(0,1,0), SUM(0,0,1)". Fig. 21 and l.786: "U_× controlled by p, q, and r on |a⟩27".
- Problem:
  - The reader cannot tell what the series "U_× controlled by p" in Fig. 21 is, or how Table II's 121/151/173 are assembled.
  - From the cost script, the counted decomposition of one U_× is: CU_conj (×1); left multiplication by E, C, ω on |a'⟩ applied for value 1 and inverted for value 2 of r, q, p (2 copies each, 6 pieces, with M_r before M_q); X_4 and X_4² on |b'⟩; and 2 exact phase-fix SNAP layers.
  - This differs from the SUM/PT circuit in Fig. 8.
  - The "phase-fix" SNAPs are needed because F in Eq. (7) ignores the global phase, which matters once a piece is controlled. The paper never mentions them except for Λ(V), Λ(V̄) (l.730).
  - The "twelve multiplication pieces" of l.809 does not match 6 U_× × 6 digit pieces = 36.
- Fix:
  - State the compiled decomposition explicitly (one equation: h·h' = ω^p C^q E^r h', applied as E^r, then C^q, then ω^p, each controlled on the digit value).
  - Either redraw Fig. 8/9 to match it, or say Fig. 8 is an alternative that was not compiled.
  - Add one sentence on phase-fix SNAPs, and correct "twelve".
  - Add a small piece-count table (item 4).
- Effort: easy.

### 4. Table II cannot be reconstructed; Trotter-step numbers do not follow from it (major; easy)
- Lines 787–809: Table II gives U_-1 = 32/42/49, U_× = 121/151/173, U_F = 73/90/104. The text gives a single-plaquette step of 1941/2220/2461.
- Problem: 6·U_-1 + 6·U_× + U_Tr + 4·(2·U_F + U_phase) from Table II gives 1507/1883/2169, not 1941/2220/2461. The difference is that the budget ε is shared over all pieces of the step, so each piece gets a tighter budget. This is implicit in "with the same rule" (l.809), but a reader adding up the table will think the numbers are inconsistent.
- Fix:
  - Add one sentence: "Because ε is now shared by all pieces of the step, the step costs more than the sum of the Table II rows (1507, 1883, 2169)."
  - Add a per-piece table (piece, copies per primitive, depth at 1−F ≤ 10⁻², 10⁻³, 10⁻⁴), all from data already in hand (derive_costs output).
  - Give the per-site number for 3+1D as well (3 plaquettes + 3 links), since it is one more run of the existing script.
- Effort: easy.

### 5. Physical noise model is a single uniform p; photon loss on idle registers is ignored (major; easy text, moderate estimate)
- Lines 860 and 879–881: "a d=27 register with T1=20 ms loses on average about 0.7 photons per millisecond"; "E = 1−(1−ε)e^{−N(ε)p}".
- Problem:
  - The paper computes the photon-loss rate but does not draw the conclusion. At the fastest SNAP (≈1.1 ms per step), one d=27 register already has ≈0.7 expected photon losses per step, i.e. survival ≈ e^{-0.7} ≈ 0.5.
  - A single plaquette has four links, so four d=27 and four d=4 cavities, most of them idle at any time in a serial schedule: ≈4×13×1.1/20 ≈ 2.9 expected jumps per step.
  - In the p-model, photon loss alone gives p_loss ≈ n̄ t_L/T1 ≈ 13×0.55 µs/20 ms ≈ 3.6×10⁻⁴ per layer per active register. That is already 100× above the 3.8×10⁻⁶ needed for E=10⁻², before counting idle registers, transmon errors or dephasing.
  - Joint SNAPs (108 or 945 tones) are treated as having the same p as single-cavity SNAPs.
- Fix:
  - Add a short paragraph (or a row in Table III) with the photon-loss contribution per layer and per step, including idle registers. Say that the uniform-p model is optimistic for the joint SNAPs.
  - Optionally (moderate): a Lindblad simulation of one compiled piece (e.g. U_conj at N=26) with κ, κ_φ and transmon T1 during SNAPs, to show how 1−F_phys depends on these.
- Effort: easy (paragraph); moderate (simulation).

### 6. Novelty relative to prior Σ(36×3) work is not stated, and there is no cost comparison (major; easy–moderate)
- Lines 172–176: prior constructions are listed ("mostly on qubits with fault-tolerant cost estimates") but there is no contrast with what is new here.
- Problem:
  - The paper never compares its cost with the qubit construction of Ref. [37] (Gustafson et al., T-counts per primitive) or the qutrit+qubit FFT of Ref. [41] (Murairi et al.).
  - The paper never states that inverse/multiplication via the conjugation gate, and trace/phase as one joint SNAP, are new relative to [37], where the trace needs an ancilla (l.612).
  - The correction of the eigenvalues of [37] (l.759) is not announced in the introduction. Two authors of [37] are on this paper, so the correction can be framed as such.
- Fix:
  - Add a "main results" paragraph at the end of the introduction listing the contributions.
  - Add a short comparison table: register (7–8 qubits / 3 qutrits+2 qubits / d=27⊗d=4), unused states, and per-primitive cost in the native unit of each platform (T gates / CNOTs from [37], [41]; layers here). Add the caveat that these units are not directly comparable, plus a sentence on what would make them comparable (e.g. wall-clock per primitive).
  - The swap-count comparison is already available: direct swap encoding 60 transpositions (l.399) vs principal-series 13+18+12+18 = 61. So the gain of the conjugation construction appears only after compilation (one CU_conj circuit of 22 layers). Say so.
- Effort: easy (paragraph, swap comparison); moderate (collecting T-counts into a table).

### 7. Data/code availability has a visible TODO, and optimizer settings are missing (major for submission; easy)
- Line 909: "available at \todo{repository URL}" prints a red TODO in the PDF.
- Line 135: "FERMILAB-PUB-26-XXXX".
- Lines 266–268: "add a small penalty on population in the highest levels"; "16 random starting points with the Adam and L-BFGS optimizers".
- Problem:
  - Reproducibility needs the URL (a Zenodo DOI is better).
  - The paper never gives the penalty weight and form, learning rates, iteration caps, the LM damping or the stopping rule for non-LM stages.
  - It does not give the typical and maximal |α_k| or the maximal photon number reached during a circuit. This matters for the 120-level truncation, for Kerr and for loss.
- Fix:
  - Fill in the URL/DOI and the preprint number.
  - Add a short appendix table of optimizer hyperparameters.
  - Add one sentence giving max |α_k| and max ⟨n⟩ during the circuits.
- Effort: easy.

### 8. Statistical robustness of the optimizer results (minor; easy)
- Lines 266–268 and Figs. 17, 21: most pieces are grown one layer at a time from near-identity, and only the hard permutations get 16 random starts.
- Problem:
  - The data are visibly non-monotonic. In Fig. 21 the q- and r-controlled series scatter (some deeper circuits are worse than shallower ones). In Fig. 17 the joint circuit stalls at ≳10⁻⁷ beyond N=32.
  - There is no statement of seed-to-seed spread. Table II uses the best circuit per depth, so it gives upper bounds on the minimal depth, but this is not said.
  - The <1% additivity check (l.268) does not say which compositions were tested, and it sits uneasily next to the l.885 caveat that coherent errors can add in amplitude.
- Fix:
  - Say explicitly that the counts are upper bounds from a heuristic optimizer.
  - Give the spread over the 16 starts for one hard piece (e.g. U_conj at N=26: min/median 1−F).
  - Name the compositions used in the additivity check.
  - Plot or use the monotone envelope min_{N'≤N}.
- Effort: easy (text); moderate if the spread must be recomputed.

### 9. Unmodelled hardware effects: self-Kerr, χ', joint-SNAP feasibility, connectivity (minor; easy)
- Lines 254, 807 and 854–883.
- Problem:
  - SNAP and displacement are treated as ideal unitaries. With phases on 35 levels, self-Kerr K n(n−1)/2 and second-order dispersive χ' n(n−1) shifts are not negligible. They do not commute with the displacements, so they cannot simply be absorbed into the SNAP phases.
  - Connectivity is not discussed: U_× couples |b⟩ of the control link to |a'⟩ of the target link, and the digits of two d=27 cavities. For a plaquette, the ancilla transmons must couple cavities of different links, or the registers must be swapped (a d=27 SWAP is expensive).
  - It is not said why the d=4 register is a cavity rather than a transmon ququart.
- Fix: add one paragraph to Sec. XII listing these assumptions and the required coupling graph for one plaquette. One sentence on Kerr/χ' (e.g. typical SRF K/2π ~ Hz–kHz, so the phase error over 35 levels per layer is ...).
- Effort: easy.

### 10. Robustness to control errors not addressed (minor; moderate)
- Lines 266–268: circuits of 20–45 layers with displacements on 35 levels are optimized to 10⁻⁹. Their sensitivity to amplitude/phase calibration errors in α_k and θ_k is unknown.
- Fix: perturb α_k and θ_k by a relative 10⁻³–10⁻² (Gaussian, a few samples) for one representative piece and report ⟨1−F⟩. This is one short loop over stored circuits, without optimization.
- Effort: moderate (small calculation, no optimization).

### 11. Missing parameter-count perspective on depth (minor; easy)
- Lines 266, 563 and Figs. 17–21.
- Problem: there is no reference scale for whether 22–36 layers is good. A one-line counting argument gives one:
  - a generic U(27) needs 728 real parameters, and a layer with SNAP phases on 35 levels plus α has ≈36, so N ≳ 20;
  - for CU_conj, 4×728 parameters against ≈142 per joint layer gives N ≳ 20 as well;
  - the observed 26 (U_conj) and 22 (CU_conj) layers at 10⁻³ are therefore close to the generic-unitary bound.
- This implies the permutation structure is not being exploited, which motivates the Outlook remarks on transposition-based gate sets (l.892). It also explains why the joint circuit is "not deeper" (l.883): it has four times the SNAP parameters per layer.
- Fix: add this paragraph in Sec. XI.
- Effort: easy.

### 12. Physics context: is Σ(36×3) a useful approximation? Total simulation cost? (minor; easy)
- Lines 172–174 and 887–898.
- Problem:
  - The paper does not say that Σ(36×3) freezes at fairly weak coupling and is mainly a testbed (Refs. [26–28] already in the bibliography). A PRD reader will ask whether simulations with this group are physically meaningful.
  - No estimate of the number of Trotter steps for a target time and Trotter error is given, so "per step" costs are not turned into a total.
- Fix: add one sentence on freezing/applicability with citations. Add one sentence with an illustrative total (e.g. t=1 with δt=0.1 → 10 steps → ≈2×10⁴ layers, ≈10 ms at the fastest SNAP).
- Effort: easy.

### 13. Introduction: missing qudit-LGT motivation, weak logic, informal English (presentation; easy)
- Lines 166–176.
- Problems:
  - "Such Monte Carlo simulations are needed because of the large number of degrees of freedom" (reversed logic).
  - "Quantum simulations give a natural solution to such a problem, avoiding it at all".
  - "Currently we are in the so called NISQ era ... so we don't have a large amount of qubit storage".
  - "The nowadays research goes in the direction of".
  - The qudit-motivation sentence and its citations (Ringbauer, Gonzalez-Cuadra, Zache, Meth, Calajò, Illa) survive only in the commented-out bullet at l.185. The compiled introduction never says why qudits are useful for gauge links.
- Fix: rewrite the first paragraph and restore the qudit bullet as text: "Qudits give each link a local Hilbert space matched to the group, which reduces entangling gates and removes unphysical states; qudit LGT simulations have run on trapped ions [..]."
- Effort: easy.

### 14. Sec. II: unused definitions and methods buried in a basics section (presentation; easy)
- Lines 220–281.
- Problems:
  - The ECD gate (Eq. 8) and the qubit rotation R(θ,φ) (Eq. 9) are defined but never used. ECD appears only in a sentence in the Outlook.
  - The generalized X, Z, H_d are mostly unused.
  - Eq. (1) lacks "mod d".
  - ω = e^{2πi/d} (l.239) clashes with ω = e^{2πi/3} and with the group element ω (Sec. III).
  - "Let's" appears three times (l.220, 223, 269).
  - The compilation methodology (fidelity, truncation, optimizers, LM refinement), which is central to the paper, sits before the ansatz equation (Eq. 10, l.279) that it refers to.
- Fix:
  - Delete Eqs. 8–9 (or keep only a one-line ECD mention in the Outlook).
  - Split Sec. II into "Qudits and native gates" and "Compilation method", with the ansatz Eq. (10) first.
  - Fix ω and add "mod d".
- Effort: easy.

### 15. Sec. III: unneeded formulas and inconsistent irrep labels (presentation; easy)
- Lines 293–303: generalized commutation relations with cubic-polynomial exponents ("C^{-\frac16(7s'-2)(s'-3)(s'-1)q}") are never used later.
- Line 336: "The irreps ρ^{(3)}_{0,0} corresponds to the faithful irrep of the fundamental irrep of SU(3)" is garbled.
- Line 352: "The character table can be found in the following paper".
- Sec. III labels irreps ρ_a^{(1)}, ρ_{a,b}^{(3)}, ρ_b^{(4)}, while Sec. IX uses λ_k, 3⊗λ_k, 3̄⊗λ_k.
- The couplings β_B, β_E in Eq. (26) are not defined.
- Fix:
  - Drop Eqs. (13)–(18), or move them to an appendix.
  - Unify irrep labels (give the map ρ^{(1)}_a = λ_a, ρ^{(3)}_{a,b} = 3 or 3̄ ⊗ λ_k).
  - Define β_B, β_E and fix the wording.
- Effort: easy.

### 16. Sec. V: confusing notation and an unused subsection (presentation; easy)
- Line 395: "with p', q', r', s' given by the relations of Ref. [37]". Give them; they are one line.
- Line 396: "The transformation rules for qudit b are not controlled by qudit a, while the ones for qudit a are. Thus (p',q',r',s') depend on (p,q,r,s)." Garbled; rewrite.
- Line 410: "t ∈ G/N". t is a coset representative, not an element of G/N.
- Lines 439–460: the "cycle decomposition" is written as overlapping transpositions "(1, 6)(6, 2)(2, 3)", which equal the 4-cycle (1 6 2 3) only when composed right-to-left. Use standard cycle notation (1 6 2 3)(4 25 8 23)..., or state the convention.
- Lines 474–478: |α⟩ = |α_0+α_1θ+α_2θ²⟩ with α ∈ F_27 introduces a finite field that is never used; the arithmetic is digit-wise Z_3. Remove it.
- Lines 488–492: M_{(n_0,n_1,n_2)} with "ñ_i=1 for n_i=0" is awkward. Write M_{(1,2,1)} directly.
- Line 516: the U_conj⁻¹ map is written with relabeled variables "ω^pC^rE^q → ω^{p+2qr}C^qE^{2r}". Use the same labels as Eq. (37).
- Sec. V.A swap encoding (60 CX) is never compiled. Either state it is a baseline (item 6) or shorten it.
- Subsection "C. Other gates" should be renamed, e.g. "Circuits for U_conj, U_conj⁻¹ and U⁻¹_{27}".
- Effort: easy.

### 17. Sec. VIII (FFT): hard-to-read inline formulas and notation clashes (presentation; easy)
- Lines 684–708 and 719–742: nested inline expressions with "..." ("|C^{b1}Z_2a_0, C^{a_0^0,b_1}Z_2[C^{b1}SWAP_{(1,2)}a_1],...⟩").
- Notation clashes:
  - Z_2 = diag(1,1,−1) is a qutrit gate but reads as the qubit Pauli Z.
  - S denotes both the SNAP and the phase diag(1,i).
  - U denotes both the twiddle block and a generic target unitary.
  - H, H_d, H_3 and H (Hamiltonian) are mixed.
  - C is both a group generator and the control superscript.
  - SWAP_{(1,2)}, P_SWAP(1,2), X^{(2)}_{i,j}, X_{i,j} and CX^{(2)}_{i,j} are all used.
  - The control notation C^{a_0^0,b_1} is used at l.688 but defined only at l.695.
- Fix: replace the composite one-line formulas with a table of stages (stage, register, control, action, compiled? exact?). Rename Z_2 → Z_3^{(2)} or diag(1,1,−1) explicitly, the twiddle U → Λ_U, and the phase S → P_i. Define the control notation at first use. Use one swap symbol.
- Effort: easy.

### 18. Duplicated passages (presentation; easy)
- The joint-SNAP explanation and its ancilla-transmon assumption appear five times: l.254, l.616, l.772, l.807 and l.883.
- Sec. X "Gate-matrices" (l.779–782) repeats Sec. VIII in prose and adds nothing.
- Lines 786 and 784 restate what the figures show.
- Fix: keep the full joint-SNAP discussion in Sec. II plus the hardware part in Sec. XII, and refer to it elsewhere. Delete Sec. X or fold its two useful sentences into Sec. XI.
- Effort: easy.

### 19. Figures: axis labels, floors, placement (presentation; easy)
- Figs. 17–21: the x-axis says "Number of gates" while the text and tables say layers (explained only in the Fig. 1 caption, l.258). Relabel the axis "Number of layers N" and drop that sentence from the Fig. 1 caption.
- Figs. 19 and 20 show points at 10⁻¹⁰–10⁻¹¹, although l.268 says values below ≈10⁻⁹ "carry no information". Clip at 10⁻⁹ or mark them as upper bounds.
- Fig. 21 has seven overlapping series. Use two panels (|a'⟩ pieces vs |b'⟩ pieces) or connecting lines.
- Fig. 16(b): the legend entry "min_ε E" typesets with ε stranded below "minE"; fix the label.
- Fig. 9 shows the conjugation as three value-controlled U_conj powers, but the counted circuit is the single joint CU_conj. Say so in the caption.
- Placement: all infidelity figures (17–21) float into Sec. XII, after the text that discusses them, and LaTeX reports four "float stuck" warnings. Move them next to Sec. XI, or into an appendix with one summary figure in the main text.
- Effort: easy.

### 20. Tables: style and content (presentation; easy)
- Table II (l.787–803) uses vertical rules and a cryptic "Gates/Inf" header, while Table III uses booktabs. The rows U_phase and U_Tr = 1/1/1 carry no information.
- Fix: use booktabs, rename the header to "primitive / ε = 0.1, 0.01, 10⁻³", put U_phase and U_Tr in the caption, and add the per-piece table of item 4.
- Effort: easy.

### 21. Truncation and floor statements need one clarifying sentence (minor; easy)
- Lines 266–268: "evaluated ... on 120 Fock levels, which agrees with 200 levels to 10⁻⁶", while infidelities down to 10⁻⁹ are plotted and used.
- Problem: if 120 vs 200 agree only to 10⁻⁶, plotted values below 10⁻⁶ are not clearly meaningful. The 10⁻⁶ is presumably a maximum over all circuits, with typical differences much smaller. The pieces that matter at ε=10⁻³ sit at ≈10⁻⁴–10⁻⁵, so the conclusions are unaffected, but this should be said.
- Fix: "The maximum difference over all stored circuits is 10⁻⁶ and the typical difference is X; at the depths entering Table II it is below 1% of 1−F."
- Effort: easy.

### 22. Source hygiene before arXiv (presentation; easy)
- Line 5: Italian comment "eliminato di recente rimettere".
- Lines 177–190: a commented-out duplicate introduction.
- Lines 193–217: an \iffalse "Platform" section.
- Lines 108, 113–114 and 125: \fix, \Denis, \hank, \aacom macros.
- The folder contains old_trace_gate.tex, mainNotes.bib and matrices.tex.
- arXiv publishes the source. Strip with arxiv_latex_cleaner, and remove unused files and macros.
- Effort: easy.

### 23. Bibliography details (presentation; easy)
- Ref. [53] (Luhn:2007uq) prints the title "The Flavor group Delta(3n**2)". Use Δ(3n²).
- Ref. [56] (Moore et al., "Generic Quantum Fourier Transforms (2003)") lacks its journal: ACM Trans. Algorithms 2, 707 (2006).
- Check the other arXiv-only entries for published versions.
- Effort: easy.

### 24. Minor wording and typos (presentation; easy)
- l.159 "108-element Σ(36×3) discrete gauge group" → "the 108-element discrete group Σ(36×3)".
- l.221 "quheptacosadit": cute but distracting. Use "d=27 qudit" throughout, as most of the paper already does.
- l.304 "The irreducible representations of Σ(36×3) are 14. Starting with four ..." → "Σ(36×3) has 14 irreps: four one-dimensional, eight three-dimensional and two four-dimensional."
- l.360 "because of a theory and hardware-agnostic way design".
- l.574 "the qudit |b⟩ is in the first level" → "b=0".
- l.581 "d=27 qudits" (plural).
- l.598 "on the d=27 qudits".
- l.639 "We already know how to realize" → "The FFT for Σ(36×3) on a qutrit+qubit register was given in Ref. [41]."
- l.888 "grows only logarithmically" is supported over three decades only. Say "approximately logarithmically over 10⁻¹–10⁻⁴".
- l.898 "Other constructions of larger groups on qudits are required, such as Σ(1080) ..., which will have lower discretization errors even if the circuit depth will be higher".
- Effort: easy.

## Checks performed (trivial, no optimization)

- Script: `scratchpad/referee_r4/shortcomings/chk.py`.
- Verified:
  - EC=ωCE, VC=EV, VE=C²V and V⁴=1, generating 108 distinct elements;
  - the Re Tr multiplicities of Table I (1, 2, 24, 9, 18, 18, 36);
  - |Γ|=18 with 9 elements each at s=1 and s=3, which with l.763 gives f ∈ {0, 12, 18, 24, 36} and 70 states at f=18;
  - the maps U_conj: (p,q,r)→(p+2qr, 2r, q), U⁻¹_{27}: (p,q,r)→(2p+qr, 2q, 2r), and hh' = ω^{p+p'+rq'}C^{q+q'}E^{r+r'};
  - U_conj = six 4-cycles (18 transpositions);
  - for b=0, only a = 0, 9, 18 have nonzero Re Tr (3, −3/2, −3/2);
  - mean occupation of levels 0–26 is 13;
  - Table III entries = layers × (t_SNAP + 50 ns).
- Arithmetic: summing Table II rows gives 1507/1883/2169 layers per step (vs 1941/2220/2461 quoted), see item 4.
- The copy counts per primitive were read from `analysis/resources/derive_costs.out` (U_× = CU_conj + 2×(M_r, M_q, M_p) + X_4 + X_4² + 2 phase-fix SNAPs), see item 3.

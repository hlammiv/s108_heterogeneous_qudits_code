# Referee report R3: physics content, hardware discussion, and outlook

Manuscript: "Primitive Gates for Σ(36×3) on a Heterogeneous Qudit Architecture" (paper/main.tex, 862 lines, as of 2026-12-10).
Scope: physics content, hardware realism, outlook. Resource numbers are about to change (≈1600/1850/2300 layers per 2+1D site per Trotter step at ε = 0.1/0.01/0.001), so specific values in the current text are not criticized. Hardware facts below come from `reports/Cavity qudit gate times verified.md` unless a citation is given.

## Summary

The manuscript builds the inversion, multiplication, trace, Fourier-transform and phase primitives for Σ(36×3) on a d = 27 ⊗ d = 4 register, using Σ(36×3) = Δ(27) ⋊ Z4. It then compiles each piece into SNAP + displacement layers. The group theory is sound and the register is a natural match to the group: there are no unused states, the conjugation trick applies to both U₋₁ and U×, and the trace and phase gates are exactly diagonal. The joint-SNAP compilation of Σ_b |b⟩⟨b| ⊗ Uc^b (24 layers against 104) is the most interesting technical result. It deserves more prominence, and it points to the main future direction.

As a physics/hardware paper, however, the manuscript does not yet answer the question a PRD or PRX Quantum reader will ask first: what would it take to run this? Specifically:

- There is no hardware section. The Platform section is `\iffalse`'d.
- There is no wall-clock or decoherence estimate.
- Layer counts are not compared with the 8-qubit or qutrit+qubit costs of the same group.
- The two-cavity operations that the multiplication gate needs between two d = 27 registers are not discussed or costed.
- Error accumulation (coherent synthesis error over many Trotter steps, and leakage) is not discussed.
- The Outlook is three short paragraphs.

None of these requires new heavy computation. Most need a hardware subsection, one table, and a longer conclusion; drafts of both are given below. I would recommend minor-to-major revision. The work is publishable once the hardware assumptions are stated explicitly and the costs are put in context.

## Numbered referee questions and comments

### A. Hardware realism

1. **Wall-clock time and decoherence per Trotter step (L783–806, Table I).** Layer counts are reported without a time per layer.
   - Measured SNAP gates take 0.5–5.7 µs, at χ/2π ≈ 0.5–8 MHz [Heeres:2015cnj; Kudra et al., PRX Quantum 3, 030301 (2022); Landgraf et al., PRL 133, 260802 (2024)]. Displacements take 44–72 ns.
   - At SRF dispersive shifts (χ/2π ≈ 40–100 kHz [Kim:2025ywx; Milul et al., PRX Quantum 4, 030336 (2023)]), 2π/χ ≈ 10–14 µs. A standard SNAP would therefore take ~10–120 µs (inferred).
   - With ~1600–2300 layers, one site-step therefore takes ~1 ms (0.5 µs SNAP), ~3 ms (1.5 µs simulated Floquet SNAP [You et al., PRApplied 24, 034072 (2025)]), or ≳20–30 ms (SRF standard SNAP).
   - This is comparable to the T1 of SRF cavities with a transmon (15–26 ms). The loss rate from |n⟩ is n/T1, and the mean occupation of the d = 27 logical states is 13. That gives ~0.6 loss events per ms per register at T1 = 20 ms.

   The authors should state these numbers (a table is drafted below). They should also say that layer counts are a relative metric. A site fidelity of 0.9 needs ~5×10⁻⁵ error per layer, against ~3×10⁻² measured per layer (state fidelity).

2. **Fidelity type.** All reported SNAP-based fidelities are state fidelities. The only gate-level benchmark is an interleaved-RB error of 2.4–4.6% on a logical-qubit SNAP [Reinhold et al., Nat. Phys. 16, 822 (2020)]. No process fidelity exists for a SNAP+D unitary on d ≥ 4. The paper should not imply that 1 − F from Eq. (fidelity) (L262–265) is an achievable hardware gate error. It is a synthesis error in an ideal, closed-system model.

3. **Number of addressed levels (L261).** SNAP phases act on the lowest d + 8 = 35 levels, and fidelities are evaluated on 120 levels. Experiments have used nonzero SNAP phases on at most ~17 levels [Kudra 2022], and no SNAP has been run on an SRF cavity. Please state this.
   - Please say whether the compiled circuits are robust to self-Kerr K and to the second-order dispersive shift χ′. These grow with n and are not small at n ~ 30.
   - Please give the maximum photon number reached in the intermediate states of the compiled circuits (displacements can transiently populate high n). This number sets both the loss rate and the number of SNAP lines.

4. **Two-cavity gates between two d = 27 registers (L560, L571, L578–602, Fig. mult_d27, L806).** This is the most important missing point. The d = 27 part of U× (SUM_{(1,0,0)}, PT, SUM_{(0,1,0)}, SUM_{(0,0,1)}) acts on |a⟩₂₇|a′⟩₂₇, which are two different cavities (control and target links). The compiled "pieces controlled by p, q, r" (Fig. infid_multiplication) appear to be single-cavity target unitaries, one per control value. The physical control requires either:
   - a joint SNAP over 27 × 27 = 729 joint Fock states (more with the +8 guard levels), or
   - digit-resolved selectivity on the control cavity.

   The paper costs neither. Please state how the control is realized, and what it implies for χ engineering and pulse time. Also state whether the Table I count for U× includes it. If it is not costed, say so explicitly in the caption of Table I.

5. **Value-controlled and joint SNAP assumptions (L249–254, L609–613, L772).** "We assume this throughout" (L254) carries much of the paper's weight. The trace and phase gates are called "exact" (L613, L772), but they are exact only if a 108-line joint SNAP is exact.
   - Precedent: Xu et al., PRL 124, 120501 (2020) implemented a 2 µs, nine-tone joint-Fock-selective two-cavity gate (CZ, intrinsic fidelity 0.89), and their supplement demonstrates "two-cavity SNAP gates". The largest joint SNAP demonstrated is 9 joint states, against the 108 needed here.
   - Inferred requirement: the lines χ_a a + χ_b b must be non-degenerate (e.g. χ_a = 4χ_b), and the pulse time is then set by the smallest spacing (~14–28 µs at χ ≈ 71 kHz). Un-engineered SQMS shifts have near-collisions.
   - Please cite Xu 2020, state the χ-ratio requirement, and replace "exact" by "exact in the ideal joint-SNAP model".
   - The trace and phase gates count as 4 layers. As a single joint SNAP they are one operation, which is again a reason to state what a "layer" means for two-cavity gates.

6. **Leakage (L261–266).** Population left above d − 1 is counted as error per piece. However, the pieces are chained, and leaked population from piece i is acted on non-trivially by piece i+1 and can re-enter the logical space. Please:
   - evaluate at least one full primitive (e.g. U₋₁ = U⁻¹_{27} · controlled Uc^{-b} · U⁻¹_4) as a composed circuit on 120 levels, and compare it with Σ(1 − F_i);
   - report the leakage fraction separately from the in-subspace error;
   - comment on the d = 4 cavity, whose guard levels (b = 4…11) would also collide with joint-SNAP lines.

7. **Coherent error accumulation (L802, L805).** The rule Σ_i(1 − F_i) ≤ ε is not a bound for coherent errors. The operator-norm errors δ_i ~ √(1 − F_i) add linearly, so in the worst case the infidelity is ~(Σ_i √(1 − F_i))². For M equal pieces that is M times larger than Σ_i(1 − F_i).
   - Each Trotter step repeats identical compiled circuits, so coherent errors can also build up coherently over N_t steps (∝ N_t² instead of N_t).
   - Please (a) call Σ_i(1 − F_i) a heuristic or average-case budget, (b) check it numerically for a few composed primitives, and (c) discuss mitigation. The 16 random-start optimizations already produce several inequivalent circuits of similar depth, and drawing randomly among them per step would make the errors incoherent [randomized compiling: Wallman & Emerson, PRA 94, 052325 (2016)].
   - Please also discuss gauge-symmetry violation. Synthesis errors in U× and U₋₁ do not preserve Gauss's law, and Gauss-law oracles or gauge-drift suppression could be used [Stryker, arXiv:1812.01617; Lamm, Lawrence, Yamauchi, arXiv:2005.12688].

8. **Serial versus parallel cost (L806).** "Layers per site" is a total count. For lattice simulations the relevant quantities are the depth (critical path) of one Trotter step on a parallel architecture and the number of cavities and transmons per site. Please state:
   - how many cavities a site needs (2 links × 2 cavities, plus any plaquette workspace);
   - whether the plaquette needs registers from non-adjacent cavities, and hence routing via beam splitters (SWAP ~100 ns at 99.92% [Lu et al., Nat. Commun. 14, 5767 (2023)]; ~14 µs at 99.7% coherence-limited in the SRF device of Kim:2025ywx);
   - which link and plaquette terms can run in parallel.

### B. Context and comparison

9. **Comparison with qubit and qutrit+qubit encodings (L172–173, L609, L636).** The same group has full primitive costs on 8 qubits and on 3 qutrits + 2 qubits [Gustafson:2024kym], and the FFT on qutrit+qubit registers [Murairi:2024xpc]. A side-by-side table is expected, per primitive and per Trotter step:
   - qubit: CNOT/T counts (fault-tolerant) or two-qubit-gate depth;
   - qutrit+qubit: two-qudit-gate counts;
   - this work: layers and the number of two-cavity operations.

   The metrics differ, so a wall-clock comparison under stated gate times (e.g. ~100–500 ns two-qubit transmon gates against µs SNAPs) and a count of entangling operations would make the comparison meaningful. The qudit advantage claimed implicitly (no unused states, diagonal trace and phase gates, no trace ancilla) should be quantified. The trace ancilla of Gustafson:2024kym is replaced here by 4 controlled SNAPs. That is a clear gain and should be stated with numbers.

10. **Other qudit proposals (L185, commented out).** The commented-out intro bullet cites trapped-ion and Rydberg qudit LGT work [Ringbauer:2021lhi, Meth:2023wzd, Calajo:2024qrc, Gonzalez-Cuadra:2022hxt, Zache:2023cfj, Illa:2024kmf]. These citations should return to the live text with one or two sentences of comparison. Trapped-ion qudits reach d ≈ 7–8 with high-fidelity two-qudit gates, whereas cavities offer d ≥ 27 but weaker two-mode control. Kurkcuoglu:2025gik (two-mode bosonic quoctit) is directly relevant and is cited only in a list.

11. **Physics of the discretization (L172–173, L845).** Σ(36×3) freezes at moderate coupling, and the range of β where it approximates SU(3) is limited. Please state this with citations (Alexandru:2019nsa, Ji:2020kjk, Hartung:2022hoz, Assi:2024pdn, Carena:2022kpg). It motivates the larger groups in the Outlook.
    - The Hamiltonian in L350–354 writes the electric term as Σ e^{β Tr(g h†)}|g⟩⟨h|, which is a transfer-matrix element and not a Hamiltonian term, and it has no couplings. Please write H_KS with g² factors and define the kinetic term actually used: the Γ-Laplacian of L753 with Γ = {Re Tr g = 1}. The choice of Γ should be justified (it is one of several choices; cf. Carena:2022kpg, Lamm:2019bik).

12. **Correction of Gustafson:2024kym (L759).** The claim that λ₁,₂ = 2(9 ± √3) should read 24 and 12 is significant, since it is a correction to the authors' own earlier paper. Please state how it was checked (the numerical conjugation check at L772 is good) and give the origin of the earlier error, so that readers of the earlier paper can tell whether any of its results depend on it.

13. **ECD gate (L267–274).** ECD and the unselective qubit rotation are defined but never used. Either remove them or move them to the hardware/outlook discussion as an alternative gate set.

14. **Abstract and introduction (L158–176).** The abstract gives no result or number and says nothing about the compilation or hardware. It should state the native gate set, the per-site Trotter-step cost, and the joint-SNAP result. L167 ("NISQ era ... we don't have a large amount of qubit storage") and L166 (the reason MC is "needed") need rewording.

### C. Minor (physics)

15. L176: "extending Ref. [Kurkcuoglu:2024cfv] from d < 10 to d = 27". Please quote what was compiled there, for a like-for-like comparison of layers/d.
16. L254: "cross-Kerr shifts large enough to resolve every pair (a, b)". These are dispersive shifts of the shared transmon (χ_a, χ_b), not cavity–cavity cross-Kerr. Please clarify.
17. L418: inverting a compiled circuit (S(−θ), D(−α) in reverse order) is correct. Note that hardware asymmetries (Kerr during displacements) break this equality in practice.
18. L806: ε = 10⁻³ is stated as unreachable. With the new optimizer this changes, so update the sentence and say which piece now dominates.

## 2. Hardware discussion: assessment and proposal

**Assessment.** The current text has no hardware discussion. The `\iffalse` Platform section (L193–217) is a generic dispersive-JC derivation. It has typos ("Haynes-Cummings"), an inconsistent factor of ½ in χ a†a σz between L208 and L213, and no numbers or citations, and it ends with an unsupported claim ("possible to reach any possible state", which needs Krastanov:2015rkt). It should not be revived as is. A compact subsection (~450 words plus one table) placed after Sec. II (Qudits) or at the start of Sec. X (Resource cost) would cover what a referee needs.

**Outline**

1. Physical register: cavity mode + dispersively coupled transmon. One equation for the dispersive coupling, and the meaning of SNAP and D in that model [Krastanov:2015rkt, Heeres:2015cnj].
2. Gate times: SNAP ∝ 2π/χ, measured 0.5–6 µs at MHz χ. D at 44–72 ns, so SNAP dominates [Heeres:2015cnj, Kudra 2022, Landgraf 2024, Eickbusch:2021uod].
3. SRF trade-off: T1 up to 2 s bare [Romanenko:2018nut] and 15–26 ms with a transmon [Milul 2023, Kim:2025ywx], at χ ≈ 40–100 kHz. No SNAP has been run on SRF. Floquet/QOC SNAP proposals reach 1.5–10 µs [You 2025]. 35 SNAP levels are needed here, against ≤17 demonstrated.
4. Fidelity status: state fidelities only, 3–4% per layer; RB 2.4–4.6% for a logical SNAP [Reinhold 2020]. Hence layers are used as a relative metric.
5. Two-cavity operations: the joint-SNAP precedent [Xu 2020], the χ-ratio requirement, the 729-pair problem for U×, and beam splitters for routing [Lu 2023, Kim:2025ywx].
6. Wall-clock table per site-step, and the per-layer error that a useful simulation would need.

**Draft text (LaTeX-ready; voice-checked, 1 metric out of range, no A-flags)**

New bibliography entries are needed for the placeholder keys. Fetch INSPIRE texkeys before use.

| placeholder | reference |
|---|---|
| Kudra:2022 | M. Kudra et al., PRX Quantum 3, 030301 (2022), arXiv:2111.07965 |
| Landgraf:2024 | J. Landgraf et al., PRL 133, 260802 (2024), arXiv:2310.10498 |
| Reinhold:2020 | P. Reinhold et al., Nat. Phys. 16, 822 (2020), arXiv:1907.12327 |
| You:2025 | You et al., Phys. Rev. Applied 24, 034072 (2025), arXiv:2506.03034 |
| Xu:2020 | Y. Xu et al., PRL 124, 120501 (2020), arXiv:1810.04690 |
| Milul:2023 | O. Milul et al., PRX Quantum 4, 030336 (2023), arXiv:2302.06442 |
| Lu:2023 | Y. Lu et al., Nat. Commun. 14, 5767 (2023), arXiv:2303.00959 |
| Champion:2025 | Champion et al., arXiv:2405.15857 (multi-tone spin displacements) |
| Valadares:2026 | Valadares et al., arXiv:2602.18122 (Fock-pair rotations) |
| Huang:2026 | Huang et al., arXiv:2605.18658 (sideband JC control) |
| Wallman:2016 | J. Wallman, J. Emerson, PRA 94, 052325 (2016), arXiv:1512.01098 |
| Stryker:2019 | J. Stryker, arXiv:1812.01617 (Gauss's-law oracles) |
| Lamm:2020 | H. Lamm, S. Lawrence, Y. Yamauchi, arXiv:2005.12688 (gauge drift) |
| Brock:2025 | B. Brock et al., Nature 641, 612 (2025), arXiv:2409.15065 (qudit QEC beyond break-even) |

Keys already in references.bib: Krastanov:2015rkt, Heeres:2015cnj, Eickbusch:2021uod, Romanenko:2018nut, Kim:2025ywx, Kurkcuoglu:2024cfv, Murairi:2024xpc, Perez:2025cxl, Gustafson:2026bkx, Alexandru:2021jpm.

```latex
\subsection{Hardware model}\label{sec:hardware}
We take each register to be the Fock space of a microwave cavity mode dispersively coupled to an ancilla transmon. In the rotating frame the coupling is $\frac{\chi}{2}\hat a^\dagger\hat a\,\sigma_z$, so the transmon transition splits into photon-number-resolved lines separated by $\chi$~\cite{Krastanov:2015rkt,Heeres:2015cnj}. A SNAP gate drives these lines selectively and imparts the phase $\theta_n$ to the Fock state $\ket{n}$, while a displacement is a resonant drive of the cavity. Since the SNAP gate must resolve neighboring lines, its duration scales as $2\pi/\chi$. In three-dimensional cavities with $\chi/2\pi\approx0.5$--$8$~MHz, measured SNAP gates take 0.5--6~$\mu$s and displacements take 44--72~ns~\cite{Heeres:2015cnj,Kudra:2022,Landgraf:2024,Eickbusch:2021uod}. The SNAP gate therefore sets the duration of a layer.

SRF cavities reach photon lifetimes of up to 2~s without an ancilla~\cite{Romanenko:2018nut} and of 15--26~ms in devices with a transmon ancilla~\cite{Milul:2023,Kim:2025ywx}. In these devices $\chi/2\pi\approx40$--$100$~kHz, and a standard SNAP gate would take tens of $\mu$s. No SNAP gate has yet been demonstrated on an SRF cavity. Floquet-enhanced SNAP gates combined with optimal control have been proposed to reduce the duration to 1.5--10~$\mu$s at these dispersive shifts~\cite{You:2025}. Note also that our circuits apply SNAP phases on the lowest $d+8=35$ levels, while existing experiments have applied nonzero phases on at most about 17 levels~\cite{Kudra:2022}.

The reported fidelities of SNAP-based control are state fidelities, with losses of 3--4\% per layer~\cite{Heeres:2015cnj,Kudra:2022}. The only gate-level benchmark is an interleaved randomized-benchmarking error of 2.4--4.6\% for a SNAP gate on a logical qubit~\cite{Reinhold:2020}. To our knowledge, no process fidelity of a SNAP--displacement unitary on $d\geq4$ levels has been reported. For this reason we use the number of layers as a relative cost and do not convert it into an expected circuit fidelity.

The controlled pieces require the joint SNAP of \cref{eq:joint_snap}, mediated by a transmon coupled to both cavities. A two-cavity SNAP gate of this type has been demonstrated on nine joint Fock states, where a 2~$\mu$s multi-tone pulse implemented a CZ gate with an intrinsic fidelity of 0.89~\cite{Xu:2020}. For the $27\times4$ register the lines $\chi_a a+\chi_b b$ must be non-degenerate, which holds for example for $\chi_a=4\chi_b$. The gate time is then set by the smallest line spacing and not by the number of pairs. The multiplication gate couples two $d=27$ registers and requires $27^2=729$ resolved pairs. Beam splitters between cavities reach SWAP fidelities of 99.9\%~\cite{Lu:2023} and of 99.7\% in an SRF device~\cite{Kim:2025ywx}, and could be used to bring registers into contact.

\Cref{tab:walltime} converts the layer counts of \cref{sec:resources} into the duration of one Trotter step of a single site in 2+1 dimensions. Even for the fastest measured SNAP gates this duration is of order 1~ms, comparable to the cavity lifetimes quoted above. Moreover, a Fock state $\ket{n}$ decays at the rate $n/T_1$, and the logical states of the $d=27$ register have a mean occupation of 13. Reaching a site fidelity of 0.9 per Trotter step would require an error of about $5\times10^{-5}$ per layer, three orders of magnitude below the measured values.

\begin{table}[t]
\centering
\SetTableProperties
\begin{tabular}{lccc}
\TopRule
SNAP duration & $\epsilon=0.1$ & $\epsilon=0.01$ & $\epsilon=0.001$ \\
\HeaderRule
0.5~$\mu$s (measured~\cite{Kudra:2022}) & 0.9 & 1.0 & 1.3 \\
1.5~$\mu$s (Floquet, simulated~\cite{You:2025}) & 2.5 & 2.9 & 3.6 \\
2.1~$\mu$s (measured~\cite{Landgraf:2024}) & 3.4 & 3.9 & 4.9 \\
14~$\mu$s ($2\pi/\chi$ at 71~kHz~\cite{Kim:2025ywx}) & 23 & 26 & 32 \\
\BotRule
\end{tabular}
\caption{Duration in ms of one Trotter step of a single site in 2+1 dimensions, for the layer counts of \cref{sec:resources} and a displacement of 50~ns per layer. Gates are applied serially, and idle, measurement, and reset times are not included. The last row is a lower bound for a standard SNAP gate at SRF dispersive shifts.}
\label{tab:walltime}
\end{table}
```

Notes on the draft:
- Table values use 1600/1850/2300 layers plus 50 ns D per layer. Regenerate them from the final Table I.
- The last sentence of the hardware paragraph (5×10⁻⁵ per layer) uses ~2000 layers and F = 0.9, and should be recomputed from the final counts.
- "729 resolved pairs" assumes U× is realized by a joint SNAP. Adjust it once the authors decide how comment 4 is handled.

## 3. Expanded Conclusions and Outlook (draft, ~640 words, voice-checked: 1 metric out of range, no A-flags)

This replaces L842–847 and keeps the fermion sentence and the Σ(1080) reference. Numbers (1600/1850/2300, 104→24) must be synced with the final Table I. The statement that Σ(360×3) has no Δ(27)-type factorization rests on Σ(360×3) ≅ 3.A6 (its only proper nontrivial normal subgroup is the center Z3). The authors should confirm this before keeping it.

```latex
\section{Conclusions and Outlook}\label{sec:conclude}
In this work, we have constructed the primitive gates for the $\ds$ gauge group on a register of one $d=27$ and one $d=4$ qudit, using $\ds=\Delta(27)\rtimes\mathbb{Z}_4$. The inverse gate is built from the principal series and a conjugation gate $\Uc$, and the same conjugation reduces the multiplication gate to a controlled $\Uc^b$ followed by register-controlled sums. The trace and phase gates are diagonal and need only SNAP gates conditioned on the value of $\ket{b}_4$. The Fourier transform follows the FFT along $\mathbb{Z}_3\triangleleft\Delta(27)\triangleleft\Delta(54)\triangleleft\ds$ of Ref.~\cite{Murairi:2024xpc}. 

We have compiled every piece into SNAP--displacement layers. One Trotter step of a single site in 2+1 dimensions requires about 1600, 1850, and 2300 layers for $\epsilon=0.1$, $0.01$, and $0.001$. The multiplication gate dominates this count, followed by the Fourier transform. Compiling the controlled conjugation as one circuit with joint SNAP gates lowers its depth from 104 to 24 layers.

These layer counts are a relative cost. As discussed in \cref{sec:hardware}, one site-step corresponds to milliseconds even for the fastest measured SNAP gates, and the per-layer error would have to fall by about three orders of magnitude. The most direct improvement is a faster SNAP gate at SRF dispersive shifts~\cite{Landgraf:2024,You:2025}, which shortens every estimate in this paper without changing the compilation. The first hardware milestones are a SNAP gate on $\gtrsim30$ levels of an SRF cavity and a joint SNAP gate resolving all 108 pairs of a $27\times4$ register.

Other native gate sets could exploit the structure of the primitives. Pulse-level optimal control outperforms SNAP--displacement and ECD decompositions by factors of 2--10 in simulations at $d=6$--$8$~\cite{Kurkcuoglu:2024cfv}. The duration of ECD gates is independent of $\chi$~\cite{Eickbusch:2021uod}, which may favor them at SRF dispersive shifts despite their larger gate count. Multi-tone spin displacements reach arbitrary qudit unitaries, including the qudit Fourier transform, in $\mathcal{O}(d)$ layers in numerical studies for $d\le10$~\cite{Champion:2025}. Most of our pieces are permutations, and gate sets with two-level rotations between arbitrary Fock states~\cite{Valadares:2026} could write a permutation of $d$ levels as at most $d-1$ transpositions. Whether this lowers the depth is open, since sideband-based shift gates have so far required a depth comparable to generic unitaries~\cite{Huang:2026}.

In this work each piece was compiled separately, and the infidelities of the pieces were added. Consecutive pieces could instead be compiled as one circuit. The clearest case is the kinetic term on each link, $\mathfrak{U}_F^\dagger\,\mathfrak{U}_{\rm phase}(\theta)\,\mathfrak{U}_F$, which is a single unitary on the $27\times4$ register. Compiling it directly with joint SNAP gates could reduce its depth, as it did for the controlled conjugation, although the compiled circuit would then depend on $\theta$. We leave this to future work.

A related question is the accumulation of coherent synthesis errors when the same compiled circuits are repeated over many Trotter steps. Drawing each piece from several compiled circuits of equal depth may convert these errors into incoherent ones~\cite{Wallman:2016}. Gauss-law checks~\cite{Stryker:2019} and gauge-drift suppression~\cite{Lamm:2020} offer error detection and mitigation from the gauge symmetry itself. Since the logical levels are the lowest Fock states, the present encoding has no protection against photon loss. Error-transparent SNAP gates~\cite{Reinhold:2020} and qudit error correction in bosonic codes~\cite{Brock:2025} have been demonstrated, and combining them with group-valued registers remains to be explored.

Looking forward, primitive gates should be constructed for the larger subgroups $\dsa$ and $\dsb$, whose qubit circuits are known~\cite{Perez:2025cxl,Gustafson:2026bkx}. Both contain $\Delta(27)$ as a normal subgroup, with quotients of order 8 and 24, so registers of dimension $27\times8$ and $27\times24$ and the conjugation construction of \cref{sec:inverse} may carry over. In contrast, $\Sigma(360\times3)$, which has lower discretization errors~\cite{Alexandru:2021jpm}, has no such factorization and will require a different encoding. Finally, the primitives must be assembled into full lattice simulations. This includes the assignment of link registers to cavities, the routing of registers for the multiplication gates of each plaquette, the parallelization of plaquette and link terms, and the inclusion of Wilson or staggered fermions.
```

## 4. Should the qubit+qutrit circuits (top panels of Figs. fft_delta27, fft_delta54, fft_sigma108) be kept?

**Recommendation: keep them, slimmed, with explicit "adapted from Ref. [Murairi:2024xpc]" attribution.** The reasons:

- The text of Sec. VIII (L646–742) is written entirely in the qutrit+qubit digit language (a₀, a₁, a₂, b₀, b₁, controls C^{a₀⁰, b₁}, Z₂, SWAP_(1,2)). Without the top panels, these equations cannot be parsed. Removing the panels would force a rewrite of the section in qudit-level notation, which is more work and less transparent.
- The side-by-side display is the paper's main visual argument: each qutrit+qubit stage becomes one compiled SNAP+D block on the qudit register, and the colors link the stages to the infidelity plots.
- Against keeping them: they reproduce published figures (attribution and copyright under APS reuse are fine, but they must be labelled), and they add length.

A compromise that satisfies both concerns:
- Keep the Σ(36×3) figure* with both panels, since it contains the Δ(54) and Δ(27) stages as sub-blocks.
- Reduce the Δ(27) and Δ(54) figures to their qudit panels only, or merge them into one two-panel figure.
- Add a one-line digit map (a = 9a₀ + 3a₁ + a₂, b = 2b₁ + b₀) in a caption so the qudit panels can be read alone.

If space is tight, only citing is acceptable only if Sec. VIII is rewritten in register-level notation.

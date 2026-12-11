# Full-text verification: alternative gate sets and depth scaling

Checked Dec 2026 against arXiv PDFs (version noted), plus Crossref and Europe PMC for journal versions. Covers claims in `alternative_gate_sets.md` and the matching report lines (§SNAP+D scaling, ranked-alternatives table, Q3 paragraph, Outlook). Key: **V** = verified, **C** = corrected, **NF** = not found in full text, **INF** = the previous agent's own inference presented as a source result. "Sim" = numerics, "meas" = hardware.

## Kürkçüoğlu, Lamm, Maestri, arXiv:2410.16414v1
- V: D 0.01–0.2 µs ("gate times range from 0.01 − 0.2 µs depending on α", §IV.B.1). These are **assumed** values (refs 31, 35, 162), not measured.
- V: SNAP 1–50 µs ("SNAP gate times between 1 − 50 µs"). Assumed.
- V: ECD 0.1–0.5 µs (α0 ~ 30); R(θ,φ) "O(0.01 µs)". Assumed.
- V: parameter counting. S+D B = (d²−2)/(d+1) ~ O(d); ECD "4/3 d² − 1 blocks" (§IV.B.2). The latter counts SU(2d) because the qubit may stay entangled.
- C: "ECD 16/36/64 blocks on permutations." The text says "B_ECD = 16, 36, 64 for d = 4, 6, 8", at fiducial I = 1e-4 (§VI, Fig. 10). That is for **two specific gates only**: X^(3,4) (one adjacent transposition) and R_X^(3,4)(π/10). It is not for permutations in general and not for Fourier transforms. The paper's fit is "B_ECD ∼ d²", not (4/3)d².
- C: "S+D block counts fit sublinearly." This is for the same two gates: "nearly constant B_S+D ∼ 2 − 3 for all d", which "suggests B_S+D scales sublinearly". Separately, all d! permutations for d = 3–6 were fit to F_perm ≈ 1 − exp[−3.8(B/d)^0.5] (S+D only, §IV.B.1, Figs. 3–5).
- What was compiled (all sim):
  - State prep: |0⟩→|3⟩, the d-Hadamard state, and X^(3,4), R_X(π/10), U_2 applied to a random state.
  - d = 6 gates: X^(3,4), X^(2,5), X^(2,3)X^(4,5), and R_X^(3,4)(π, π/5, π/10).
  - d = 4, 6, 8 gates: X^(3,4) and R_X^(3,4)(π/10).
  - **No Fourier-transform unitary was compiled.** The only "Fourier" item is preparing the Hadamard state from |0⟩.
- V: d = 6 totals: "T_PO ≈ 0.5 µs, T_S+D ≈ [5, 250] µs, T_ECD ≈ [3.6, 18] µs". These use 5 S+D blocks and 36 ECD blocks at I ≲ 1e-5.
- V: d = 8 totals: "T_PO ≈ 2.0 µs, T_S+D ≈ [4, 200] µs, T_ECD ≈ [6.4, 32] µs". These use 4 S+D blocks and 64 ECD blocks, at the looser I ≲ 1e-3.
- V/nuance: "2–12×" is the abstract's phrase. The body says "at least a factor of 10" at d = 6 and "a more modest factor of 2" at d = 8. The PO pulse also took 0.5 µs at d = 4 (Table II).
- V: d_b = [2, 22] (Eq. 36). This assumes constant B_S+D and B_ECD/B_S+D ~ d. With B_S+D = d the range becomes [2, 500], a caveat the notes omit. Quote: "neither gate decomposition is decisively better" (wording differs slightly).
- C (report l.83, table rank 2): "GRAPE has the largest **demonstrated** per-gate advantage." It is **simulated only** (LBFGS, Chebyshev-basis optimal control, fiducial χ = 0.3 MHz, T1 = 10 ms). It is not GRAPE in the piecewise-constant sense and not hardware.

## Huang, Kasaba, DiNapoli, Roy, Chakram, arXiv:2605.18658v2 (29 Aug 2026)
- V: native set is alternating g–f ancilla rotations and a JC sideband |f,n−1⟩↔|g,n⟩, detuned by δ and set to a 2π rotation on the cutoff |f,d−1⟩↔|g,d⟩ (Fig. 1).
  - **C: these are not arbitrary-pair or single two-level rotations.** Each JC layer mixes all doublets at once. Circuits are found by multistart gradient-descent numerics.
  - The report's Outlook and table row 1 put this paper alongside "arbitrary two-level rotations between Fock states". That pairing is wrong for 2605.18658; only 2602.18122 does pairwise Givens rotations.
- V: O(d²) depth. "circuit depth required to reach a given target infidelity scales as O(d²)". Sim (Fig. 2, d ≈ 2–8) plus parameter counting (SI S8: 4 parameters per layer).
- V: O(d^{3/2}) time. From a √d bosonic-enhancement argument, not a measured scaling.
- **Flag for the permutation argument:** the O(d²) depth was found **for shift gates**, i.e. cyclic permutations. Their quadratic prefactor is "comparable" to Haar-random unitaries (Fig. 2c,d). So in this scheme permutations are *not* cheaper than generic unitaries.
- V: qutrit shift gate needs 6 layers with detuning optimization and 8 without (>99% decoherence-free).
- V: d = 3 set gives "mean post-selected process fidelity of 95.7%" over a representative sample of Clifford, T and Givens gates; "96.3%" after an extra phase-gate correction. Meas, process tomography.
- C/nuance: d = 4, 5 shift gates at "95.3% and 94.2%" are a **state-fidelity proxy averaged over Fock-state inputs**, not process fidelity (meas, post-selected). The SI gives 94.1% for ququint, a minor inconsistency.
- V: "modest 55 µs transmon coherence time" limits sideband pulses to ~99%. With T1, T2 ~ 500 µs, qutrit gates should reach "above 99.3%".
- V: rates "more than an order of magnitude larger than the dispersive shift" (generic, cites ref 15). In this experiment |χ_f/g_JC| ≈ 0.5 and χ_f ~ 350 kHz.
- V: adjacent-only rotations increase depth "to O(d³) [44]", where [44] = Liu et al. PRX 13, 021028 (2023), a transmon qudit.
- V: O(d) depth needs "O(d) simultaneous drives [45]", where [45] = Champion PRX 15, 021096.
- V: SNAP caveat (SI S8): "an arbitrary SNAP would require d serial rotations, driving the layer scaling … back to O(d²)". The SI also says S+D is O(d) by parameter counting, and contrasts typical SNAP (~2 µs) with sideband SWAP (~200 ns). It leaves the crossover dimension undetermined.
- C (report table row 21, implied): the device is the same weak-χ multimode **aluminum** flute cavity as 2503.10623, not SRF Nb.

## Valadares … Gao, arXiv:2602.18122v3
- V: flux-activated resonant JC; "realise efficient arbitrary rotations between a pair of Fock states". Defined as R̂_{nA,nB}(θ) Givens rotations.
- C (implementation): a Givens rotation is **three steps**: a multi-tone J_x swap |nA+⟩→|(nB−1)−⟩, a sideband rotation by θ, and a reverse J_x. A ~200 ns adiabatic flux detuning follows. It is not one native pulse.
- V: demonstrated only R̂_{1,4}(θ).
  - Wigner state fidelities are 80/76/71/68% for θ = 0, π/4, π/2, π (meas). θ = π is the transposition case: 68%.
  - R̂_{1,4}(π/4) has F_process ≈ 0.78 and F_avg ≈ 0.85, obtained "with the help of simulations" (no RB or process-tomography data).
  - Projected values with transmon T1 = 100 µs, Tφ = 50 µs are F_process ≈ 0.89 and F_avg ≈ 0.92.
- V/fill gap: durations are "a few 100s ns" per JC transition, and operations take 500–800 ns.
  - Superposition prep took 640 ns at 93 ± 3% and 688 ns at 89 ± 2%.
  - Fock |5⟩ took 800 ns at 75 ± 2%.
  - "100s of nanoseconds" is V.
- Context omitted by notes and report: 4N6 Al coaxial λ/4 cavity with T1 = 590 µs; flux-tunable transmon with T1 ≈ 23 µs and T2echo ≈ 3.5 µs; g/2π = 12.2 MHz. Not SRF. Compatibility with an ms SRF cavity is untested (INF).
- INF (report l.81, Outlook): "each transposition is one rotation, so ≤26 per permutation at d = 27" is the agent's inference. It also counts each rotation as one step when it is three pulses plus a detuning.

## Huang … Chakram, arXiv:2503.10623v1 (= PRX 16, 011058 (2026), DOI 10.1103/t4cv-y398, retitled "Fast Sideband Control of a Multimode Cavity Memory with Weak Dispersive Coupling to a Transmon")
- Identified: fast sideband control of a 10-mode cavity. DOI verified via Crossref, published Mar 2026.
- V: SWAP gates "up to 30 times larger than the bare dispersive coupling"; 150–350 ns, 15–30× (conclusion).
- C: notes say "photon-number-selective SWAPs up to 30× faster". The 30× applies to transmon–cavity SWAPs in general. Number-selective SWAPs are a separate technique.
- V: binomial encoding gate in "4 µs (less than 1/χ)" at 96.3%. This is an **average post-selected final *state* fidelity** over input states, not a gate fidelity.
- V: NOON states across mode pairs; Law–Eberly protocol for state preparation (§I).
- NF: the quote "scales poorly with Hilbert space dimension" is not in v1, the only arXiv version. v1 instead says incommensurate √n sideband rates "pose significant challenges in implementing arbitrary gate operations [34]". The published PRX text was not accessible.
- C (report table row 21, "10-mode SRF cavity"): the cavity is a monolithic **5N5 aluminum flute** cavity with cavity T1 ≈ 0.6–1.3 ms and χ ≈ 100–200 kHz. It is not SRF/Nb.

## Champion, Wang, Parker, Blok, arXiv:2405.15857v1 (PRX 15, 021096; published title "Efficient control of a transmon qudit using effective spin-7/2 rotations")
- V: multi-tone spin displacement plus virtual SNAP gives an arbitrary qudit unitary "in O(d) physical pulses". Transmon qudit, not a cavity (meas).
- C/nuance: displacement fidelities 0.9971(1), 0.9931(1), 0.9895(3) were measured only at **d = 3, 5, 8**.
  - They are inferred from logical-qubit Clifford RB in a spin-cat encoding (F_D = F_RB^{1/N}), not from qudit RB.
  - Displacement pulses were 48, 100 and 140 ns.
- V: O(d) depth is **numerical** (SI §B, Fig. S4).
  - "we sample 100 Haar-random d × d unitary matrices" for d = 2–10.
  - N = d layers succeed in every case; N = d−1 succeeds in all but a few.
  - The authors say a rigorous proof is unclear.
  - The qudit Hadamard (Fourier) Ĥ_d follows the same trend. This is a d ≤ 10 Fourier data point the report doesn't mention.
- C (report l.70, notes Q1): this numerics is for **spin** displacements, a finite-dimensional J_y generator. It does not directly establish O(d) for bosonic S+D.

## Roy et al., PRX 15, 021009 (2025) = arXiv:2405.15695v4
- Identified (Crossref DOI match). Cornell/Sherbrooke group, Fatemi and Royer.
- Shows: qubit comb drives (MEM) reshape a 3D-cavity oscillator so that resonant cavity drives generate spin operators on 2J+1 Fock levels.
  - Demonstrated linear SU(2) spin rotations for J = 1, 3/2, 2 (d ≤ 5) and nonlinear spin rotations.
  - Demonstrated four logical gates on a spin-cat qubit (meas).
- Not shown: no qudit unitary-synthesis depth scaling and no gate-fidelity benchmark of the kind Champion reports. Cavity T1 is 132–396 µs. It is a bosonic analogue of Champion's spin displacement, not an O(d) compilation result.

## Job, arXiv:2307.11900v1
- V: V_k(α) = D(α)R_π(k)D(−2α)R_π(k)D(α), α = θ/(4√(k+1)), adjacent levels only. Each V_k has 3 D and 2 SNAPs.
- V: classical compile cost O(d³) ("∼ 2d³" multiply-adds, ~1 s for d = 256); per-rotation infidelity ~O(θ⁶) (sim).
- C: the depth is **not O(d²)** at fixed error.
  - Splitting each rotation into m pieces gives infidelity ~O(m⁻⁴) while total error grows ~O(d²).
  - Holding error constant needs m = O(√d), giving "a sequence of O(d^{5/2}) SNAP and displacement gates".
- Notes/report omit: the benchmark target is the **QFT** (Fig. 2, d up to 256, sim). This is a qudit Fourier-transform compilation in S+D.

## Heeres et al., Nat. Commun. 8, 94 (2017) / arXiv:1608.02430v1
- V: GRAPE gates on a 4-component cat logical qubit, each "1100 ns ≈ 2.4 × 2π/χ" with χ/2π = −2.2 MHz. Meas.
- V: discrepancy confirmed.
  - arXiv v1: "we infer an average gate fidelity of 0.991"; abstract "(99%, inferred)".
  - Journal (Europe PMC full text): "0.985"; abstract "(98.5%, inferred)".
  - Use **0.985** (published). It is RB-inferred.
- V: "all gates are implemented with an approximately equal infidelity of 1%" (iRB). Dominant error is transmon dephasing (T2 ≈ 43 µs).

## Diringer et al., PRX 14, 011055 (2024) = arXiv:2301.09831v3
- V: {CNOD(α_i), R(φ,θ)} is universal for multiple modes plus one ancilla. This is **proven in the supplement (theory)**, not demonstrated as arbitrary unitaries.
- Demonstrated (meas): separable cats in two modes and a two-mode Bell-cat, in an Al flute 3D cavity with χ/2π ≈ 220 and 33 kHz.
  - Generation times were 476, 620 and 1312 ns, a 14×, 75× and 36× speedup over 3π/χ.
  - No gate or process fidelities; state-level characterization only.
- Paraphrase OK: the operation time is "not limited by the inverse of the coupling rate … exceed it by almost 2 orders of magnitude".

## Eickbusch et al., Nat. Phys. 18, 1464 (2022) = arXiv:2111.06414
- V: "over an order of magnitude" faster; Fock |1⟩ 98 ± 1%; 11.1 dB squeezing; χ = 2π × 32.8 kHz; T1,c = 436 µs; t_D = 44 ns, t_q = 24 ns; |1⟩ "about 30 times faster than 2π/χ".
- NF: no d-dependent block-count scaling ((4/3)d² or d²) for unitaries appears anywhere. Its only gate results are simulated logical T (N = 3) and S (N = 4) at F ≈ 0.99.
- The (4/3)d² − 1 count and the 16/36/64 fit come from 2410.16414 (see above). The report's ECD row cites 2111.06414 only for speed, which is fine.

## Liu et al., PRX Quantum 7, 010201 (2026) = arXiv:2407.10381 (Crossref verified)
- V: beam-splitter SWAP "∼ 100 ns, 99.92% fidelity in the single photon subspace", citing Lu et al. (ref 116).
- No relevant qudit gate-set cost comparison:
  - Its QFT (§VII.B) is an n-**qubit** QFT routed through an oscillator, with gate count O(2^{n+a} log(1/ε)). It is not a Fock-basis qudit Fourier transform.
  - Its numerical-compilation appendix (Fig. 31) compares CD+R against SNAP only for state preparation (Fock, GKP).
  - Nothing on permutation unitaries.

## Summary of inferences presented as results
- The "≤26 rotations per permutation" Givens advantage is the agent's inference. 2605.18658's own data show shift gates need the same O(d²) depth as Haar-random unitaries.
- "Best for permutations and controlled permutations" (table row 1) is unsupported by either JC source.
- ECD at d = 27 (~970 blocks, 100–490 µs) and S+D at 27–1350 µs are extrapolations from parameter counting and assumed gate times. The arithmetic is correct.
- "GRAPE demonstrated 2–12×" comes from simulation (2410.16414), not hardware.

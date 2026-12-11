# Full-text verification: two-cavity / joint-SNAP sources

Scope: every claim in `two_cavity_gates.md` and in the matching rows and paragraphs of `reports/Cavity qudit gate times and alternatives.md` (two-cavity section, lines 33–51 and 91–97) that cites these sources. Each source was checked against its arXiv PDF full text, including supplements, converted with pdftotext. The figure axes in arXiv:2506.03286 were checked by rendering the page.

Status labels:
- **V** = verified
- **C** = corrected
- **NF** = not found in the full text
- **+** = missing number added

"Inferred" marks a value we derived; the paper does not state it.

---

## Xu et al., PRL 124, 120501 (2020), arXiv:1810.04690

**Gate claims**
- **V** 9-tone 2 µs pulse. Quote: "the second one has a duration of 2 µs and involves nine frequency components, each selective on one of the following nine joint Fock states |j,k⟩ (j,k = 0,2,4)". Location: main text p. 4.
  - It is preceded by a 20 ns non-selective π pulse, so the total is about 2.02 µs.
- **V** Binomial CZ fidelities. Quote: "F_CZ^ED (F_ED) … is 0.816 (0.922), which indicates the intrinsic CZ gate fidelity F_CZ = 0.894" (main text; Fig. 4 caption).
  - The intrinsic value is 1 − (F_ED − F_CZ^ED), i.e. a SPAM-subtracted estimate, not a direct measurement.
  - 0.922 is the encode/decode "round trip" process fidelity with no gate.
- **V / +** Coherent-state CZ: 0.859 / 0.954.
  - **+** The paper states intrinsic F_CZ = **0.905** for this encoding. The notes and report omit it.
  - **+** This CZ is a 2π rotation on Q3 conditional on each cavity being in vacuum, sandwiched between two pairs of displacements.
- **V** Logical Bell-state fidelity 0.861 (main text p. 4). This is a state fidelity, not a gate fidelity.

**Device parameters (Table S1)**
- **V / C** χ values to the shared transmon. The earlier read was right, and the assignment is now confirmed:
  - χ(S1–Q3)/2π = **0.524 MHz**
  - χ(S2–Q3)/2π = **1.494 MHz**
- **+** Other Table S1 entries:
  - χ(S1–Q1) = 1.599 MHz and χ(S2–Q2) = 2.670 MHz (the per-cavity ancillas).
  - Cavity–cavity cross-Kerr χ_s1s2 = 0.004 MHz.
  - S1/S2 self-Kerr terms listed as 0.005 / 0.016 MHz.
- **V / +** Coherence (Table S2):
  - S1: T1 = 480 µs, T2* = 559 µs.
  - S2: T1 = 692 µs, T2* = 312 µs.
  - **+** Shared transmon Q3: T1 = 25 µs, T2* = 25 µs, T2E = 30 µs.
- **+** Error budget (Table S4), binomial CZ:
  - encode/decode 0.08
  - relaxation/dephasing 0.04
  - conditional-pulse selectivity 0.03
  - numerical optimization 0.01
  - Kerr <0.01
  - total 0.16
  - For the coherent-encoding CZ, the selectivity error is 0.06.

**Two-cavity SNAP wording**
- **V** Quote (main text, last paragraph): "the geometric dynamics can be used to realize a two-cavity selective number-dependent arbitrary phase gate [49], which represents an extension of … SNAP".
- **+ (important)** Supplement Sec. VII, titled "TWO-CAVITY SNAP GATES", contains a small demonstration:
  - A conditional 2π rotation on Q3 is sandwiched between two pairs of displacements.
  - It produces the single-photon Bell states |Φ±⟩ = (|01⟩ ± |10⟩)/√2 with state fidelities **0.933 / 0.923**.
  - The paper says this, "combined with the single-cavity SNAP gates, … can be used to realize arbitrary universal multi-cavity control".
- **Inferred** Line spacing of the 9-tone pulse. With χ = 0.524 / 1.494 MHz, the 9 lines are j·0.524 + k·1.494 MHz. The minimum spacing is 0.892 MHz, between |4,0⟩ and |0,2⟩. So T·δ_min ≈ 1.8.

## de Graaf, Xue, Chapman, … Schoelkopf, arXiv:2406.14621 ("joint-SNAP")

**Attribution**
- **C** Authors and venue:
  - First authors are **de Graaf & Xue** (equal contribution), not "Teoh/Chou".
  - Title: "A mid-circuit erasure check on a dual-rail cavity qubit using the joint-photon number-splitting regime of circuit QED".
  - Published in **npj Quantum Inf. 11, 1 (2025)** (Crossref: issued 2025-01-07), not 2024.
- **C (important)** The transmon is **dispersively coupled to only one cavity (Bob)**, not shared by both. Quote (App. A): "here achieved with a transmon statically coupled to one mode and a strong beamsplitter interaction that temporarily activates the coupling to the other."
  - The paper credits joint-vacuum phases with a transmon coupled to both modes to its ref. [35], Wang et al. 2016.

**Couplings and pulse durations**
- **V** g_bs and χ. Quote: "|g_bs|/2π = 2.05 MHz, in excess of the dispersive coupling |χ|/2π = 1.07 MHz". Table II gives χ = 1.0660(9) MHz for Bob's transmon; Alice's own transmon has 0.7773 MHz.
- **V** Erasure check (measured):
  - Pulse: "a shorter square pulse with a duration T_p = 1.820 µs", at |g_bs/χ| = 1.04, with a 120 ns beamsplitter ramp.
  - Results (abstract): Pauli error 0.31 ± 0.01% per check; missed erasure (9.0 ± 0.5)×10⁻⁴; erasure rate 2.92 ± 0.01%. Only 0.12% of the Pauli error is transmon-induced.
- **V** Cavity T1: "T1,a = 347 µs and T1,b = 109 µs" (Table II gives 347 ± 2 / 108.5 ± 0.6 µs).

**Spectrum and selectivity**
- **V** Spectrum (Eqs. 7, 9 and 17):
  - Ω = √(g_bs² + (χ/2)²).
  - At symmetric detuning Δ = χ/2 there are "2N + 1 unique transitions", at {ω} = Nχ/2 + δm·Ω.
  - Away from that point there are "(N + 1)² unique frequencies" (App. D).
- **V** Selectivity on total N: "most useful for applying a phase conditioned on N = 0 total photons" (App. A).
- **V** (χ/g_bs)² suppression: "at large beamsplitter rates, the difference in rates becomes suppressed as (χ/g_bs)²" (App. L, N = 2 matrix elements).
- **V** T_p formulas:
  - Eq. E3: T_p = 2π√3/|χ|, the ideal square pulse for the check.
  - Eq. I1: T_p = (2π/|χ|)·√(4n² − 1), which puts a notch at the central N = 1 transition.
  - Both assume the symmetric-detuning beamsplitter regime.

**CPHASE**
- **V** Experimental CPHASE: "|g_bs/χ| ≈ 1.6" (App. A).
  - It was verified only by a Ramsey phase measurement at θ = π/2 and π (Fig. 4e).
  - **NF** No measured CPHASE fidelity and no experimental CPHASE duration are stated. The paper says "Full characterization … would require process tomography".
- **V / C** The simulated CPHASE durations of 3.194 µs (chopped Gaussian) and 1.994 µs (shaped square) are from Fig. 5.
  - They are **simulations at χ/2π = 1 MHz with g_bs/2π < 2 MHz** and infinite-bandwidth beamsplitter pulses, not the device χ of 1.07 MHz.
- **NF** "1.82 µs pulse" applied to the CPHASE. The 1.820 µs pulse is the **erasure check**, not the CPHASE.

## Meschede & Mathey, Eigen-SNAP, arXiv:2503.09292

- **V** Venue: Phys. Rev. Research 8, 013252 (2026), issued 2026-03-06 per Crossref.
- **V** Quote (abstract): "selective number-dependent phase gate operating on the in-phase eigenmodes of the two cavities".
  - Requires degenerate cavities, ω_c,0 = ω_c,1, with equal coupling to one transmon.
- **V** Theory and simulation only. √SWAP is "implemented" numerically, followed by GRAPE optimization.
- **+** Gate time is expressed in units of T = π/χ. The headline optimized point is T_g·χ/π = 3.5.
  - The Fig. 3 caption instead writes "T_g·χ/2π = 3.5", an internal inconsistency in the paper.
- **+** Simulation parameters: T_loss = 3.16 ms and transmon T1 = 316 µs, with T2 = T1/2.
- **+** Analytic infidelity: (6κ + 11/32·γ_z + 9/128·γ_−)·T_g.
- **NF** No absolute χ in MHz and no absolute gate time in µs.

## Rosenblum et al., Nat. Commun. 9, 652 (2018), arXiv:1709.05425

**Main (multiphoton) encoding**
- **V** Duration: "apply the gate within 190 ns" (abstract). Supplement: wait t_w = 100 ns plus pump t_p = 45 ns, with transmon rotations on top.
- **V** Fidelities: process F_CNOT = (89 ± 2)%; Bell F = (90 ± 2)%; input-state fidelity 92 ± 2%; identity (SPAM-only) process fidelity 92 ± 2%.
  - The 89% is **not SPAM-corrected**.
- **V** Repeated gates: "~1% per gate application, close to the ~0.5% limit set by ancilla" decoherence. Per-input decay rates were 0.6–2.1%.

**Alternative encoding**
- **C** The "alternative encoding 83.8 ± 0.4%" was not found anywhere in the paper.
  - The single-photon {|0⟩,|1⟩} encoding takes 340 ns and gives **F_CNOT = (95 ± 2)%** (Supp. Note 7, Supp. Fig. 3).

**Device parameters**
- **+** χ values (Supp. Table):
  - |e⟩: χ_eC = 1.02 MHz, χ_eT = 1.10 MHz.
  - |f⟩: χ_fC = 3.3 MHz, χ_fT = 1.9 MHz.
  - Cavity cross-Kerr χ_CT = 2 kHz.
  - On/off ratio ~300; ~10² CNOTs within coherence.
- **V / +** Coherence: cavity T1 ~2.2 ms (control) and ~2.0 ms (target). Ancilla |e⟩ T1 = 60 µs; |f⟩ T1 = 40 µs with T2f = 17 µs.
- Not a shared joint-Fock-selective pulse: the gate uses an f-level sideband on the control plus the dispersive χ_fT on the target.

## Gao et al., Nature 566, 509 (2019), arXiv:1806.07401 (eSWAP)

**Fidelities**
- **C / clarify** The main-text headline is **F_E = (84 ± 2)% averaged over θ = 0, π/4, π/2**.
  - Pauli-transfer representation, Fock {0,1} encoding, *not* SPAM-corrected.
  - SPAM-only reference: F_encode = (88 ± 2)%.
  - Binomial encoding: F_E ≈ 60% with F_encode = (77 ± 2)%.
- **V** The 0.88 / 0.82 / 0.82 values come from the **supplement χ-matrix analysis**: "The process fidelities for the eSWAP operation are 0.88, 0.82, and 0.82, for … θ = 0, π/4, π/2".
  - The identity (prep-only) process fidelity there is "F ∼ 0.85".
  - θ = 0 is the trivial (identity) eSWAP, θ = π/4 is √SWAP-like, and θ = π/2 is SWAP.
  - **C** The notes and report call the identity value a "SPAM baseline". It is a prep-only χ-matrix value, and the fidelities are not SPAM-corrected.

**Durations and device**
- **+ (was "not found")** Durations: "t_BS (∼5 µs), t_CPS (∼0.5 µs), and t_rot (∼50 ns)".
  - The circuit has 2 beamsplitters, so the total is about **11 µs (inferred)**.
  - Separately, a Fredkin gate demo has quality ≥ 0.68 uncorrected.
- **+** χ (Table SI):
  - qA–Alice 0.79 MHz; qB–Bob 1.26 MHz (qB is the control ancilla).
  - Coupler qC–Alice / Bob: 0.37 / 0.30 MHz.
  - Self-Kerr K_A ≈ 6 kHz, K_B ≈ 4 kHz.
  - Transmon T2 ~30 µs.

## Chapman et al., PRX Quantum 4, 020355 (2023), arXiv:2212.11929

**Verified claims**
- **V** "over 10³ beamsplitter operations per coherence time" and "approaching the typical rate of the dispersive coupling χ" (abstract).
- **V** "the on-off ratio is always above 2 × 10³ and can exceed 10⁵"; χ_ab/2π = −390 ± 10 Hz.
- **V** Bell state: "measurement-corrected fidelity of 95.5% ± 0.2%" via a SWAP test.

**Durations (fills the report's "—")**
- Max g_bs/2π > 1 MHz, giving a 50:50 BS in t_bs ≈ 125 ns.
- Hybrid cSWAP: χ/2π = −1.104 MHz and g_bs = |χ|/(2√3) = 2π × 319 kHz.
  - The beamsplitter drive is 750 ns.
  - The **total cSWAP is 1.3 µs**, "limited by the dispersive shift χ".
- **+** cSWAP error: "measurement-corrected infidelity of 4.5% ± 0.2%" per cSWAP, against a predicted 4.2 ± 0.1%.

**Device**
- **+** Cavity T1 482 / 91 µs; transmon T1 127 / 57 µs.

## Lu et al., Nat. Commun. 14, 5767 (2023), arXiv:2303.00959

**Speed and coupling**
- **V** "fast (∼100 ns) swaps" (abstract).
- **V** "a maximum g_BS/2π exceeding 5 MHz".
- **+** The operating point is **g_BS/2π = 2.16 ± 0.01 MHz**, with κ_BS⁻¹ = 150 µs. The decoherence bound there is F = 99.96 ± 0.01%.
- **V** "g_BS/2π ≈ 2 MHz, corresponding to t_SWAP = 125 ns". This is from a supplement comparison, not the operating point.

**Fidelities**
- **V** "average gate fidelity of 99.92%, which on detecting single-photon loss events is boosted to 99.98%". This is dual-rail RB; each random gate contains on average 4/3 beamsplitters.
- **V** Effective single-beamsplitter fidelity: "99.941 ± 0.001%, which improves on leakage detection to 99.985 ± 0.001%".

**Other**
- **V** Heating: "below ∼4 × 10⁻⁵ excitations per swap".
- **+** Up to 128 kHz of inherited cavity Kerr at the operating point. This would cause coherent errors in higher photon manifolds; the device was benchmarked in the single-photon subspace only.

## Tsunoda et al., PRX Quantum 4, 020354 (2023), arXiv:2212.11196

- **V** It is a **proposal with numerical simulation**; no gate is measured.
- **V** Hardware requirement: "only a programmable beamsplitter between two bosonic qubits and an ancilla dispersively coupled to one qubit".
- **V / wording** The abstract says "error-detected gate fidelities at the **10⁻⁴ level**". The notes' "0.01% level" is equivalent, and it refers to *in*fidelity.
- **+ (was "not found")** Durations:
  - "gates on multiphoton encoded qubits may be performed in times of 0.1 − 1 µs".
  - Table I: control-SWAP takes √3π/|χ| at g = |χ|/√3; control-joint-parity takes 2π/|χ|.
  - Ancilla rotations are 50 ns.
  - Simulations use χ_f/2π = −1 MHz and χ_e/2π = −0.5 MHz, with beamsplitter rates about 1 MHz.

## Copetudo et al., arXiv:2603.15587 (Y. Gao group, NUS)

**0/1 subspace**
- **V** CZ "in 5.244 ± 0.008 µs" (Fig. 3 caption). Controlled-T takes 1.3 µs and controlled-S takes 2.6 µs.
- **V** Coupling: g_ab/2π ≈ 90 kHz at Δ/2π = −6 MHz. It is tunable from about 10 to 300 kHz as Δ/2π runs from −20 to −2 MHz.
- **V** Residual K_ab/2π ≈ 0.3 kHz, so the on/off ratio is g_ab/K_ab ≳ 250. Coupler excitation stays below 1%.
- **V** Infidelity per gate: 3.2 ± 0.4%, 3.9 ± 0.2% and 4.3 ± 0.3% for control in |0⟩, |1⟩ and |+⟩.
  - The Fig. 3 caption gives 4.2 ± 0.3% for |+⟩|+⟩.
  - Idle reference: 0.7 ± 0.3% per gate duration.

**0/2 subspace**
- **V / C** The CZ takes 1.94 µs at Δ/2π = −10 MHz, with 3.8 ± 0.3% raw infidelity and 1.9 ± 0.1% after parity post-selection.
  - The **0.9 ± 0.3%** in the notes is **not the CZ**. It is the same drive with the control in |0⟩, post-selected, used as a reference.

**Other claims**
- **C** "<5%" is not in the abstract. It appears in the intro ("average imperfection per gate below 5%") and in the conclusion.
- **V** Rotation-symmetric code condition: g_ab·T = π/(NM). The PDF text extraction is garbled here, but the formula is consistent with the surrounding text.
- **V / reconciled** The two sets of χ values were measured at different coupler settings:
  - The main text uses "χ_a/2π ≈ 2.8 MHz and χ_b/2π ≈ 3.0 MHz" to check g₁/2π = 1.024 MHz in Fig. 2a.
  - Table S1 gives coupler–cavity χ = 0.8 / 0.5 MHz and states that coupler values "correspond to the operating flux-bias point" (ω_c/2π = 5.22 GHz).
  - So 2.8 / 3.0 MHz belong to the calibration bias (inferred), and 0.8 / 0.5 MHz to the operating bias.
- **+** Auxiliary transmon–cavity χ: 0.77 MHz (Alice) and 2.16 MHz (Bob). Cavity self-Kerr: 1.3 and 2.4 kHz.

## Kim, Roy, … Lamm, … (SQMS), arXiv:2506.03286 (v4, Jul 2026)

**Device**
- **V** Two modes of **one** two-cell niobium TESLA-geometry cavity (Alice 5.779 GHz, Bob 6.872 GHz), with one transmon.
- **V** Table S1 parameters:
  - χ_ae = −2π × 71 kHz and χ_be = −2π × 96 kHz.
  - Self-Kerr K_a = −2π × 2 Hz and K_b = −2π × 19 Hz.
  - Cavity T1 = 20.6 / 15.6 ms; pure dephasing times 43.2 / 59.8 ms.
  - Transmon T1 = 147.4 µs, T2R = 47.3 µs, T2E = 205.8 µs.

**VRBS fidelities**
- **V** "coherence-limited beamsplitter fidelity of 99.686 ± 0.004%".
  - This number comes from fitting the oscillation decay (Eq. 1, F* ≈ 1 − πκ_BS/(4g_BS)). It is not RB or tomography.
- **V** Erasure post-selected: "99.810 ± 0.003%".
- **+** Error-detected SWAP: infidelity drops from 0.4% to 0.2% per SWAP with mid-circuit heating checks. Transmon heating is 1.167 ± 0.003% per swap.

**VRBS duration (not stated in the text)**
- **NF** The text gives no beamsplitter rate or duration. Sideband rates are 269.5 / 301.8 kHz.
- **+ (inferred from Fig. 3b)** g_BS/2π ≈ 18 kHz at the operating point (Δ ≈ 5 MHz), so:
  - **50:50 BS ≈ 7 µs**
  - **SWAP ≈ 14 µs**
- Fig. 3d, where 100 SWAPs plus per-swap transmon readouts take about 1.7 ms, is consistent with this.

**Other claims**
- **V** Quote: "the standard SNAP gate duration should be sufficiently longer than 2π/|χe|".
- **V** Fock |20⟩ preparation fidelity with post-selection: 95.3 ± 1.9% (Alice) and 94.6 ± 1.1% (Bob).
- **V** CSUM₁₀ "{64%, 79%, 93%, 96%}" for N_block = 10, 16, 26, 30. This is numerical unitary synthesis, not measured.

## Gaps filled

**Wang et al., Science 352, 1087 (2016), arXiv:1601.05505**
- One three-level transmon is coupled to both cavities:
  - χ_ge/2π = 0.71 MHz (Alice) and 1.41 MHz (Bob).
  - χ_ef/2π = 1.54 MHz (Alice) and 0.93 MHz (Bob).
  - Cavity T1 = 2.2–3.3 ms (Alice) and 1.2–1.7 ms (Bob).
- The two-mode cat is prepared with conditional displacements plus a rotation R_π^{00} conditional on the joint vacuum |0⟩_A|0⟩_B. This is the first joint-Fock-selective pulse; its selectivity error is about 1%.
- Durations from the error budget:
  - g–e superposition about 0.65 µs during preparation.
  - Joint-parity mapping about 0.25 µs (waits of 184 ns; ancilla rotations of 16 ns).
- Measured fidelities:
  - Two-mode cat state fidelity 81% (α = 1.92), not corrected for parity-measurement infidelity.
  - Cat-qubit Bell state 78% by direct fidelity estimation.
  - Joint-parity measurement infidelity about 3%; total error budget about 19%.
- No gate fidelity is reported; the experiment is state preparation plus joint-parity measurement.

**Gao et al., PRX 8, 021073 (2018), arXiv:1802.08510**
- Four-wave-mixing beamsplitter through a coupler transmon qC.
- At g/2π = 34 kHz, "T_BS = π/4g ≈ 3.6 µs", with "an infidelity of ∼1%". This is inferred from decoherence (τ_BS ≈ 400 µs), not benchmarked.
- HOM contrast 98 ± 1%.
- χ: qA–Alice 1.01 MHz; qC–Alice / Bob 0.62 / 0.26 MHz. Cross-Kerr χ_ab < 0.1 kHz.

**Teoh et al., PNAS 120, e2221736120 (2023), arXiv:2212.12077 (dual-rail)**
- **Proposal only.**
- Ancilla gates take "T_gate ≈ 1 µs" (scaling as 1/χ_gf). The ZZ(θ) gate is projected at about 10⁻² erasure and about 10⁻⁴ Pauli error per two-qubit gate.
- Its single-qubit numbers ("99.98% … ∼50−100 ns per gate") cite Lu 2023 and its ref. [78]; they are not measured in this paper.

## Report-level corrections (lines 3, 33–51, 91, 97)

- **Line 35: "Non-Gaussian, ancilla-mediated entangling gates sit at 83–90% process fidelity."** Too low as a blanket statement.
  - Newer non-Gaussian gates reach about 95–96% per gate: Chapman cSWAP 95.5% (measurement-corrected), Copetudo CZ 96–97%, and Rosenblum's single-photon encoding at 95%.
  - The 83–90% range applies to Rosenblum 2018 (multiphoton), Xu 2020 and Gao 2019.
  - Only Xu's 0.894 / 0.905 is SPAM-corrected. Q1 of the notes says "SPAM-corrected" for the whole family, which is wrong.
- **Line 43 (Gao 2019 duration "not found")**: about 11 µs (2 × ~5 µs BS + 0.5 µs CPS). The main-text fidelity is 84 ± 2% averaged over three angles.
- **Line 45 (Chapman duration "—")**: cSWAP 1.3 µs; 50:50 BS 125 ns.
- **Line 46 (Teoh/Chou)**:
  - Change the attribution to de Graaf, Xue et al., npj QI 11, 1 (2025).
  - Add that the transmon couples to one cavity only.
  - Mark the CPHASE durations as simulations at χ = 1 MHz.
- **Line 47 (SQMS VRBS duration "not found")**: about 14 µs SWAP and about 7 µs 50:50 BS (inferred from Fig. 3b).
- **Line 37 / Q2 takeaway ("only Xu ran a joint-Fock-selective pulse")**: Wang 2016 already used a joint-vacuum-selective R_π^{00}, and Xu's supplement Sec. VII demonstrates a "two-cavity SNAP" (2π on one joint Fock state) for Bell states at 0.93.
  - The "9 pairs maximum" statement still holds as the largest number of joint states addressed at once.
- **Q1 table, Rosenblum "alternative encoding 83.8 ± 0.4%"**: wrong. It should be 95 ± 2% at 340 ns (single-photon encoding).
- **Q3 inference ("Xu and Yale pulses are 2/χ to 3/χ")**: in units of 2π/χ_min the pulses are shorter.
  - Xu: 2 µs ≈ 1.05 × 2π/χ(S1–Q3), or ≈ 1.8/δ_min of the 9-line grid.
  - Yale: 1.82 µs ≈ 1.9 × 2π/χ.
  - The prefactor c ≈ 1–2 used in the report is therefore consistent.

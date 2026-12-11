# Two-cavity (two-mode) gates in superconducting bosonic hardware, and the "joint SNAP"

Scope: measured and proposed gates between two microwave cavities. The focus is on operations that would serve as a joint SNAP, S = Σ_{a,b} e^{iθ_{a,b}} |a⟩⟨a|⊗|b⟩⟨b|, using one ancilla transmon dispersively coupled to both cavities. Numbers are reported as stated in the source. "Measured" means an experimental demonstration and "proposed" means theory or simulation only. Research cut-off: Dec 2026. About 18 tool calls were used, so several items are listed as gaps rather than guessed.

## Q1. Measured durations, fidelities and χ values of two-cavity gates

### Takeaway
Measured two-cavity entangling gates fall into four families:
- **Ancilla-mediated sideband / geometric gates:** about 0.2–2 µs, process fidelity about 0.83–0.90, SPAM-corrected.
- **Parametric beamsplitters:** about 100 ns SWAP, 99.9% to 99.98% fidelity.
- **Raman-assisted cross-Kerr CZ:** about 2–5 µs, about 3–5% error per gate.
- **SRF virtual-Raman beamsplitter:** 99.7–99.8% fidelity.

Only Xu et al. 2020 actually ran a multi-frequency pulse that is selective on joint Fock states (a,b) through a shared transmon. That pulse resolved 9 pairs in 2 µs, with χ of order 0.5–1.5 MHz.

### Summary table

| Work | Type | Hardware / χ | Dimensions addressed | Duration | Fidelity (as stated) | M/P |
|---|---|---|---|---|---|---|
| Rosenblum et al., Nat. Commun. 9, 652 (2018), arXiv:1709.05425 | CNOT between multiphoton (cat/Fock) qubits in two cavities, one shared RF-driven transmon (sideband) | two coaxial stub cavities, T1 ~ 2 ms | qubit⊗qubit (multiphoton encodings) | ~190 ns (340 ns for an alternative encoding) | process F = 89 ± 2%; Bell 90 ± 2%; ~1% decay per repeated gate (ancilla-decoherence limit ~0.5%); alternative encoding 83.8 ± 0.4% (from a figure excerpt, unverified) | M |
| Xu et al., PRL 124, 120501 (2020), arXiv:1810.04690 | Geometric CZ via shared transmon Q3; coherent-state and binomial encodings | Q3 couples to both cavities; table extraction gives χ(Q3–S1, S2) of roughly 0.52 and 1.49 MHz (table garbled, assignment uncertain); cavity T1 ~480 µs (S1) | binomial {(\|0⟩+\|4⟩)/√2, \|2⟩} per cavity; joint Fock \|j,k⟩, j,k ∈ {0,2,4} = **9 joint pairs** | 20 ns non-selective π + **2 µs π pulse with 9 frequency components, each selective on one joint Fock state** | coherent encoding: F_CZ^ED = 0.859, F_ED = 0.954; binomial: F_CZ^ED = 0.816, F_ED = 0.922 → intrinsic F_CZ = 0.894; logical Bell 0.861 | M |
| Gao et al., Nature 566, 509 (2019), arXiv:1806.07401 | Exponential-SWAP (√SWAP at θ = π/4) via transmon-controlled beamsplitter | two cavities, separate ancillas plus a control transmon | encoding-agnostic (Fock, coherent, binomial) | not found | process F ≈ 0.88, 0.82, 0.82 at three θ (identity / SPAM baseline ≈ 0.85) | M |
| Chapman et al., PRX Quantum 4, 020355 (2023), arXiv:2212.11929 | SNAIL three-wave-mixing beamsplitter; hybrid controlled-SWAP for g_bs ≈ χ | modes more than an octave apart | bosonic qubits | g_bs approaching χ; >10³ beamsplitter operations per coherence time | Bell via swap test 95.5 ± 0.2% (measurement-corrected); on/off ratio >2×10³, up to 10⁵ | M |
| Lu et al., Nat. Commun. 14, 5767 (2023), arXiv:2303.00959 | Parametric beamsplitter with a parity-protected DC-SQUID converter | g_bs/2π > 5 MHz max; 2 MHz → t_SWAP = 125 ns | dual-rail subspace | "~100 ns swaps" | average gate F 99.92% (99.98% with loss detection); effective 99.941 ± 0.001% → 99.985%; heating <4×10⁻⁵ per swap | M |
| Teoh / Chou et al., arXiv:2406.14621 (npj QI 2024) | Joint-photon-number-selective erasure check; CPHASE(θ) via "joint-SNAP" | \|g_bs\|/2π up to 2.05 MHz, \|χ\|/2π = 1.07 MHz; cavity T1 347 / 109 µs | dual-rail (N ≤ 1, some N = 2) | erasure check 1.820 µs square pulse; CPHASE simulated 3.194 µs (chopped Gaussian) or 1.994 µs (shaped square) | check: Pauli error 0.31%, missed erasure 9×10⁻⁴; CPHASE fidelity not reported (Ramsey only) | M (check), P/partial (CPHASE) |
| Tsunoda et al., PRX Quantum 4, 020354 (2023), arXiv:2212.11196 | Error-detectable ZZ_L(θ) and eSWAP(θ) from a beamsplitter plus an ancilla dispersively coupled to one mode, g–f rotations, χ-matching | — | binomial, 4-leg cat, dual-rail | not found | claims error-detected infidelity at the "0.01% level" with current hardware | P |
| Kim, Roy et al. (SQMS), arXiv:2506.03286 | Two-mode SRF (two-cell TESLA) cavity, one transmon; virtual-Raman beamsplitter (VRBS) | χ_a/2π = −71 kHz, χ_b/2π = −96 kHz; self-Kerr −2 Hz / −19 Hz; cavity T1 20.6 / 15.6 ms; transmon T1 147 µs, T2R 47 µs, T2E 206 µs | Fock up to \|20⟩; CSUM₁₀ synthesis | VRBS duration not found in the extracted text | VRBS 99.686 ± 0.004% coherence-limited, 99.810% erasure-post-selected; CSUM₁₀ synthesis 64–96% for 10–30 blocks | M (VRBS), numerical (CSUM) |
| Copetudo et al. (Y. Gao group), arXiv:2603.15587 (Mar 2026) | Direct CZ via Raman-assisted cross-Kerr; coupler not excited | χ_a, χ_b/2π = 0.8 / 0.5 MHz at the operating point (the main text also cites ~2.8 / 3.0 MHz, not reconciled); g_ab/2π ≈ 90 kHz (tunable 10–300 kHz); residual K_ab/2π ≈ 0.3 kHz; on/off ≳ 250 | 0/1 and 0/2 Fock subspaces | 0/1 CZ 5.244 µs; controlled-S ~2.6 µs; controlled-T ~1.3 µs; 0/2 CZ 1.94 µs | 0/1: 3.2–4.3% infidelity per gate; 0/2: 3.8% (1.9% / 0.9% parity-post-selected); abstract: "<5%" | M |
| Eigen-SNAP, arXiv:2503.09292; Phys. Rev. Research 8, 013252 (2026) | SNAP on the in-phase eigenmode of two degenerate cavities coupled through a transmon; demo √SWAP | — | two logical bosonic qubits | not extracted | not extracted | P |

### Cited Findings
- Rosenblum CNOT: about 190 ns total, process fidelity 89 ± 2%, Bell 90 ± 2%, input-state fidelity 92 ± 2%; about 1% loss per repeated gate against a ~0.5% ancilla-decoherence limit — [arXiv:1709.05425](https://arxiv.org/abs/1709.05425); [Nat. Commun.](https://www.nature.com/articles/s41467-018-03059-5)
- Xu 2020 binomial CZ: "the second one has a duration of 2 µs and involves nine frequency components, each selective on one of the following nine joint Fock states |j,k⟩ (j,k = 0,2,4)". F_CZ^ED = 0.816, F_ED = 0.922, so intrinsic F_CZ = 0.894. The coherent-encoding CZ has 0.859 / 0.954. The paper says off-resonant driving "produce[s] a small dynamical phase when the cavities are in other joint photon-number states", which is why the gate uses one 20 ns non-selective pulse plus one selective pulse. It also explicitly proposes "a two-cavity selective number-dependent arbitrary phase gate", i.e. a two-cavity SNAP — [arXiv:1810.04690](https://arxiv.org/pdf/1810.04690)
- Xu 2020 device: the shared transmon Q3 sits between coaxial cavities S1 and S2, each of which also has its own ancilla. The parameter table extracted poorly; it suggests χ(Q3) of about 0.524 and 1.494 MHz to the two cavities, but this needs checking against the PDF — [arXiv:1810.04690](https://arxiv.org/pdf/1810.04690)
- Gao 2019 eSWAP: process fidelities 0.88 / 0.82 / 0.82 at three angles, with a SPAM-only identity of about 0.85 — [arXiv:1806.07401](https://arxiv.org/abs/1806.07401); [Nature](https://www.nature.com/articles/s41586-019-0970-4)
- Chapman 2023: on/off ratio always above 2×10³ and up to 10⁵; Bell fidelity 95.5 ± 0.2%; hybrid controlled-SWAP in the regime g_bs ≈ χ — [arXiv:2212.11929](https://arxiv.org/abs/2212.11929); [PRX Quantum](https://link.aps.org/doi/10.1103/PRXQuantum.4.020355)
- Lu 2023: average beamsplitter fidelity 99.92%, 99.98% with loss detection; ~100 ns swaps; g_bs/2π > 5 MHz; heating below 4×10⁻⁵ per swap — [arXiv:2303.00959](https://arxiv.org/abs/2303.00959)
- Tsunoda 2023: error-detectable ZZ_L(θ) and eSWAP(θ) need a beamsplitter plus an ancilla coupled to one mode; claimed "0.01% level" error-detected infidelity — [OSTI](https://www.osti.gov/pages/biblio/2425538-error-detectable-bosonic-entangling-gates-noisy-ancilla). A 2026 follow-up builds ED entangling gates with only a single dispersively coupled ancilla — [arXiv:2601.21838](https://arxiv.org/html/2601.21838v1)
- SQMS two-mode SRF: χ = −71 / −96 kHz; cavity T1 20.6 / 15.6 ms; pure dephasing above 40 ms; transmon T1 147.4 µs, T2R 47.3 µs; VRBS fidelity 99.686% (99.810% post-selected); CSUM₁₀ synthesis reaches 96% with 30 blocks; Fock states up to |20⟩ — [arXiv:2506.03286v4](https://arxiv.org/html/2506.03286v4)
- Copetudo 2026: CZ 5.244 µs in the 0/1 subspace and 1.94 µs in 0/2; g_ab/2π ≈ 90 kHz; error below 5% per gate; the gate gets faster when the control cavity holds more photons ("bosonic enhancement"); the condition g_ab·T = π/(NM) makes it compatible with rotation-symmetric codes — [arXiv:2603.15587](https://arxiv.org/html/2603.15587v3)

### Inferences
- The ancilla-mediated gates (Rosenblum, Xu) are limited by transmon decoherence during the selective pulse and by SPAM. Parametric beamsplitters avoid exciting the transmon and are about 100× better in error, but they are Gaussian (number-conserving) and cannot by themselves impose an arbitrary θ_{a,b}.

### Gaps
- Not fetched or verified in this pass:
  - Wang et al. 2016 (Science 352, 1087): cat in two boxes, χ values.
  - Gao et al. PRX 8, 021073 (2018): programmable interference.
  - Chakram et al. multimode SRF (2021/2022).
  - Teoh et al. 2023 dual-rail (PNAS).
  - Gate durations for Gao 2019 eSWAP, Tsunoda, and the SQMS VRBS.

## Q2. Explicit "two-mode SNAP" / "joint SNAP" proposals and demonstrations

### Takeaway
Three sources explicitly describe a two-cavity SNAP:
- **Xu 2020:** proposed it, and demonstrated a 9-pair special case (CZ).
- **Teoh/Chou 2024 (arXiv:2406.14621):** "joint-SNAP", selective on the *total* photon number N = a + b in a beamsplitter-dressed frame.
- **Eigen-SNAP (2025/2026):** SNAP on the symmetric eigenmode of two degenerate cavities.

None of them demonstrates a general joint SNAP over a large (a,b) grid. The Yale joint-SNAP authors say it is "most useful for applying a phase conditioned on N = 0 total photons."

### Cited Findings
- **Joint-SNAP (arXiv:2406.14621):** a strong beamsplitter during the SNAP makes the transmon π pulses selective on the joint photon number, which allows "an arbitrary phase to each joint-photon-number component". It is used for a tunable CPHASE(θ) on dual-rail qubits — [arXiv:2406.14621](https://arxiv.org/html/2406.14621v1); [npj QI](https://www.nature.com/articles/s41534-024-00944-4)
  - Spectrum: in this regime the transitions sit at ω = Nχ/2 + δm·Ω, with Ω = √(g_bs² + (χ/2)²).
  - Line counts: at symmetric detuning there are 2N+1 unique lines; off the symmetric point there are (N+1)² unique frequencies.
  - Higher N: for N_max > 1 the required |g_bs/χ| grows. Within the N = 2 manifold, unequal matrix elements cause coherent errors that are suppressed only as (χ/g_bs)².
  - Experimental CPHASE: used |g_bs/χ| ≈ 1.6, near the device's maximum drive.
  - Ideal square selective pulse: T_p = 2π√3/|χ|, or generally T_p ≈ 2π√(4n²−1)/|χ|, so T_p ∝ 1/|χ|.
  - Same source as above — [arXiv:2406.14621](https://arxiv.org/html/2406.14621v1)
- **Eigen-SNAP:** "selective number-dependent phase gate operating on the in-phase eigenmodes of the two cavities", in the dispersive limit of degenerate cavities; demonstrated (in simulation) as √SWAP on two logical bosonic qubits — [arXiv:2503.09292](https://arxiv.org/html/2503.09292); [PRResearch 8, 013252](https://journals.aps.org/prresearch/abstract/10.1103/2ks4-p82h)
- **Xu 2020 "two-cavity SNAP" statement:** "the geometric dynamics can be used to realize a two-cavity selective number-dependent arbitrary phase gate… The method can also be directly generalized to realize geometric gates among three or more… qubits by properly setting the driving pulse" — [arXiv:1810.04690](https://arxiv.org/pdf/1810.04690)
- **Related user-group work:** the 2T-quoctit encodes a d = 4 qudit in a two-mode coherent-state constellation (Kürkçüoglu, Lamm, Ogunkoya, Pierattelli). Its abstract gives no gate times — [arXiv:2509.21941](https://arxiv.org/abs/2509.21941)

### Inferences
- The Yale joint-SNAP resolves total N, not the pair (a,b). It cannot assign independent phases to (a,b) pairs with the same a+b, because the beamsplitter mixes them. It is therefore not the S of interest, which needs a non-degenerate χ_a·a + χ_b·b spectrum and no beamsplitter.
- The Xu-type scheme is the direct template for S: one transmon, two dispersive shifts, and a multi-tone selective π pulse (or 2π pulse / two π pulses for SNAP). Its demonstrated scale is 9 pairs.

### Gaps
- No experimental joint SNAP over many (a,b) pairs (for example 27×4 = 108) was found.
- No published scaling study of joint-SNAP time versus number of pairs was found.

## Q3. Scaling of a joint SNAP with number of pairs and spectral crowding; limiting factors

### Takeaway
No source gives an explicit scaling law for a general two-mode SNAP. The single-source rule T_p ∝ 1/|χ_eff| from arXiv:2406.14621, combined with the Xu 9-tone 2 µs pulse, suggests the gate time is set by the minimum spacing δ_min among the 108 lines of χ_a·a + χ_b·b (plus any nonlinear χ′ corrections). It is not set by the number of lines itself, because multi-tone pulses address all lines in parallel.

### Cited Findings
- **Selective-pulse duration scales as 1/|χ|.** For a notch at the neighbouring line, T_p ≈ 2π√(4n²−1)/|χ| — [arXiv:2406.14621](https://arxiv.org/html/2406.14621v1)
- **Many joint tones in one pulse is demonstrated.** Xu 2020 used nine simultaneous frequency components in one 2 µs pulse. It noted off-resonant driving of other joint Fock states as the dominant coherent error ("small dynamical phase") — [arXiv:1810.04690](https://arxiv.org/pdf/1810.04690)
- **SRF platform χ values are small.** The SQMS platform has χ_a, χ_b/2π = −71 and −96 kHz, with transmon T2R = 47 µs and T2E = 206 µs — [arXiv:2506.03286v4](https://arxiv.org/html/2506.03286v4)
- **Line counting.** With a beamsplitter (off the symmetric point), total-N manifolds give (N+1)² distinct lines. These shift with g_bs, and coherent errors grow with N — [arXiv:2406.14621](https://arxiv.org/html/2406.14621v1)
- **Transmon limits the selective gates.** In the shared-transmon gates, transmon decoherence during the selective pulse is the limiting factor, e.g. Rosenblum's ~0.5% per gate ancilla limit — [arXiv:1709.05425](https://arxiv.org/abs/1709.05425)
- **Error-detectable alternative.** Tsunoda's construction uses g–f rotations and χ-matching to detect ancilla errors — [OSTI](https://www.osti.gov/pages/biblio/2425538-error-detectable-bosonic-entangling-gates-noisy-ancilla)

### Inferences (my own estimates, not from sources)
- **Non-degenerate spectrum for 27×4.** For a ∈ [0,26] and b ∈ [0,3], all 108 values of χ_a·a + χ_b·b are distinct with uniform spacing if χ_a = 4χ_b (mixed radix: line index 4a+b). Equally, χ_b = 27χ_a works, with b as the coarse digit. Then δ_min = min(χ_a, χ_b) and the whole spectrum spans about 108·δ_min.
  - Any other ratio either creates coincidences or makes δ_min smaller.
  - Real χ ratios are fixed by the device, so they would need engineering.
  - With equal-ish χ, as in SQMS (71 vs 96 kHz, ratio ≈ 1.35), some (a,b) lines come close: for example 4χ_a ≈ 3χ_b (284 vs 288 kHz), a 4 kHz gap. Such near-collisions would force the pulse length towards ~2π/(4 kHz), about 250 µs, far beyond the transmon T2.
- **Gate-time estimate.** If T_sel ≈ c·2π/δ_min with c ≈ 1–2 (the Xu and Yale pulses are 2/χ to 3/χ), then δ_min = 71 kHz gives about 14–28 µs per selective π. A SNAP (two π pulses, or one 2π pulse) takes about 1–2× that.
  - This is a sizeable fraction of the SQMS transmon T2R of 47 µs, so expect percent-level error.
  - With χ of about 1 MHz (Xu, Yale) it is about 1–3 µs.
- **Total spectral span.** The span (108·δ_min) does not directly set gate time. It does matter in other ways:
  - **Nonlinear χ′ (second-order dispersive) terms:** these shift the high-a lines and break the uniform grid, so they must be calibrated.
  - **Drive bandwidth and power:** a 108-tone pulse has a peak power about 108× that of a single tone, which raises Stark-shift and transmon-heating concerns.
  - Neither effect was quantified in any source found.
- **Cross-Kerr between cavities.** A direct (Raman-assisted) cross-Kerr gate (Copetudo 2026) natively imposes phases of the form e^{iφ·ab}. These are bilinear, so a general θ_{a,b} still needs SNAP-type control.

### Gaps
- No paper found that analyses joint-SNAP time versus the number of resolved pairs or versus χ_a/χ_b commensurability.
- No measured fidelity for any joint-SNAP beyond the 9-pair Xu CZ (intrinsic 0.894).
- Did not verify:
  - the Chakram multimode-SRF "random access" χ values;
  - whether the SQMS paper reports two-mode photon-number-resolved spectroscopy (the extracted text says single-mode only).

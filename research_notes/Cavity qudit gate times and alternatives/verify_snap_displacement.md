# Full-text verification: single-cavity SNAP / displacement / SRF hardware / depth theory

Method: every arXiv PDF was downloaded and text-extracted (pdftotext). Figure-only values were read from rendered pages and are marked "(fig.)". Journal refs come from the arXiv abs pages, Crossref and OSTI. Key: VERIFIED / CORRECTED / NOT FOUND (= not in full text) / ADD (missing from report). "Report" means `reports/Cavity qudit gate times and alternatives.md`; "notes" means `snap_displacement_hardware.md`.

## Cross-cutting corrections (highest priority)
- **CORRECTED: "measured SNAP 0.5–4 µs".** Kudra's 4 µs "standard SNAP" was never run; it is a simulated reference length (App. G, Fig. 5/A2). The measured SNAP durations are:
  - 0.5 µs (Kudra, optimized)
  - 1 µs (Heeres)
  - Landgraf, at 2.06 µs = 2π/χ: χT = 2π (opt.), 3.25π and 5.25π (Fig. 2d), and 5.58π→4.44π (Fig. 2h)
  - Landgraf's largest value, 5.58π/χ, is ≈ 5.7 µs (our arithmetic)
  - So the measured range is **~0.5–5.7 µs**.
- **CORRECTED: "SNAP ≈ 1.5–12 × 2π/χ".** Measured ratios are **~1.0 (Landgraf χT=2π) to ~8.3 (Heeres)**. The 12.6× figure is Kudra's simulated 4 µs reference. You et al. say a "typical SNAP duration of nearly ten times" 2π/χ0. The SRF inference then becomes ~1–8 × (10.4–14.1 µs) ≈ **10–120 µs** (report: 15–140 µs).
- **CORRECTED: "Optimized pulses reach 1.25–1.5 × 2π/χ (Landgraf, Kudra, both measured)".**
  - Landgraf's 3π/χ (own scheme) and 2.5π/χ (GRAPE) come from a simulated coherent-error comparison (App. K, SFIG 3). The main-text table gives the optimization limit as 2.7π averaged.
  - Landgraf measured 95% at χT = 2π, i.e. **1.0 × 2π/χ**.
  - Kudra's measured 0.5 µs is 1.57 × 2π/χ.
- **CORRECTED: platform materials.**
  - Chakram 2021 is a seamless **5N5 aluminum** flute cavity, not Nb ("using aluminum ranging in purity from 5N...").
  - Milul 2023 is a **high-purity niobium** (e-beam-welded, half-elliptical) cavity, not Al: "The cavity is made of two high-purity niobium parts".
- **CORRECTED: per-layer loss from Kudra.**
  - The sequence 0.99→0.96→0.95→0.92 is |Ψ1..Ψ4⟩ after **D, S, D, S** (Table I), i.e. 2 layers, not 4.
  - Each SNAP costs ~3%; each D costs ~1%.
  - That gives **~3–4% per S+D layer** in that snapshot. Final Table I states imply ~0.5–4.5% per layer.
  - The report says "1–3% per layer".
- **CORRECTED: OSTI 2569511 is the same work as You et al.** It has the same title and authors and is published as **Phys. Rev. Applied 24, 034072 (2025)**, DOI 10.1103/smcc-t465. The notes said "PRA"; the report says "could not confirm".
- **ADD: QOC Floquet SNAP at 1.5 µs (simulated).** It is a much faster SRF data point than the 10 µs Floquet SNAP. At 2000–2500 layers it would give ~3–4 ms per site-step (our arithmetic).

## Heeres et al. 2015 — arXiv:1503.01496, PRL 115, 137002 (VERIFIED jref)
- VERIFIED SNAP 1 µs: "exactly cancels the phases acquired in the 1 µs duration of the operation".
- VERIFIED σ = 125 ns: "superposed sideband-modulated Gaussians with σ = 125 ns"; spectral width ≈1.25 MHz.
- VERIFIED 11 levels: "drives the first 11 photon-number resolved peaks simultaneously".
- VERIFIED χ/2π = −8281.3 ± 1 kHz (Fig. 2 caption, Table S1); spectroscopy gives −8273 ± 25 kHz.
- VERIFIED Kerr K/2π = −107.9 ± 0.5 kHz; K′/2π = 3.4 kHz.
- VERIFIED T1q = 21 µs, T2q (Ramsey) = 30 µs, T1c ~50 µs (fit 47.9 µs, Fig. S4).
- VERIFIED ~0.96 per Kerr step: "limited due to qubit relaxation and dephasing to about 0.96".
  - Nuance: 0.96 is the estimate Fg ≈ e^{−Tg/2T1q}e^{−Tg/2T2q}, assuming the qubit is excited ~50% of the time (supplement).
  - Measured: Fig. 3 gives F = 0.97 to a coherent state after one 1 µs step. Fig. S5 fits F = 0.98 − 0.039·t over 1–14 steps, i.e. **~3.9% measured loss per SNAP step** (state overlap).
- VERIFIED Fock |1⟩: "should give a fidelity F = 0.98, whereas we find F = 0.90". This is D(β2)S D(β1) with β1 = 1.14, β2 = −0.58, a density-matrix reconstruction (state fidelity).
- VERIFIED depth: "state preparation ... O(nmax) operations, and arbitrary unitaries in O(n²max)".
- VERIFIED platform: high-purity aluminium cavity.
- NOT FOUND: displacement pulse length (main text and supplement).

## Kudra et al. 2022 — arXiv:2111.07965, PRX Quantum 3, 030301 (VERIFIED)
- VERIFIED "reduce the duration of the SNAP gates by about 8 times, from 4 µs down to 500 ns".
  - CORRECTED context: the 4 µs standard SNAP is a **simulated** comparison (Fig. 5: "Simulated fidelities for optimized and 'standard' SNAP"). App. G chose 4000 ns so that its coherent infidelity (0.015) matches the decoherence error over 500 ns. No 4 µs SNAP was measured.
- VERIFIED displacement: "sine-squared envelope, and a total duration of 50 ns".
- VERIFIED χqc/2π = 3.14 MHz, Kc/2π = 6 kHz, χ′ = 25 kHz, T1q = 35±14 µs, T2q = 27±8 µs, T1c = 248 µs (Table A1).
- VERIFIED Table I, experiment/theory, with (ND,NS) and m:
  - Fock|2⟩: 0.99/0.97, (3,2), m = 6
  - binomial: 0.94/0.97, (3,2), m = 7
  - cat α=2: 0.96/0.97, (3,2), m = 10
  - GKP: 0.94/0.93, (4,3), m = 17
  - cubic: 0.87/0.92, (3,3), m = 10
  - These are state fidelities from neural-net density-matrix reconstruction; the cubic-phase value uses a 10-level cutoff.
- VERIFIED "SNAP gates, being 10 times longer than the displacement gates, are responsible for most of the infidelity".
- CORRECTED intermediate states: 0.99/0.96/0.95/0.92 are after D/S/D/S (theory 0.99/0.98/0.98/0.97). See cross-cutting.
- VERIFIED "up to m = 17": m is the highest Fock state given a nonzero SNAP phase.
- VERIFIED App. H (simulation):
  - One SNAP: |1⟩→|10⟩ goes 0.98→0.63.
  - Two SNAPs with loss: |1⟩ 0.95, |10⟩ 0.88.
  - The SNAPs address up to Fock 21.
- VERIFIED App. G (lossless simulation): the optimized SNAP has "four orders of magnitude smaller coherent error".
- ADD: the 8× shortening "results in a fivefold decrease in infidelity". Optimized SNAPs are 5× less sensitive to χ and 7× less sensitive to qubit frequency.
- ADD: platform is a high-purity Al stub cavity at Chalmers.

## Landgraf et al. 2024 — arXiv:2310.10498, PRL 133, 260802 (VERIFIED via Crossref)
- VERIFIED χ = 2π × 486.1(3) kHz (Table II).
- CORRECTED/ADD: there are two different Kerr-type numbers. Table II gives K = 2π × 699(6) Hz, and a separate row gives 2π × 0.97(7) kHz for χ′. The notes are fine.
- VERIFIED qubit T1 = 110(1) µs, T2E = 105(4) µs, cavity T1 = 1.00(2) ms.
  - ADD: T2 Ramsey = 48(2) µs.
- VERIFIED "errors can be completely suppressed, provided that the pulse times exceed a specific limit".
- VERIFIED 3π/χ vs 2.5π/χ: "GRAPE is able to reach slightly lower gate times (T ≈ 2.5π/χ) compared to our optimisation scheme (T ≈ 3π/χ)" (App. K). This is a simulated coherent-error study for one target. The main-text table gives the optimization limit as 2.7π (mean-squared overlap error 0.026 vs 0.095 for unoptimized at 6.5π, theory).
- VERIFIED 95(1)% vs 82(1)%: Fig. 2(k) Wigner tomography, at χT = 2π, for target (0, 3π/2, π, 0, π, 0). These are state fidelities after the SNAP. T = 2.06 µs (our arithmetic) plus a 48 ns unselective π pulse (App. I).
- ADD measured excited-state deviations:
  - (0,π,0): ΔP 0.046→0.035 with χT 5.25π→3.25π, i.e. 5.4→3.3 µs (our arithmetic).
  - Complex target: ΔP 0.076→0.035 with χT 5.58π→4.44π.
- ADD: the phase-error upper bound is 0.24 rad; it is "insufficient to resolve the improvement predicted".
- VERIFIED 36 parameters vs GRAPE's thousands.
- ADD: Landgraf has no gate/process fidelity, only state fidelity and population deviations.

## Reinhold et al. 2020 — arXiv:1907.12327, Nat. Phys. (DOI 10.1038/s41567-020-0931-8; volume/page not checked)
- VERIFIED IRB: "measured gate error probability for SNC ... is 4.6% ± 0.1%" and "error-corrected gate has an error probability of 2.4% ± 0.1%". Predicted 2.1%; ancilla relaxation ~2.5%.
- VERIFIED gate: S(θ) = e^{iθZL} on the "kitten" code |0L⟩ = (|0⟩+|4⟩)/√2, |1L⟩ = |2⟩, via a Raman g–f SNAP. The S_C value includes the error-transparency drive, ancilla measurement, reset and conditional repetition.
- VERIFIED χe/2π = −0.9 MHz, χf/2π = −1.2 MHz, K/2π = −2.2 kHz, T1c = 1.0 ms, T1ge = 50 µs, T1ef = 47 µs (Table SI).
  - ADD: Tφge > 200 µs, Tφgf > 40 µs; no T2 number is given.
- NOT FOUND: SNAP duration. The text says only that the pulse is made "long, and therefore spectrally narrow".

## Eickbusch et al. 2022 — arXiv:2111.06414, Nat. Phys. (DOI 10.1038/s41567-022-01776-9)
- VERIFIED χ/2π = 33 kHz (main text) and 32.8 kHz (SI table).
- VERIFIED T1,c = 436 µs, T1,q ≈ 50 µs, T2R ≈ 30 µs.
  - ADD: T2E = 65 µs; T̃1,q ≈ 30 µs at n̄ = 900.
- VERIFIED "tq = 24 ns and tD = 44 ns" (σ = 6 ns and 11 ns, 4σ Gaussians).
- **CORRECTED Fock |2⟩ = 92%** (the notes said "94(?)"; the report omitted it). Table I gives Fexp/Fsim:
  - |1⟩ 98/99
  - |2⟩ 92/97
  - |3⟩ 88/97
  - |4⟩ 87/97
  - |5⟩ 82/94
  - binomial 92/89/91
  - GKP 85/83/80
  - These are state fidelities, MLE from the characteristic function.
- VERIFIED "single-photon state preparation ... about 30 times faster than 2π/χ" and "binomial ... 3.27 us - about 9 times faster than 2π/χ".
- ADD depth vs photon number (simulation): "10 or fewer ECD gates needed to reach ... F > 0.99 for the first seven Fock states". GKP S/T gates reach F ≈ 0.99 at N = 4/3.
- ADD: the max conditional-displacement rate is g_eff/2π ≈ 1 MHz (α0 = 30, ~900 photons during gates).

## Milul et al. 2023 — arXiv:2302.06442, PRX Quantum 4, 030336 (VERIFIED)
- VERIFIED T1c = 25.6 ± 0.2 ms, T2c = 34 ± 1 ms, χ/2π = 42 kHz.
- VERIFIED sideband: "tp = π/Ω = 1.05 µs". It is a g–f sideband against T2gf = 45 µs, T1f = 50 µs.
- VERIFIED "state preparation fidelities of ∼98%".
- VERIFIED T1q = 110 µs, T2E = 80 µs.
  - ADD: Ramsey T2q = 16 µs.
- CORRECTED platform: high-purity **Nb**, not Al. See cross-cutting.

## Kim, Roy et al. 2025 (SQMS) — arXiv:2506.03286 (FERMILAB-PUB-25-0379-SQMS; no journal ref)
- VERIFIED cavity T1 20.6±0.4 / 15.6±0.2 ms and T2 21.1 / 20.5 ms.
  - ADD: pure dephasing ~43 / 60 ms.
- VERIFIED χ/2π = −71 / −96 kHz (Alice/Bob). 2π/|χ| = 14.1 / 10.4 µs (our arithmetic).
- VERIFIED transmon T1 = 147.4 µs, T2R = 47.3 µs, T2E = 205.8 µs.
  - ADD: |f⟩ lifetime 80.1 µs; g+f coherence 45 µs.
- VERIFIED SNAP statement: "the standard SNAP gate duration should be sufficiently longer than 2π/|χe|". The wording is "sufficiently longer", not "≫". No SNAP is run and no SNAP duration is given.
- VERIFIED Fock N = 20, >95%. The precise values are 95.3 ± 1.9% (Alice) and **94.6 ± 1.1% (Bob)**, with SFP feed-forward plus parity-filter post-selection.
  - ADD: without post-selection the |20⟩ population is ~0.51 (plain sideband ladder) and ~0.83 (SFP).
- VERIFIED VRBS 99.686 ± 0.004%. **Nuance:** this is a "coherence-limited" fidelity, F ≈ 1 − πκ_BS/(4g_BS), from fitting the oscillation; it is not tomography or RB.
  - Erasure post-selected: 99.810 ± 0.003%.
  - Swap fidelity: 99.6% → 99.8% with heating checks. Abstract: "approaching 99.9%".
- ADD (fig., Fig. 3b,d): g_BS/2π ≈ 10–15 kHz at the operating point. One SWAP takes ~15–18 µs (~15 swaps in ~0.25 ms). This fills the report's "not found" duration as a figure read, inferred.
- VERIFIED sideband drive strengths: "gsb^a/2π = 269.5 ± 0.5 kHz, gsb^b/2π = 301.8 ± 0.5 kHz" (detuned |f0⟩↔|g1⟩ in VRBS).
  - NOT FOUND: numeric sideband π-pulse durations (Fig. S2 plots only).
  - The text says transmon π pulses are "approximately twenty times faster than sideband operations".
  - The sideband transition time decreases ∼1/√N (SI).
  - 3-state readout takes 1.7 µs (>98%).
- VERIFIED CSUM10: "Nblock = [10, 16, 26, 30] ... FCSUM10 = {64%, 79%, 93%, 96%}" (Methods 6.10). **Nuance:** this is a numerical *synthesis* fidelity from optimizing the SU(10) angles, with ideal VRBS and ideal arbitrary single-qudit rotations Rd assumed. No noise is included and nothing is measured.
  - ADD: VRBS entangling power ep = 0.891 vs CSUM10's 0.743.
- VERIFIED qudit dimension: Fock states up to |20⟩ (21 levels).

## You et al. 2025 (Floquet SNAP) — arXiv:2506.03034 = **Phys. Rev. Applied 24, 034072 (2025)**, DOI 10.1103/smcc-t465 = OSTI 2569511 (same title and authors; VERIFIED)
- VERIFIED: all results are simulations. χ0/2π = 0.14 MHz → χd/2π = 1.4 MHz ("approximately ten times larger").
- VERIFIED 10 µs: "fidelity for the 10-µs Floquet SNAP gate is 99.8% ... standard SNAP ... 84.3%".
  - This is a closed-system **gate** fidelity, |Tr(U†U)|²/Nc², with Nc = 5, for the single target diag(e^{iπ},1,1,1,1,1).
  - tg = 10 µs ≈ 1.5 × 2π/χ0.
- VERIFIED QOC Floquet SNAP at 1500 ns: "about five times shorter than" 2π/χ0 and "only twice as long as" 2π/χd.
- VERIFIED Fock |1⟩ state preparation with 72 ns displacements:
  - Closed system: 99.98%. Open system: **99.56%**.
  - Both fidelities are relative to |1⟩approx, which itself has 98.1% fidelity to |1⟩. So the fidelity to the true |1⟩ is lower.
  - App. E: the open-system *gate* infidelity of the 1.5 µs SNAP is close to the state infidelity and depends weakly on Nc.
- ADD: QOC Floquet reaches >99% gate fidelity below 2π/χd, and >99.999% at "three times faster than 2π/χ0" (≈2.4 µs, our arithmetic; closed system).
- VERIFIED noise assumptions: ancilla T1 = 300 µs, Tφ = 500 µs, 50 mK, cavity T1 = 30 ms; displacement td = 72 ns; 10 ns ramps.
- VERIFIED speed claim: the abstract says "orders of magnitude faster than the standard implementation", which is the same text the report attributes to OSTI.

## Chakram et al. 2021 — arXiv:2010.16382, PRL 127, 107701 (VERIFIED)
- CORRECTED platform: seamless **5N5 Al** flute cavity, 9 modes. The report says Nb. The text mentions Nb only as a future route ("by leveraging current niobium accelerator cavity technology").
- ADD χ (fig., Fig. 4a): χ/2π ≈ −2.4 MHz (mode 1) to −0.55 MHz (mode 9). Chakram 2022 gives the exact values, −2.39 to −0.55 MHz.
- VERIFIED "single photon lifetimes of 2 ms": T1 ~2 ms (fig. ~1.8–2.1 ms), T2 2–3 ms. Transmon "T1q ∼ 80 − 100 µs".
- VERIFIED "minimum transmon-induced infidelty scaling as 1/(χTq)" and "expected additional infidelity of 0.1 % for the sideband and SNAP gates" (1–2% for blockade gates).
- ADD: the GRAPE "SNAP-protocol" pulse for Fock |1⟩ is ~2 µs long (fig., Fig. 3c). The |f0⟩–|g1⟩ sideband SWAP takes "0.5 − 1 µs".
- VERIFIED: no SNAP fidelity number appears anywhere in the text.

## Chakram et al. 2022 (Multimode photon blockade) — arXiv:2010.15292, Nat. Phys. (DOI 10.1038/s41567-022-01630-y)
- ADD:
  - χm/2π from −2.39 to −0.55 MHz (9 modes).
  - T1q, T2q = 86 ± 6, 58 ± 4 µs.
  - Cavity T1 ~2 ms.
  - Platform: 5N5 Al.
- ADD: blockade Fock |1⟩ F = 0.967 ± 0.024 at τ = 25 µs.
- ADD: GRAPE qutrit control (25 µs pulses) gives |1⟩ 0.953 and |2⟩ 0.965.
- ADD: W states of 2 and 3 modes have F = 0.918 and 0.864.
- ADD: blockade infidelity is "∼ 1/(χTq), which is comparable to that of SNAP gates".
- VERIFIED: no SNAP gate fidelity or duration is reported. SNAP is mentioned only as a prior method.

## Krastanov et al. 2015 — arXiv:1502.08015, PRA 92, 040303(R) (VERIFIED)
- VERIFIED state preparation is O(n): "the number of gates scaling linearly with the highest excitation number".
- VERIFIED Fock |n⟩ needs O(√n) SNAPs with the specialized scheme, which wins for n ≳ 8.
- VERIFIED unitaries: "n(n − 1)/2 SO(2) rotations (each containing 3 displacements and 2 SNAP gates)" plus n more SNAPs, ≈ n² SNAPs.
- ADD: Fig. 3 includes **Fourier and permutation targets**, with F > 0.99 after stepwise optimization and > 0.999 after global optimization (simulation). This is directly relevant to the paper's pieces.

## Fösel et al. 2020 — arXiv:2004.14256 (no journal ref found)
- VERIFIED "for N = 10, this means that 100 SNAP gates would be required. With 3 . . . 5 µs per SNAP gate ... 300 . . . 500 µs".
- VERIFIED "mean overlap in the order of 0.999, which can be reached with ca. 10 SNAP gates".
- VERIFIED O(N) is only empirical: "this does not yet mean that our sequences are optimum".
- VERIFIED scaling study: 3 random unitaries for each N = 2–10, even T = 2–12. Fig. 2a goes to T = 40. Noise is ignored.
- ADD: empirical fit F ≈ 1 − exp[−6.49 (T/N)^1.91]. So T ≈ N gives ~0.998. For N = 27 that implies ~27–35 SNAPs for 0.999 (our extrapolation).
- ADD: the best trade-off is T ≈ 8–10 for N = 10 when per-SNAP error is 0.01–1%.
- Note: the report cites Fösel for "exact constructive O(d²)". Fösel only describes Krastanov's N²; cite 1502.08015 as primary.

## Bornman et al. — arXiv:2408.13317, Quantum Sci. Technol. 10, 025062 (2025) (VERIFIED)
- VERIFIED abstract: "contemporary transmons comfortably enable controlling a few tens of Fock levels" (simulation, HOG/XEB).
- VERIFIED: exact unitaries need O(d²) layers and parameter counting suggests O(d). The O(d) ansatz has a barren-plateau problem.
- ADD (important):
  - The benchmarks compile only *state preparation* U|0⟩, with a fixed k = 2 (2 SNAPs, 3 displacements). They are not unitary compilations.
  - The assumed SNAP length is **10√d µs at χ/2π = 1 MHz**, i.e. ~52 µs at d = 27 (our arithmetic).
  - Simulated d ranges up to ~26 (Fig. 5, T1 = 150 µs).
  - States are post-selected to compile with <1% infidelity.
  - The paper speculates that "∼10²-dimensional qudits" are possible at T1 = 100 µs.

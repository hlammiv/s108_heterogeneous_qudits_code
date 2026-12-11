# SNAP and displacement gates in bosonic cQED hardware: measured durations, fidelities, platforms

Method: I read the full texts of Heeres 2015, Krastanov 2015, Fösel 2020, Kudra 2022, Landgraf 2024, Eickbusch 2022, Reinhold 2020, Chakram 2021, Milul 2023, Romanenko 2020 and Kim/Roy 2025 (arXiv PDFs, text-extracted). Bornman 2024, You 2025 (Floquet SNAP) and Chakram 2022 were read from abstract/HTML only. Values marked "(derived)" are my own arithmetic (2π/χ = 1/(χ/2π)) and do not appear in the source.

## Q1. Master table: what hardware has achieved

### Takeaway
SNAP gates measured on hardware so far take 0.5–4 µs and need χ/2π ≈ 0.5–8 MHz. Experiments report state fidelities, not process or RB gate fidelities, except one interleaved-RB number for a logical-qubit SNAP (Reinhold 2020: 4.6% error, or 2.4% with error transparency). Displacements take 44–72 ns. In high-Q SRF cavities (T1 ≈ 2–25 ms), χ/2π is only 33–100 kHz, so 2π/χ ≈ 10–30 µs. Those experiments therefore avoid standard SNAP and use sidebands, ECD or photon blockade instead.

| Work | Platform | χ/2π | Cavity T1 | Transmon T1/T2 | SNAP duration | Displacement | Measured fidelity (type) | Levels addressed |
|---|---|---|---|---|---|---|---|---|
| Heeres 2015 PRL 115,137002 (arXiv:1503.01496) | 3D Al cavity + transmon (Yale) | −8.28 MHz; Kerr K/2π = −107.9 kHz | ~50 µs (fit 47.9 µs) | T1q=21 µs, T2q=30 µs | 1 µs (Gaussians σ=125 ns) | not stated in text found | Kerr-correction step: ~0.96 (state overlap, Wigner reconstruction), ~0.04 infidelity/step; Fock \|1⟩ from D-S-D: F=0.90 measured vs 0.98 simulated (density-matrix reconstruction) | first 11 photon numbers driven |
| Kudra 2022 PRX Quantum 3,030301 (arXiv:2111.07965) | 3D cavity + transmon (Chalmers) | 3.14 MHz; Kc/2π = 6 kHz | 248 µs | 35±14 µs / 27±8 µs | 500 ns (optimized), vs 4 µs standard | 50 ns sin² | State fidelity (Wigner tomography → density matrix): Fock\|2⟩ 0.99, binomial 0.94, cat(α=2) 0.96, GKP 0.94, cubic phase 0.87 | SNAP phases on up to m=6–17 levels |
| Landgraf 2024 (arXiv:2310.10498) | 3D storage cavity + transmon (Yale/MPL) | 486.1 kHz; K/2π=699 Hz | 1.00(2) ms | T1=110 µs; T2E=105 µs | optimized gate needs T≈3π/χ (GRAPE ≈2.5π/χ); experiment at χT=2π ≈ 2.06 µs (derived) | — (unselective π 48 ns) | State fidelity after SNAP (Wigner): 95(1)% optimized vs 82(1)% unoptimized | 3–6 Fock levels |
| Reinhold 2020 Nat. Phys. 16,822 (arXiv:1907.12327) | 3D cavity + transmon, Raman g–f SNAP, error-transparent | χe/2π=−0.9 MHz, χf/2π=−1.2 MHz | 1.0 ms | T1ge=50 µs, T1ef=47 µs | not extracted | — | **Interleaved RB** logical S(π/2): 4.6%±0.1% error (non-corrected), 2.4%±0.1% (error-corrected) | logical subspace (binomial-like, \|0⟩–\|4⟩) |
| Eickbusch 2022 Nat. Phys. 18,1464 (arXiv:2111.06414), ECD, not SNAP | 3D Al cavity + transmon (Yale) | 32.8 kHz | 436 µs | T1≈50 µs, T2R≈30 µs | n/a (ECD) | tD=44 ns; qubit rotation 24 ns | Fock \|1⟩ 98±1%, \|2⟩ 94, \|3⟩ 88, \|4⟩ 87, \|5⟩ 82 (%, state, MLE); \|1⟩ ~30× faster than 2π/χ | up to Fock 5, GKP |
| Kim, Roy et al. 2025 (arXiv:2506.03286), SQMS | 2-cell Nb SRF TESLA-type cavity, 2 modes | −71 kHz, −96 kHz | 20.6 ms, 15.6 ms (T2 21.1/20.5 ms) | T1=147.4 µs, T2R=47.3 µs, T2E=205.8 µs | none (sideband based); paper says standard SNAP needs ≫2π/\|χ\| (≈14/10 µs, derived) | — | Fock up to N=20, F>95% (\|20⟩: 95.3±1.9%, 94.6±1.1% with parity filtering/post-selection); beamsplitter 99.686% | d up to 21 levels |
| Milul 2023 PRX Quantum (arXiv:2302.06442) | Al 3D cavity (Weizmann) | 42 kHz | 25.6±0.2 ms, T2c=34±1 ms | T1q=110 µs, T2E=80 µs | none (sideband g–f, 1.05 µs) | — | single-photon encoding ~98% | qubit {0,1}; cats to 1024 photons |
| Chakram 2021 PRL 127,107701 (arXiv:2010.16382) | Seamless Nb multimode cavity, 9 modes | MHz scale (Fig. 4, not extracted) | ~2 ms (T2 2–3 ms) | T1 ~80–100 µs | GRAPE SNAP-style pulses; no SNAP fidelity number in text | — | no SNAP gate fidelity reported; Q-limited extra infidelity 0.1% for sideband/SNAP | Fock \|1⟩ demos |

### Cited Findings
- Heeres 2015: SNAP "takes 1 µs"; the pulse is "superposed sideband-modulated Gaussians with σ = 125 ns ... drives the first 11 photon-number" states. "The fidelity of a single correction step is limited due to qubit relaxation and dephasing to about 0.96." The qubit is excited for ~50% of Tg=1 µs, so Fg ≈ e^{−Tg/2T1q} e^{−Tg/2T2q} = 0.96 with T1q=21 µs, T2q=30 µs. χ/2π = −8281.3±1 kHz, K/2π = −107.9 kHz, T1c ~50 µs. Fock |1⟩: "Simulations show that the sequence should give a fidelity F = 0.98, whereas we find F = 0.90 after density matrix reconstruction." — [Heeres et al., arXiv:1503.01496](https://arxiv.org/abs/1503.01496)
- Kudra 2022: "optimal control pulses reduce the duration of the SNAP gates by about 8 times, from 4 µs down to 500 ns". "displacement operations ... sine-squared envelope, and a total duration of 50 ns". "SNAP gates, being 10 times longer than the displacement gates, are responsible for most of" the error. Table I, as (ND,NS), m, experiment/theory: Fock|2⟩ (3,2), m=6, 0.99/0.97; binomial (3,2), m=7, 0.94/0.97; cat (3,2), m=10, 0.96/0.97; GKP (4,3), m=17, 0.94/0.93; cubic phase (3,3), m=10, 0.87/0.92. Intermediate binomial-state fidelities fall step by step: 0.99, 0.96, 0.95, 0.92. Parameters: χqc/2π=3.14 MHz, Kc/2π=6 kHz, T1q=35±14 µs, T2q=27±8 µs, T1c=248 µs. Simulation (App. H): one SNAP gives Fock |1⟩…|10⟩ fidelity 0.98→0.63; with two SNAPs and loss included, |1⟩=0.95 and |10⟩=0.88. In a lossless simulation, a 4000 ns standard SNAP has 0.015 coherent infidelity, and the optimized SNAP has "four orders of magnitude smaller coherent error". — [Kudra et al., arXiv:2111.07965](https://arxiv.org/abs/2111.07965)
- Landgraf 2024: coherent errors "can be completely suppressed, provided that the pulse times exceed a specific limit" (the "optimization limit", which depends on the target). Their scheme reaches T≈3π/χ and GRAPE reaches T≈2.5π/χ. One example cuts the needed χT from 5.25π to 3.25π. Measured Wigner fidelity after SNAP: "unoptimised (fidelity: 82(1) %) and optimised (fidelity: 95(1) %)" at χT=2π. Parameters: χ=2π×486.1 kHz, K=2π×699 Hz, qubit T1=110 µs, T2E=105 µs, cavity T1=1.00 ms. The scheme uses 36 optimization parameters vs ≥5000 for GRAPE. — [Landgraf et al., arXiv:2310.10498](https://arxiv.org/abs/2310.10498)
- Reinhold 2020: IRB of the logical S(π/2) SNAP gives "measured gate error probability for SNC ... 4.6% ± 0.1%" (ancilla relaxation ~2.5%). "the error-corrected gate has an error probability of 2.4% ± 0.1%" (2.1% predicted). The paper reports "reduction of the logical gate error by a factor of two". Parameters: χe/2π=−0.9 MHz, χf/2π=−1.2 MHz, K/2π=−2.2 kHz, T1c=1.0 ms. — [Reinhold et al., arXiv:1907.12327](https://arxiv.org/abs/1907.12327)
- Eickbusch 2022 (ECD alternative): uses a 3D Al cavity with "T1,c = 436 us", transmon "T1,q ≈ 50 us", and "χ/2π = 33 kHz". "tq = 24 ns and tD = 44 ns". Measured Fock fidelities: |1⟩ 98, |2⟩ 94(?), |3⟩ 88, |4⟩ 87, |5⟩ 82 % (Table I, sim 99/97/97/97/94). The |2⟩ entry is ambiguous in the text extraction. "single-photon state preparation ... about 30 times faster than 2π/χ". Binomial prep averages 3.27 µs, "about 9 times faster than 2π/χ". — [Eickbusch et al., arXiv:2111.06414](https://arxiv.org/abs/2111.06414)
- Kim/Roy et al. 2025 (SQMS): cavity T1 20.6/15.6 ms, χ/2π = −71/−96 kHz, transmon T1=147.4 µs. "the standard SNAP gate duration should be sufficiently longer than 2π/|χe|". Fock N=20 fidelity >95%. Simulated CSUM10 from 30 VRBS blocks reaches 96% (simulation only). — [Kim, Roy et al., arXiv:2506.03286](https://arxiv.org/html/2506.03286v4)
- Milul 2023: "T1c = 25.6±0.2 ms ... T2c = 34±1 ms", "χ/2π = 42 kHz". To get around the weak χ they use a sideband with "tp = π/Ω = 1.05 µs". Parity wait "2T = 2π/χ = 23.8 µs". — [Milul et al., arXiv:2302.06442](https://arxiv.org/abs/2302.06442)
- Chakram 2021: "single photon lifetimes of 2 ms ... across 9 modes". Cavity control uses "number selective qubit rotations ... and cavity displacements", with pulses obtained by GRAPE. "minimum transmon-induced infidelty scaling as 1/(χTq)". Finite mode Q gives "expected additional infidelity of 0.1 % for the sideband and SNAP gates". — [Chakram et al., arXiv:2010.16382](https://arxiv.org/abs/2010.16382)
- Romanenko 2020: bare SRF Nb cavities at T<20 mK reach "photon lifetimes as high as τ = 2 sec". No transmon; coupling one is proposed as future work. — [Romanenko et al., arXiv:1810.03703](https://arxiv.org/abs/1810.03703)
- Chakram 2022 (Nat. Phys., DOI 10.1038/s41567-022-01630-y): 9-mode cavity with "∼2 ms" lifetimes. Fock states are prepared using photon blockade and optimal control. The abstract gives no gate fidelity or duration. — [Chakram et al., arXiv:2010.15292](https://arxiv.org/abs/2010.15292)

### Inferences
- 2π/χ (derived): Heeres ≈0.12 µs, so 1 µs ≈ 8×(2π/χ). Kudra ≈0.32 µs, so 4 µs standard ≈12×, optimized 0.5 µs ≈1.6×. Landgraf ≈2.06 µs, with experiments at ~1–1.5×(2π/χ). Practical SNAP time is therefore ~1.5–12 × 2π/χ.
- For an SRF/SQMS system with χ/2π ~70–100 kHz, a standard SNAP would take ≳10–14 µs × (1.5–10), i.e. ~15–140 µs (derived). This is why SQMS uses sidebands and why You et al. propose Floquet SNAP.
- Displacements are a small part of the time budget: 44–72 ns, roughly 10–100× shorter than SNAP.

### Gaps
- No experiment I found reports a process fidelity or RB fidelity for a generic SNAP on d≥4 levels. Reinhold's IRB number applies to a logical-qubit Z rotation only.
- I did not extract Heeres 2015's displacement pulse length or Chakram 2021's χ values (they are in figures).
- Ma et al. 2020 (error-transparent operations, Tsinghua) was not checked within the tool budget.

## Q2. Benchmarks of SNAP+displacement depth vs d (qudit unitaries)

### Takeaway
Theory gives O(N²) SNAPs (Krastanov) or O(N) (Fösel) for an arbitrary U(N). Fösel shows about 10 SNAPs suffice for random N=10 unitaries at mean overlap ~0.999. Experimental depth-vs-fidelity data exist only for state preparation: 2–3 SNAPs reach 0.87–0.99 (Kudra), and fidelity drops about 0.01–0.03 per layer. I found no measured fidelity for a full d-level unitary built from SNAP+D layers.

### Cited Findings
- Krastanov 2015 (PRA 92, 040303): the generic state-prep scheme has "the number of gates scaling linearly with the highest excitation number". Fock |n⟩ takes O(√n) SNAPs with specialized schemes. Arbitrary unitaries are built from SO(2) rotations, which Fösel characterizes as O(N²) gates. — [Krastanov et al., arXiv:1502.08015](https://arxiv.org/abs/1502.08015)
- Fösel 2020: "for N = 10, this means that 100 SNAP gates would be required. With 3 . . . 5 µs per SNAP gate and less than 0.1 µs per displacement, the total execution time would be 300 . . . 500 µs". Counting parameters gives O(N) pairs. A mean overlap "in the order of 0.999 ... can be reached with ca. 10 SNAP gates by our technique, i. e. with ca. 10 times less gates". Benchmarks use random unitaries for N=2…10 and T up to 40 (simulation only, noise ignored). — [Fösel et al., arXiv:2004.14256](https://arxiv.org/abs/2004.14256)
- Bornman et al. 2024/2025 (QST 10, 025062; SQMS): HOG and XEB benchmarks of a SNAP+displacement qudit in simulation with realistic noise. They conclude current transmons can control "a few tens of Fock levels". This is simulation, not experiment. — [Bornman et al., arXiv:2408.13317](https://arxiv.org/abs/2408.13317)
- You et al. 2025 (SQMS, Floquet SNAP; published PRA per search snippet, DOI 10.1103/smcc-t465, unverified): this is simulation. With χ0/2π=0.14 MHz, a drive makes χd/2π=1.4 MHz. A 10 µs Floquet SNAP has 99.8% closed-system fidelity vs 84.3% for a standard SNAP of the same duration. Fock |1⟩ in 1500 ns reaches 99.56% open-system (QOC). Assumed cavity T1=30 ms, ancilla T1=300 µs, displacement 72 ns, Nc=5. — [You et al., arXiv:2506.03034](https://arxiv.org/html/2506.03034)
- Kudra 2022 measured fidelity after each layer of the binomial-state sequence: 0.99 → 0.96 → 0.95 → 0.92. — [Kudra et al., arXiv:2111.07965](https://arxiv.org/abs/2111.07965)
- Analytic SU(N) compilation into SNAP+D: infidelity per Givens rotation is ~O(θ⁶) (simulation). — [arXiv:2307.11900](https://arxiv.org/html/2307.11900) (from search snippet only)
- A sparse-phase-ansatz paper on qudit state prep exists (2026, simulation). — [arXiv:2603.12203](https://arxiv.org/pdf/2603.12203) (search snippet only)

### Inferences
- From Kudra's data, each SNAP+D layer at χ/2π≈3 MHz costs about 1–3% state fidelity when T1q≈35 µs. A d=10 unitary at ~10 layers (Fösel) would land around 0.7–0.9 on that hardware (rough extrapolation, not measured).
- "Kurkcuoglu:2024cfv" is most likely Kürkçüoglu, Lamm, Maestri, "Qudit Gate Decomposition Dependence for Lattice Gauge Theories", arXiv:2410.16414. This was found only as a citation; I did not verify it.

### Gaps
- I found no experimental process tomography or RB of an arbitrary d≥4 SNAP+D unitary up to Dec 2026.

## Q3. What limits SNAP speed, and the fast alternatives

### Takeaway
Standard SNAP needs spectrally selective pulses, so T ≫ 2π/χ. Optimized and GRAPE pulses get to about 1.25–1.5×(2π/χ). Below that, coherent errors take over. The faster routes are ECD (≈9–30× faster than 2π/χ, measured), sideband or Floquet driving (~10× faster, Floquet only simulated), and photon blockade. Kerr adds phase errors that SNAP or optimal control can undo. Fidelity is limited by transmon decoherence, scaling as ~1/(χ T_q).

### Cited Findings
- Kudra 2022: "the duration of the pulses must be significantly longer than the inverse of the dispersive interaction". — [Kudra, arXiv:2111.07965](https://arxiv.org/abs/2111.07965)
- Landgraf 2024: coherent errors fall with gate length while incoherent errors grow "with the gate time (scaling with χT)". Errors vanish above an "optimization limit" of ~3π/χ, or 2.5π/χ with GRAPE. — [Landgraf, arXiv:2310.10498](https://arxiv.org/abs/2310.10498)
- Chakram 2021: "minimum transmon-induced infidelty scaling as 1/(χTq)". — [Chakram, arXiv:2010.16382](https://arxiv.org/abs/2010.16382)
- Eickbusch 2022: "high-fidelity universal control faster than 2π/χ has not previously been demonstrated". ECD reaches more than an order of magnitude faster. — [Eickbusch, arXiv:2111.06414](https://arxiv.org/abs/2111.06414)
- Heeres 2015: SNAP can cancel Kerr evolution (K/2π≈−108 kHz) with one 1 µs SNAP per µs. — [Heeres, arXiv:1503.01496](https://arxiv.org/abs/1503.01496)
- You 2025: "SNAP gate times remain constrained by the fundamental limit set by the dispersive shift." — [You et al., arXiv:2506.03034](https://arxiv.org/html/2506.03034)
- Review: Copetudo, Fontaine, Valadares, Gao, "Shaping photons", APL 124 (2024), arXiv:2311.03846. The caller's guess of 2404.03104 is wrong. — [arXiv:2311.03846](https://arxiv.org/pdf/2311.03846)
- SNAPPA (SNAP + photon addition) experiment: state fidelity after the gate is 0.93 for all four states, with gate-induced population error 0.05 (search snippet only). — [arXiv:2212.12079](https://arxiv.org/pdf/2212.12079)

### Inferences
- High-Q SRF cavities face a trade-off: small χ protects the cavity (Purcell, inherited dephasing) but pushes standard SNAP into the 10–100 µs range. ECD, sideband or Floquet control is needed to keep gate time ≪ T_transmon.

### Gaps
- No measured Floquet-SNAP or sideband-SNAP gate fidelity in an SRF cavity was found. You 2025 is simulation only.
- I did not review Joshi/Noh/Gao 2021 or Blais RMP 2021, or the full Ma et al. 2020 paper, within the budget.

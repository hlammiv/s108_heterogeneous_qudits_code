# Alternative native gate sets for bosonic cavity qudits (d ~ 27; controlled and two-cavity gates)

Scope: gate sets that might compile arbitrary or permutation-heavy unitaries on a d~27 cavity qudit, and controlled or two-cavity unitaries, in fewer layers or less total time than alternating SNAP + displacement (S+D). Sources were checked via arXiv abstract or HTML pages (Dec 2026). Some numbers came from WebFetch summaries of long HTML pages; the notes flag where the full text was not read. "Demonstrated" means hardware results; "theory" means numerics or analysis.

## Q1. Baseline: what is the known depth and time scaling of SNAP + displacement?

### Takeaway
S+D appears to need O(d) layers for an arbitrary SU(d) unitary. This comes from numerics and parameter counting, not a proof, and exact constructive compilations need O(d^2) layers. The time cost is dominated by SNAP, which takes ~1–50 µs against 0.01–0.2 µs for a displacement in SRF cavities. Making SNAP faster is therefore the cheapest win that leaves the paper's compilation unchanged.

### Cited Findings
- Kürkçüoğlu, Lamm, Maestri, "Qudit Gate Decomposition Dependence for Lattice Gauge Theories" (arXiv:2410.16414), on SRF cavities:
  - Gate times: displacement 0.01–0.2 µs, SNAP 1–50 µs, ECD 0.1–0.5 µs, qubit rotation ~0.01 µs.
  - Parameter counting: S+D needs ~(d²−2)/(d+1) ~ O(d) blocks; ECD needs ~(4/3)d²−1 blocks.
  - Permutation gates: S+D block counts fit sublinearly in d; ECD needs B = 16, 36, 64 blocks for d = 4, 6, 8 at infidelity 1e-4.
  - Total times: d=6 S+D 5–250 µs, ECD 3.6–18 µs, pulse optimization ~0.5 µs; d=8 S+D 4–200 µs, ECD 6.4–32 µs, pulse optimization ~2.0 µs.
  - Break-even dimension for S+D vs ECD: d_b ≈ [2, 22]. "Neither gate decomposition is decisively better."
  - Pulse optimization beats both decompositions "by a factor of 2–12." [arXiv:2410.16414](https://arxiv.org/abs/2410.16414)
- Bornman et al. (QST 10, 025062 (2025), arXiv:2408.13317) state that exact compilation of any SU(d) unitary needs O(d²) S+D layers, while dimension counting suggests O(d) may suffice. Their simulations go up to d=25. [arXiv:2408.13317](https://arxiv.org/abs/2408.13317)
- Champion et al. (PRX 15, 021096 (2025), arXiv:2405.15857) numerically find O(d) displacement layers suffice for Haar-random SU(d) (100 samples per d), which is better than Givens decompositions. This was shown on a transmon qudit with "spin displacements" plus virtual SNAP. [arXiv:2405.15857](https://arxiv.org/abs/2405.15857)
- Huang et al. (arXiv:2605.18658) caveat on S+D: if each SNAP is built from d spectrally resolved sequential qubit rotations, the S+D layer count effectively becomes O(d²). [arXiv:2605.18658](https://arxiv.org/pdf/2605.18658)
- Job (arXiv:2307.11900) gives a closed-form S+D compilation with no optimization:
  - Each Givens rotation on |k⟩,|k+1⟩ is approximated by V_k(α) = D(α)R_π(k)D(−2α)R_π(k)D(α), with α = θ/(4√(k+1)).
  - Classical cost is O(d³); infidelity per rotation is ~O(θ⁶).
  - Layer count is therefore O(d²) adjacent Givens rotations times several SNAPs each. [arXiv:2307.11900](https://arxiv.org/abs/2307.11900)
- Fösel, Krastanov, Marquardt, Jiang (arXiv:2004.14256) use hierarchical insertion plus co-optimization. Common cavity operations need "3 to 4 SNAP gates compared to up to 50" with earlier (Krastanov 2015-style) constructions. [arXiv:2004.14256](https://arxiv.org/abs/2004.14256)
- A Fermilab trainability study (FERMILAB-PUB-23-387-SQMS) quotes ~1 µs for the d+1 displacements versus 30–50 µs for the SNAPs. [Fermilab PDF](https://lss.fnal.gov/archive/2023/pub/fermilab-pub-23-387-sqms.pdf)
- O(ℓd) S+D gates suffice to generate a unitary ℓ-design (arXiv:2603.02659). [arXiv:2603.02659](https://arxiv.org/html/2603.02659v1)

### Inferences
- For d=27 with O(d) blocks at 1–50 µs per SNAP, one generic single-cavity unitary costs roughly 27–1350 µs. SNAP duration (∝1/χ) is the dominant lever, not layer count.
- The paper's observed 20–80 layers per piece is consistent with the O(d) estimate, d=27 times a small constant.

### Gaps
- No rigorous O(d) upper bound for S+D on arbitrary unitaries was found. All O(d) statements are numerical or from parameter counting.

## Q2. Ranked alternatives, with native operation, scaling, demonstrated performance and permutation suitability

### Takeaway
Ranked by likely gain for permutation-heavy d≈27 unitaries:
1. Numerical optimal control (GRAPE-type) of the full transmon+cavity drive.
2. Resonant or sideband Jaynes–Cummings (JC) control: arbitrary two-level Givens rotations between Fock states. This is the best structural match to permutations, since a transposition is one rotation.
3. Fast-SNAP variants that keep S+D but shorten each SNAP.
4. Multi-tone simultaneous-drive ("spin displacement") control.
5. ECD + qubit rotations.
6. Direct constructive S+D (Givens) compilation.

For two-cavity pieces, parametric beam splitters (BS), controlled-SWAP and VRBS, and CNOD are the native alternatives.

### Cited Findings

**1. Pulse-level optimal control (GRAPE) on cavity+transmon**
- Kürkçüoğlu et al.: pulse optimization is 2–12x faster than S+D and ECD for small d (d=6: ~0.5 µs; d=8: ~2.0 µs), "at the cost of higher classical resources." [arXiv:2410.16414](https://arxiv.org/abs/2410.16414)
- Heeres et al., Nat. Commun. 8, 94 (2017) (arXiv:1608.02430): GRAPE gates on a cat-encoded logical qubit, with ~1% infidelity per gate from iRB. The average gate fidelity is reported as 0.991 (arXiv) or 0.985 (journal snippet), a discrepancy between versions. [Nat. Commun.](https://www.nature.com/articles/s41467-017-00045-1)
- The Joshi/Noh/Gao review (arXiv:2102.09668) says GRAPE logical gates take ~2π/χ, much shorter than SNAP at ~2π/Ω with Ω ≪ χ. [arXiv:2102.09668](https://arxiv.org/pdf/2102.09668)
- Demonstrated: logical-qubit gates in a few-photon cat space. No GRAPE unitary on d~27 Fock levels was found.

**2. JC / sideband control: two-level (Givens) rotations between Fock states**
- Huang, Kasaba, DiNapoli, Roy, Chakram, "Universal Jaynes-Cummings Control of an Oscillator" (arXiv:2605.18658, 2026):
  - Arbitrary unitaries are alternating ancilla rotations and JC (|f,n⟩↔|g,n+1⟩ sideband) rotations.
  - Depth is O(d²) by parameter counting and numerics. Gate time is O(d^{3/2}) because JC rates grow as √n.
  - No spectrally resolved rotations or simultaneous multi-tone drives are needed. JC rates can be more than 10x χ; in the experiment |χ_f/g_JC| ≈ 0.5.
  - Demonstrated: d=3 gate set at 95.7% mean post-selected process fidelity (96.3% with phase correction). Shift (cyclic-permutation X) gates for d=4 and d=5 reached 95.3% and 94.2% post-selected.
  - These results are limited by a 55 µs transmon. The authors project >99.3% for qutrits with ~500 µs transmons.
  - Restricting to adjacent-level rotations raises depth to O(d³) (citing Liu et al. 2023). Simultaneous-drive schemes reach O(d) depth but need O(d) concurrent tones. [arXiv:2605.18658](https://arxiv.org/abs/2605.18658)
- Valadares, ..., Y. Y. Gao, "Flux-Activated Resonant Control of a Bosonic Quantum Memory" (arXiv:2602.18122, 2026):
  - Flux-tuned resonant JC gives arbitrary rotations between a pair of Fock states, R_{nA,nB}(θ), i.e. Givens rotations for a Fock-encoded qudit.
  - Fock states and superpositions are prepared in "100s of nanoseconds" in a >0.5 ms cavity, at rates "potentially more favourable than traditional dispersive strategies."
  - Per-gate fidelities were not given on the abstract page. [arXiv:2602.18122](https://arxiv.org/abs/2602.18122)
- Huang et al. (Chakram/SQMS), "Fast Sideband Control of a Weakly Coupled Multimode Bosonic Memory" (arXiv:2503.10623; PRX, DOI 10.1103/t4cv-y398):
  - Ten-mode cavity; binomial encoding gate in 4 µs (<1/χ) at 96.3% post-selected fidelity; photon-number-selective SWAPs up to 30x faster than bare χ.
  - The authors note that generic JC+rotation schemes for arbitrary unitaries have depth that "scales poorly with Hilbert space dimension." [arXiv:2503.10623](https://arxiv.org/abs/2503.10623)
- Kim, Roy, ..., Lu, "Ultracoherent SRF cavity multiqudit platform" (arXiv:2506.03286):
  - Device: two-mode SRF module with T1 = 20.6 and 15.6 ms and T2 > 40 ms; χ/2π ≈ −71 and −96 kHz; sideband rates g_sb/2π ≈ 270 and 302 kHz (larger than χ).
  - Fock |20⟩ prepared at ~95% post-selected, using a sideband ladder (π_ge, π_ef, π_sb per photon).
  - The paper says single-qudit rotations can be done with sideband gates or ECD. [arXiv:2506.03286](https://arxiv.org/abs/2506.03286)
- Background: the Law–Eberly-style ladder (sideband + qubit rotation per photon) is used in arXiv:2503.10623 for state preparation. [arXiv:2503.10623](https://arxiv.org/abs/2503.10623)

**3. Faster SNAP (same S+D structure)**
- Landgraf, Flühmann, Fösel, Marquardt, Schoelkopf, PRL 133, 260802 (2024) (arXiv:2310.10498): the coherent errors of short SNAP pulses can be "completely suppressed" above a specific time limit. This allows shorter SNAPs with few frequency components, shown in experiment. [PRL](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.133.260802)
- A Phys. Rev. Applied paper on "Floquet-engineered fast SNAP gates" claims SNAPs "orders of magnitude faster than the standard implementation," beating the bare-χ limit. This is theory; the abstract was seen only via OSTI. [OSTI 2569511](https://www.osti.gov/biblio/2569511)

**4. Simultaneous multi-tone ("spin displacement") control**
- Champion, Wang, Parker, Blok, PRX 15, 021096 (2025):
  - Simultaneous drives on all transitions give an effective spin-j displacement; with virtual SNAP, any single-qudit unitary takes O(d) physical pulses.
  - Spin displacement fidelities were 0.997–0.989 for j = 1 to 7/2 (d up to 8). Demonstrated on a transmon qudit, not a cavity. [arXiv:2405.15857](https://arxiv.org/abs/2405.15857)
- A bosonic analogue, Roy et al., "Synthetic High Angular Momentum Spin Dynamics in a Microwave Oscillator," PRX 15, 021009 (2025), was seen only as a citation. Details were not verified. [cited in arXiv:2611.33299](https://arxiv.org/pdf/2611.33299)

**5. ECD + qubit rotations**
- Eickbusch et al., Nat. Phys. 18, 1464 (2022) (arXiv:2111.06414): control "over an order of magnitude faster than expected from the bare dispersive coupling." Demonstrated |1⟩ preparation at 98±1%, 11.1 dB squeezing, and binomial/GKP state preparation. [arXiv:2111.06414](https://arxiv.org/abs/2111.06414)
- For unitaries, Kürkçüoğlu et al. find ECD blocks scale as ~O(d²): 16, 36 and 64 blocks for d = 4, 6, 8 on permutations. [arXiv:2410.16414](https://arxiv.org/abs/2410.16414)

**6. Constructive Givens compilation in S+D**
- Job (arXiv:2307.11900) needs no optimization but costs O(d²) Givens rotations, each several S+D layers. It only uses adjacent-level rotations. [arXiv:2307.11900](https://arxiv.org/abs/2307.11900)

### Inferences
- For d=27, ECD at ~(4/3)d² ≈ 970 blocks × 0.1–0.5 µs is roughly 100–490 µs. This is comparable to or worse than S+D at 27–1350 µs, and well past the d_b ≈ 2–22 break-even of arXiv:2410.16414. ECD is therefore unlikely to help at d=27 unless SNAP is slow (χ very small).
- A transposition |m⟩↔|n⟩ is one arbitrary-pair Givens rotation (θ=π, up to phases) in the scheme of arXiv:2602.18122.
  - A permutation of d levels decomposes into at most d−1 transpositions, so ≤26 two-level rotations for d=27, plus a diagonal phase layer that is virtual or SNAP-like.
  - With only adjacent-level JC rotations, a transposition of distant levels costs O(|m−n|) rotations, so a general permutation costs O(d²) (bubble-sort bound).
  - This structural advantage for permutations is my inference; no source benchmarks permutation unitaries in JC/Givens form beyond the d≤5 shift gates of arXiv:2605.18658.
- Fourier transforms are dense, so Givens or JC schemes need O(d²) rotations. Here S+D (O(d) layers) or GRAPE may remain competitive. A mixed strategy is plausible: JC/Givens for permutations and S+D or GRAPE for Fourier pieces.
- On SRF hardware with χ ~ 70–100 kHz, sideband rates (~0.3 MHz, growing as √n) exceed χ, so each two-level step takes ~µs or less. SNAP times scale as 1/χ, i.e. tens of µs.

### Gaps
- No source gives demonstrated gate fidelities or durations for arbitrary unitaries on d≥10 Fock levels with any gate set.
- No head-to-head comparison of S+D, ECD, GRAPE and JC/Givens for d≈27 was found, nor any benchmark of qudit Fourier transforms on cavities beyond d≈8.
- Durations of individual sideband π pulses in arXiv:2506.03286 and gate fidelities in arXiv:2602.18122 were not available from the pages read.
- The GRAPE classical cost and achievable fidelity at d~27 are unquantified in the sources found.

## Q3. Controlled and two-cavity unitaries

### Takeaway
Native two-mode primitives (parametric beam splitter, transmon-controlled SWAP, VRBS, CNOD) are fast, at ~100 ns and >99.9% coherence-limited for beam splitters. Building qudit controlled-permutations or CSUM from them still takes tens of blocks: VRBS needs 30 blocks for 96% CSUM at d=10.

### Cited Findings
- Lu et al., Nat. Commun. 14, 5767 (2023) (arXiv:2303.00959): parametric beam splitter via a parity-protected SQUID converter, g_BS/2π > 5 MHz, decoherence-limited fidelity > 99.9%. [arXiv:2303.00959](https://arxiv.org/abs/2303.00959)
- The Liu et al. ISA review (PRX Quantum 7, 010201 (2026), arXiv:2407.10381) quotes beam-splitter SWAPs at "∼100 ns, 99.92% fidelity in the single photon subspace." [arXiv:2407.10381](https://arxiv.org/abs/2407.10381)
- Chapman et al., PRX Quantum 4, 020355 (2023): high on/off-ratio programmable beam splitter via three-wave mixing, plus a hybrid transmon-controlled SWAP at g_bs ≈ χ. A SWAP-test Bell projection reached 95.5±0.2%. [PRX Quantum](https://journals.aps.org/prxquantum/abstract/10.1103/PRXQuantum.4.020355)
- Kim et al. (arXiv:2506.03286), SRF two-mode module: virtual-Raman-assisted beam splitter (VRBS) through the transmon |f⟩ level, 99.686% coherence-limited and ~99.9% error-detected.
  - CSUM₁₀ synthesized from VRBS blocks plus single-qudit rotations reaches 64%, 79%, 93% and 96% fidelity with 10, 16, 26 and 30 blocks.
  - VRBS entangling power is 0.780, against 0.743 for CSUM₁₀. [arXiv:2506.03286](https://arxiv.org/abs/2506.03286)
- Diringer et al., PRX 14, 011055 (2024) (arXiv:2301.09831): CNOD built from antisymmetric two-tone pulses breaks the narrow-band speed limit. {CNOD(α_i), R(φ,θ)} is universal for multiple oscillators with one ancilla, demonstrated on a transmon coupled to a multimode cavity. [PRX](https://journals.aps.org/prx/abstract/10.1103/PhysRevX.14.011055)
- Kurkcuoglu et al. (arXiv:2108.13357) assumed multicavity (conditional) SNAP for multi-qudit evolution. [arXiv:2108.13357](https://arxiv.org/abs/2108.13357)
- Huang et al. (arXiv:2503.10623): NOON states across mode pairs of a 10-mode cavity via sideband control. [arXiv:2503.10623](https://arxiv.org/abs/2503.10623)

### Inferences
- For a controlled permutation (control on a d=4 cavity, target on the d=27 cavity), a natural native route is to swap or map control information onto the transmon, apply photon-number-conditioned Givens/JC rotations on the target, then unmap. Cost per control value would be ~≤(d−1) transpositions.
- Beam-splitter or SWAP primitives give fast inter-cavity routing, but beam splitters are linear (Gaussian). Non-Gaussian conditional structure still has to come from the transmon (SNAP, JC or ECD).

### Gaps
- No experimental or theoretical gate count was found for controlled permutations or controlled Fourier transforms between two cavity qudits of unequal dimension (4 × 27) in any of these gate sets.

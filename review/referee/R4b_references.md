# R4b: Referee report on references

Paper: "Primitive Gates for Σ(36×3) on a Heterogeneous Qudit Architecture" (referee_r4 snapshot of main.tex and references.bib). Line numbers refer to that main.tex.

## Summary
- Bibliography metadata is in good shape. All 80 entries resolve on INSPIRE with matching texkeys, DOIs, volumes and pages. The only stale entry is Moore:2003icv, which is published in ACM Trans. Algorithms 2, 707 (2006). Six entries are cited only inside commented-out text, so they never print.
- Most hardware numbers check out against the primary sources: Kudra 0.5 µs at 3.14 MHz, Landgraf 2.06 µs = χT = 2π at 486 kHz, Kim 71 kHz giving 14 µs, Milul 25.6 ms, Reinhold 4.6%/2.4% IRB, Xu 2 µs/9 tones/0.894, and the six U×, six U−1 and one UTr per plaquette in Lamm:2019bik Fig. 1.
- Five citation mismatches matter. (1) The "measured" p = 4.7e-2 (Landgraf) and the Kim/You p values are our estimates from coherence times, not measurements. (2) 2π/χ = 10–14 µs is inconsistent with the quoted 40 kHz (Milul 42 kHz gives 24 µs). (3) "ECD duration does not depend on χ" is wrong; Eickbusch gives t ≈ |β|/(χα0). (4) The 72 ns displacement comes from an uncited simulation (You). (5) The claim to extend SNAP-D compilation "to d = 27" ignores Job (to d = 256) and Bornman (to d = 25).
- Missing must-cites: the qudit LGT hardware papers (already in the .bib but dropped from the text); hybrid oscillator-qubit gauge-theory proposals (Crane, Liu); prior large-d SNAP-D compilation (Job, Bornman); random mixing of synthesis circuits (Hastings, Campbell), which is exactly what l.896 proposes; Beals/Diaconis–Rockmore for group FFTs; Preskill (NISQ); Lloyd (Trotterized simulation); Schuster 2007 (number splitting); Gottesman (qudit Paulis); Adam, L-BFGS and Levenberg–Marquardt.
- Several definitions and statements have no citation: the ECD and SNAP definitions, the strong generating set and reordering relations, the KS Hamiltonian, the leakage-aware fidelity, the n/T1 Fock decay, and coherent-error accumulation. All are easy fixes.

## (A) Metadata errors, stale preprints, unused entries
- **Moore:2003icv** (bib l.779; cited l.175): stored as @misc arXiv-only, but it is published as C. Moore, D. Rockmore, A. Russell, "Generic quantum Fourier transforms", ACM Trans. Algorithms 2, 707–723 (2006), doi:10.1145/1198513.1198525 (Crossref). Fix: replace with the journal entry in (C). Effort: easy.
- **Six entries cited only in commented-out lines** (l.185, the old itemize): Ringbauer:2021lhi, Gonzalez-Cuadra:2022hxt, Zache:2023cfj, Meth:2023wzd, Calajo:2024qrc, Illa:2024kmf. They never appear in the bibliography, but they are exactly the qudit-LGT hardware references a referee expects (see C1). Fix: restore the sentence "Qudits give each link a local Hilbert space ... trapped ions ... Rydberg atoms~\cite{...}" into the live intro after l.172 or l.174. Effort: easy.
- **Pueschel:1998zzo** (bib l.765): publisher title is "Fast Quantum Fourier Transforms for a Class of Non-abelian Groups" (Püschel, Rötteler, Beth; LNCS 1719, 148–159, 1999). The bib has "nonAbelian" and the ASCII "Pueschel". Fix: title "{Fast quantum Fourier transforms for a class of non-Abelian groups}" and author "P{\"u}schel, Markus and R{\"o}tteler, Martin and Beth, Thomas". Effort: easy.
- **Grassl:2002lsw** (bib l.39): author "Roetteler" should be "R{\"o}tteler" (Crossref). Metadata is otherwise correct (IJFCS 14(5), 757–775, 2003). Effort: easy.
- **Fairbairn:1964sga** (bib l.802): pages "1038" should be the full range "1038--1051" (Crossref). Cosmetic. Effort: easy.
- **Buser:2020cvn**: BibTeX warns "missing number" (main.blg). Cosmetic; adding number = "9" silences it. Effort: easy.
- **Bauer:2022hpo** (bib l.284): reportNumber field repeats FERMILAB-PUB-22-249-SQMS-T three times and RIKEN twice. It does not print in revtex, but should be cleaned if the bib is shared. Effort: easy.
- **Checked with no action needed**: Kim:2025ywx (arXiv v4, still unpublished; only OSTI reports), Fosel:2020oyj, Lamm:2020jwv, Perez:2025cxl, Gustafson:2026bkx, Huang:2026nbs, Valadares:2026zih (v3 has only a Research Square DOI; keep arXiv). Kurkcuoglu:2024cfv (PRA 114, 022460, 2026) and Kurkcuoglu:2025gik (PRD 114, 034515, 2026) are already updated. All other entries match INSPIRE/Crossref in authors, title, journal, volume, pages, year and DOI. No duplicate keys or duplicate works.

## (B) Misused or mismatched citations
- **l.881, "Measured SNAP gates give p≈3.5×10^-2 and 4.7×10^-2~\cite{Kudra:2021gbu,Landgraf:2023ogf}"**. Neither number is a measured gate error. 3.5e-2 is our per-layer drop inferred from Kudra's state-fidelity sequence (0.99→0.96→0.95→0.92). 4.7e-2 is computed in plots/fig_error_budget.py as p = t_S(1/2T1q + 1/2T2q) + n̄(t_S+t_D)/T1c, using Landgraf's 2.06 µs and coherence times (110/105 µs, 1 ms). It reproduces to 4.66e-2. Coincidentally, Landgraf's own measured quantity is a total excited-state population deviation of 0.035 (optimized) vs 0.046 (standard) (arXiv:2310.10498, Fig. 2d). That is a population metric, not p, so a reader checking the source will think the numbers are swapped. The same formula gives Kim p≈9e-2 and You p≈6e-3. Fix: "From the measured state fidelities of Ref.~[Kudra] we infer p≈3.5×10^-2 per layer. Estimating p from the SNAP duration and the coherence times as p≈t_S(1/2T_1^q+1/2T_2^q)+\bar n(t_S+t_D)/T_1^c~\cite{Heeres:2015cnj} gives 4.7×10^-2 for Ref.~[Landgraf], 9×10^-2 for Ref.~[Kim], and 6×10^-3 for Ref.~[You]." Effort: easy.
- **l.858, "In these devices χ/2π≈40–100 kHz, so that 2π/χ≈10–14 µs"**. Milul (arXiv:2302.06442) has χ/2π = 42 kHz, so 2π/χ = 24 µs. Kim (arXiv:2506.03286) has 71 and 96 kHz, giving 14.1 and 10.4 µs. The two halves of the sentence disagree. Fix: "2π/χ≈10–25 µs", or restrict the χ range to Kim's devices. Effort: easy.
- **l.855, "displacements take 44–72 ns~\cite{Heeres,Kudra,Landgraf,Eickbusch}"**. 44 ns is Eickbusch (tD = 44 ns) and 50 ns is Kudra. 72 ns appears only in You:2025efu (td = 72 ns, simulated), which is not cited here. Eickbusch also has χ/2π = 33 kHz and no SNAP, so it does not belong under "χ/2π≈0.5–8 MHz, measured SNAP gates". The SNAP part checks out: Heeres 1 µs at 8.28 MHz, Kudra 0.5 µs at 3.14 MHz, Landgraf 2.06–5.7 µs at 0.486 MHz. Fix: "displacements take 44–50 ns~\cite{Eickbusch:2021uod,Kudra:2021gbu}". Alternatively keep 72 ns and add \cite{You:2025efu} with "(simulated)". Effort: easy.
- **l.892, "The duration of ECD gates does not depend on χ~\cite{Eickbusch:2021uod}"**. Eickbusch gives an ECD(β) time of ≈|β|/(χα0) (arXiv:2111.06414, Eq. after (1)). Only at large α0 does it saturate at the pulse-length limit 2N t_q + 4N t_D. The paper's own wording is "over an order of magnitude faster than expected from the bare dispersive coupling", i.e. faster than 2π/χ, not independent of χ. Fix: "ECD gates are not limited by 2π/χ, since their duration scales as 1/(χα0) with a large displacement α0~\cite{Eickbusch:2021uod}". Effort: easy.
- **l.176, "extending Ref.~\cite{Kurkcuoglu:2024cfv} from d<10 to d=27"**. This is correct for Kurkcuoglu (d<10, focus on d = 4, 6, 8) and Fösel (N = 10). However, large-d SNAP–displacement compilation already exists. Job (arXiv:2307.11900) compiles arbitrary SU(d) into SNAP+D analytically in O(d^3) and compiles QFTs inside d = 32–256 qudits. Bornman et al. (QST 10, 025062, 2025) simulate SNAP-D on a high-Q cavity qudit up to d = 25. A referee will read the sentence as a novelty claim. Fix: "Analytic SNAP–displacement constructions exist up to d=256~\cite{Job:2023huu} and numerical benchmarks up to d=25~\cite{Bornman:2024qdm}. We extend the numerically optimized compilation of Ref.~\cite{Kurkcuoglu:2024cfv} from d<10 to d=27 with leakage counted in a 120-level mode." Effort: easy.
- **l.859, "Floquet-enhanced SNAP gates ... reduce the duration to 1.5–10 µs at these dispersive shifts~\cite{You:2025efu}"**. You et al. simulate χ0/2π = 0.14 MHz (Floquet-enhanced to χd ≈ 1.4 MHz). They assume a 30 ms cavity and a 300 µs/500 µs transmon, and give tg = 10 µs (Floquet) and 1.5 µs (with QOC). 140 kHz is above the 40–100 kHz quoted for the devices. Fix: "at χ/2π≈140 kHz, comparable to these dispersive shifts". Effort: easy.
- **l.174, "SRF cavities offer long-lived bosonic modes ... controlled by SNAP and displacement gates~\cite{Romanenko,...}"**. This contradicts l.858 ("no SNAP gate has yet been run on an SRF cavity"), which is true per Kim:2025ywx, where SNAP "should be sufficiently longer than 2π/|χe|" and sideband ladders are used instead. Chakram:2020dgz is a 5N5-Al flute cavity, and Eickbusch is Al with ECD, not SNAP. Fix: "Superconducting 3D cavities, including SRF cavities with photon lifetimes up to seconds~\cite{Romanenko:2018nut}, offer ... In 3D cavities these modes are controlled by SNAP and displacement gates~\cite{Krastanov,Heeres,...}". Effort: easy.
- **l.857, "experiments have used nonzero phases on at most about 17 levels~\cite{Kudra:2021gbu}"**. Kudra's Table I gives m = 17 as the highest Fock state with a nonzero phase, i.e. 18 levels (0–17). Fix: "up to Fock level 17". Effort: easy.
- **l.856, "the only gate-level benchmark is an interleaved randomized-benchmarking error of 2.4–4.6%"**. The numbers are correct (Reinhold: 4.6% ± 0.1% uncorrected, 2.4% ± 0.1% error-corrected). Note that this is a Raman g–f "path-independent" SNAP S(π/2) on a kitten-code qubit, not a standard selective SNAP. Fix: add "(a Raman-driven, path-independent SNAP)". Effort: easy.
- **l.892, "Pulse-level optimal control outperforms ... by factors of 2–10 in simulations at d=6–8~\cite{Kurkcuoglu}"**. This matches the body (≈10× at d = 6, ≈2× at d = 8), but the cited abstract says "2–12". Fine as is. Optionally add \cite{Heeres:2016ucv} for measured GRAPE gates on a cavity. Effort: easy.
- **l.892, "Multi-tone spin rotations reach arbitrary qudit unitaries in O(d) layers in numerical studies up to d=10~\cite{Champion}"**. Verified: Haar-random unitaries at N = d−1 for d = 2–10 (Supp. Fig. S4). The platform is a transmon qudit (d ≤ 8 in experiment), not a cavity, and this should be said. Effort: easy.
- **l.220, qudit definition cites Grassl:2002lsw**. That paper is on circuits for non-qubit QECCs. It is an odd primary reference for "qudit" and gives no generalized X_d/Z_d/H_d definitions. Fix: cite Gottesman:1998se (generalized Paulis) together with Wang:2020ife at l.220–239. Grassl can stay or go. Effort: easy.
- **l.170, "U(t)=e^{-iHt} which can be approximated in various ways~\cite{Nielsen:2012yss}"**. A textbook is acceptable, but the standard primary references are Lloyd 1996 and Trotter–Suzuki. Fix: add Lloyd:1996aai. Effort: easy.
- **l.174, "since Σ/Δ(27)≅Z4 ...~\cite{Luhn:2007uq,Grimus:2011fk,Grimus:2010ak}"**. Luhn treats only Δ(3n²) and supports the Δ(27) structure, not the quotient. Grimus–Ludl supports Σ(36×3) ⊃ Δ(27). Acceptable; consider moving Luhn to the Δ(27) mention. Effort: easy.
- **l.759, correction of eigenvalues "2(9±√3)" in Ref.~\cite{Gustafson:2024kym}**. Verified that the arXiv text (latest version) of 2405.05973 Table VII prints λ1 = 2(9+√3) and λ2 = −2(−9+√3). The citation is accurate, so the correction is to a real statement in the source. Following the adversarial-check rule, the value 24/12 should be confirmed by our own independent diagonalization (R1 scope) before submission, and the authors of 2405.05973 (overlapping) may want an erratum. Effort: moderate.
- **Checked and correct (no action)**: l.809 six U−1, six U× and one UTr per plaquette (Lamm:2019bik, Fig. 1); l.173 8-qubit and 3-qutrit+2-qubit registers (Gustafson:2024kym); l.612 trace class written into an ancilla (Gustafson:2024kym); l.858 lifetimes 15–26 ms (Kim 15.6/20.6 ms, Milul 25.6 ms); Table II rows (Kudra 0.5 µs; You 1.5 µs; Landgraf 2.06 µs; Kim 2π/χ = 14.1 µs at 71 kHz); l.883 Xu 2 µs, nine joint Fock components, F_CZ = 0.894; l.893 Valadares arbitrary Fock-pair rotations; l.893 Huang shift-gate depth O(d²) with a prefactor comparable to Haar-random; l.898 Δ(27) chain in Perez:2025cxl and Gustafson:2026bkx; l.172 BI covered by Lamm:2024jnl ("for the first time BI").

## (C) Missing references
All IDs were verified on INSPIRE (texkey given), arXiv or Crossref. BibTeX for every entry is at the end of this section.

### Must-cite
- **C1, qudit simulations of gauge theories (l.172–174)**. The paper's premise is qudits for LGT, yet no qudit-LGT work is cited in the live text. Ringbauer:2021lhi (2109.06903), Meth:2023wzd (2310.12110), Calajo:2024qrc (2402.07987), Gonzalez-Cuadra:2022hxt (2203.15541), Zache:2023cfj (2303.08683) and Illa:2024kmf (2403.14537) are already in references.bib. Add also Popov:2023xft (2307.15173, PRR 6, 013202) and Gustafson:2021qbt (2104.10136, PRD 103, 114505). Effort: easy.
- **C2, oscillator-qubit (bosonic) simulation of gauge fields (l.174)**. Crane:2024tlj, "Hybrid Oscillator-Qubit Quantum Processors: Simulating Fermions, Bosons, and Gauge Fields", arXiv:2409.03747, PRX 16, 041008 (2026). Liu:2024mbr, "... Instruction Set Architectures, Abstract Machine Models, and Applications", arXiv:2407.10381, PRX Quantum 7, 010201 (2026). These are the closest platform-level precedent for gauge theories on cavities. Effort: easy.
- **C3, large-d SNAP–displacement compilation (l.176, l.261)**. Job:2023huu, arXiv:2307.11900, "Efficient, direct compilation of SU(N) operations into SNAP & Displacement gates". Bornman:2024qdm, arXiv:2408.13317, QST 10, 025062 (2025), "Benchmarking the performance of a high-Q cavity qudit using random unitaries". See B, l.176. Effort: easy.
- **C4, random mixing of compiled circuits (l.896)**. "Choosing among [inequivalent circuits] at random in each step ... may make these errors incoherent" is exactly Hastings:2016kwk (arXiv:1612.01011, QIC 17, 488, 2017) and Campbell:2017rzl (arXiv:1612.02689, PRA 95, 042306, 2017). Wallman:2015uzh (Pauli twirling) is the less direct reference. Effort: easy.
- **C5, group FFTs (l.175)**. Beals, "Quantum computation of Fourier transforms over symmetric groups", STOC '97, pp. 48–53, doi:10.1145/258533.258548 (first non-Abelian QFT). Diaconis & Rockmore, "Efficient computation of the Fourier transform on finite groups", J. Amer. Math. Soc. 3, 297–332 (1990), doi:10.1090/S0894-0347-1990-1030655-4 (the classical subgroup-chain FFT that the Z3◁Δ(27)◁Δ(54)◁Σ tower follows). Neither is on arXiv or INSPIRE. Effort: easy.
- **C6, NISQ (l.167)**. Preskill:2018jim, arXiv:1801.00862, Quantum 2, 79 (2018). Effort: easy.
- **C7, Trotterized simulation (l.170)**. Lloyd:1996aai, Science 273, 1073 (1996). Effort: easy.
- **C8, photon-number-resolved splitting (l.855)**. Schuster:2006vxu, arXiv:cond-mat/0608693, Nature 445, 515 (2007), the original observation of the χ-split lines that SNAP relies on. Optionally add the review Blais:2020wjs (arXiv:2005.12667, RMP 93, 025005) for the dispersive Hamiltonian. Effort: easy.
- **C9, generalized Pauli/qudit gates (l.220–239)**. Gottesman:1998se, arXiv:quant-ph/9802007, Chaos Solitons Fractals 10, 1749 (1999). Effort: easy.
- **C10, optimizers (l.266, l.268)**. Adam: Kingma:2014vow (arXiv:1412.6980). L-BFGS: Liu & Nocedal, Math. Program. 45, 503 (1989), doi:10.1007/BF01589116. Levenberg–Marquardt: Levenberg, Q. Appl. Math. 2, 164 (1944), doi:10.1090/qam/10666, and Marquardt, J. SIAM 11, 431 (1963), doi:10.1137/0111030. Effort: easy.

### Nice-to-have
- **Discrete-group history (l.172)**. Creutz:1979zg (Z_N lattice gauge theory, PRD 20, 1915) for "U(1) by Z_N". Bhanot:1981pj (PLB 108, 337, the modified action that rescues Σ(1080)). Ji:2022qvr (arXiv:2203.02330, PRD 107, 114503, character-expansion digitization). Alexandru:2019ozf (arXiv:1903.06577, PRL 123, 090501, discrete σ models). Effort: easy.
- **Resource-estimate context (l.809)**. Kan:2021xfc (arXiv:2107.12769) and Davoudi:2022xmb (arXiv:2212.14030, Quantum 7, 1213), Trotter-step costs for SU(2)/SU(3) LGT to compare the 1941–2461 layers against. Effort: easy.
- **Gate-level cavity benchmarks / optimal control (l.856, l.892)**. Heeres:2016ucv (arXiv:1608.02430, Nat. Commun. 8, 94): GRAPE logical gates with RB 0.985, the other gate-level cavity benchmark. Effort: easy.
- **Two-cavity joint operations (l.254, l.883)**. Wang:2016rjg (arXiv:1601.05505, Science 352, 1087, joint-vacuum-selective rotation with a shared transmon) and Rosenblum:2017iut (arXiv:1709.05425, Nat. Commun. 9, 652). Xu's supplement Sec. VII ("Two-cavity SNAP gates") can be pointed to explicitly. Effort: easy.
- **Superconducting/bosonic qudits (l.174)**. Nguyen:2023svc (arXiv:2312.17741, Nat. Commun. 15, 7117, transmon–cavity qudit processor). Effort: easy.
- **QFT over groups (l.175)**. Hoyer:1997qc (arXiv:quant-ph/9702028). Effort: easy.
- **Fidelity with leakage (l.263)**. Pedersen, Møller, Mølmer, "Fidelity of quantum operations", PLA 367, 47 (2007), doi:10.1016/j.physleta.2007.02.069. Effort: easy.
- **Coherent-error accumulation (l.885)**. Kueng:2016whe (arXiv:1510.05653, PRL 117, 170502), for "coherent errors of order √(1−F) can add in amplitude". Effort: easy.
- **Fock-state decay ∝ n/T1 (l.860)**. Wang et al., "Measurement of the decay of Fock states in a superconducting quantum circuit", arXiv:0808.3279, PRL 101, 240401 (2008). Effort: easy.

### BibTeX (INSPIRE format where available)
```bibtex
@article{Job:2023huu,
    author = "Job, Joshua",
    title = "{Efficient, direct compilation of SU(N) operations into SNAP {\&} Displacement gates}",
    eprint = "2307.11900",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    reportNumber = "FERMILAB-PUB-23-456-V",
    month = "7",
    year = "2023"
}
@article{Bornman:2024qdm,
    author = "Bornman, Nicholas and Roy, Tanay and Job, Joshua A. and Anand, Namit and Perdue, Gabriel N. and Zorzetti, Silvia and Sohaib Alam, M.",
    title = "{Benchmarking the performance of a high-Q cavity qudit using random unitaries}",
    eprint = "2408.13317",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    reportNumber = "FERMILAB-PUB-24-0362-SQMS",
    doi = "10.1088/2058-9565/adc47c",
    journal = "Quantum Sci. Technol.",
    volume = "10",
    number = "2",
    pages = "025062",
    year = "2025"
}
@article{Hastings:2016kwk,
    author = "Hastings, Matthew B.",
    title = "{Turning gate synthesis errors into incoherent errors}",
    eprint = "1612.01011",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.26421/QIC17.5-6-7",
    journal = "Quant. Inf. Comput.",
    volume = "17",
    number = "5-6",
    pages = "0488--0494",
    year = "2017"
}
@article{Campbell:2017rzl,
    author = "Campbell, Earl",
    title = "{Shorter gate sequences for quantum computing by mixing unitaries}",
    eprint = "1612.02689",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.1103/PhysRevA.95.042306",
    journal = "Phys. Rev. A",
    volume = "95",
    number = "4",
    pages = "042306",
    year = "2017"
}
@article{Preskill:2018jim,
    author = "Preskill, John",
    title = "{Quantum Computing in the NISQ era and beyond}",
    eprint = "1801.00862",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.22331/q-2018-08-06-79",
    journal = "Quantum",
    volume = "2",
    pages = "79",
    year = "2018"
}
@article{Lloyd:1996aai,
    author = "Lloyd, Seth",
    title = "{Universal Quantum Simulators}",
    doi = "10.1126/science.273.5278.1073",
    journal = "Science",
    volume = "273",
    number = "5278",
    pages = "1073",
    year = "1996"
}
@article{Schuster:2006vxu,
    author = "Schuster, D. I. and others",
    title = "{Resolving photon number states in a superconducting circuit}",
    eprint = "cond-mat/0608693",
    archivePrefix = "arXiv",
    doi = "10.1038/nature05461",
    journal = "Nature",
    volume = "445",
    number = "7127",
    pages = "515--518",
    year = "2007"
}
@article{Gottesman:1998se,
    author = "Gottesman, Daniel",
    title = "{Fault tolerant quantum computation with higher dimensional systems}",
    eprint = "quant-ph/9802007",
    archivePrefix = "arXiv",
    reportNumber = "LA-UR-98-270, LA-UR 98-270",
    doi = "10.1016/S0960-0779(98)00218-5",
    journal = "Chaos Solitons Fractals",
    volume = "10",
    pages = "1749--1758",
    year = "1999"
}
@inproceedings{Kingma:2014vow,
    author = "Kingma, Diederik P. and Ba, Jimmy",
    title = "{Adam: A Method for Stochastic Optimization}",
    booktitle = "{International Conference on Learning Representations}",
    eprint = "1412.6980",
    archivePrefix = "arXiv",
    primaryClass = "cs.LG",
    month = "12",
    year = "2014"
}
@article{Crane:2024tlj,
    author = "Crane, Eleanor and others",
    title = "{Hybrid Oscillator-Qubit Quantum Processors: Simulating Fermions, Bosons, and Gauge Fields}",
    eprint = "2409.03747",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.1103/s5bn-z4jq",
    journal = "Phys. Rev. X",
    volume = "16",
    number = "4",
    pages = "041008",
    year = "2026"
}
@article{Liu:2024mbr,
    author = "Liu, Yuan and others",
    title = "{Hybrid Oscillator-Qubit Quantum Processors: Instruction Set Architectures, Abstract Machine Models, and Applications}",
    eprint = "2407.10381",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.1103/4rf7-9tfx",
    journal = "PRX Quantum",
    volume = "7",
    number = "1",
    pages = "010201",
    year = "2026"
}
@article{Gustafson:2021qbt,
    author = "Gustafson, Erik",
    title = "{Prospects for Simulating a Qudit Based Model of (1+1)d Scalar QED}",
    eprint = "2104.10136",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.1103/PhysRevD.103.114505",
    journal = "Phys. Rev. D",
    volume = "103",
    number = "11",
    pages = "114505",
    year = "2021"
}
@article{Popov:2023xft,
    author = "Popov, Pavel P. and Meth, Michael and Lewenstein, Maciej and Hauke, Philipp and Ringbauer, Martin and Zohar, Erez and Kasper, Valentin",
    title = "{Variational quantum simulation of U(1) lattice gauge theories with qudit systems}",
    eprint = "2307.15173",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.1103/PhysRevResearch.6.013202",
    journal = "Phys. Rev. Res.",
    volume = "6",
    number = "1",
    pages = "013202",
    year = "2024"
}
@article{Wang:2016rjg,
    author = "Wang, Chen and others",
    title = {{A Schr{\"o}dinger cat living in two boxes}},
    eprint = "1601.05505",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.1126/science.aaf2941",
    journal = "Science",
    volume = "352",
    number = "6289",
    pages = "aaf2941",
    year = "2016"
}
@article{Rosenblum:2017iut,
    author = "Rosenblum, Serge and others",
    title = "{A CNOT gate between multiphoton qubits encoded in two cavities}",
    eprint = "1709.05425",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.1038/s41467-018-03059-5",
    journal = "Nature Commun.",
    volume = "9",
    number = "1",
    pages = "652",
    year = "2018"
}
@article{Hoyer:1997qc,
    author = "Hoyer, Peter",
    title = "{Efficient quantum transforms}",
    eprint = "quant-ph/9702028",
    archivePrefix = "arXiv",
    month = "2",
    year = "1997"
}
@article{Creutz:1979zg,
    author = "Creutz, Michael and Jacobs, Laurence and Rebbi, Claudio",
    editor = "Julve, J. and Ram{\'o}n-Medrano, M.",
    title = "{Monte Carlo Study of Abelian Lattice Gauge Theories}",
    reportNumber = "BNL-26307",
    doi = "10.1103/PhysRevD.20.1915",
    journal = "Phys. Rev. D",
    volume = "20",
    pages = "1915",
    year = "1979"
}
@article{Bhanot:1981pj,
    author = "Bhanot, Gyan",
    title = "{SU(3) Lattice Gauge Theory in Four-dimensions With a Modified Wilson Action}",
    reportNumber = "Print-81-0779 (IAS,PRINCETON), BNL-30161",
    doi = "10.1016/0370-2693(82)91207-2",
    journal = "Phys. Lett. B",
    volume = "108",
    pages = "337--340",
    year = "1982"
}
@article{Ji:2022qvr,
    author = "Ji, Yao and Lamm, Henry and Zhu, Shuchen",
    collaboration = "NuQS",
    title = "{Gluon digitization via character expansion for quantum computers}",
    eprint = "2203.02330",
    archivePrefix = "arXiv",
    primaryClass = "hep-lat",
    reportNumber = "FERMILAB-PUB-21-496-T",
    doi = "10.1103/PhysRevD.107.114503",
    journal = "Phys. Rev. D",
    volume = "107",
    number = "11",
    pages = "114503",
    year = "2023"
}
@article{Alexandru:2019ozf,
    author = "Alexandru, Andrei and Bedaque, Paulo F. and Lamm, Henry and Lawrence, Scott",
    title = "{{\ensuremath{\sigma}} Models on Quantum Computers}",
    eprint = "1903.06577",
    archivePrefix = "arXiv",
    primaryClass = "hep-lat",
    doi = "10.1103/PhysRevLett.123.090501",
    journal = "Phys. Rev. Lett.",
    volume = "123",
    number = "9",
    pages = "090501",
    year = "2019"
}
@article{Davoudi:2022xmb,
    author = "Davoudi, Zohreh and Shaw, Alexander F. and Stryker, Jesse R.",
    title = "{General quantum algorithms for Hamiltonian simulation with applications to a non-Abelian lattice gauge theory}",
    eprint = "2212.14030",
    archivePrefix = "arXiv",
    primaryClass = "hep-lat",
    reportNumber = "UMD-PP-022-13, IQuS{\_}WKSHP@UW-22-001",
    doi = "10.22331/q-2023-12-20-1213",
    journal = "Quantum",
    volume = "7",
    pages = "1213",
    year = "2023"
}
@article{Kan:2021xfc,
    author = "Kan, Angus and Nam, Yunseong",
    title = "{Lattice Quantum Chromodynamics and Electrodynamics on a Universal Quantum Computer}",
    eprint = "2107.12769",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    month = "7",
    year = "2021"
}
@article{Heeres:2016ucv,
    author = "Heeres, Reinier W. and Reinhold, Philip and Ofek, Nissim and Frunzio, Luigi and Jiang, Liang and Devoret, Michel H. and Schoelkopf, Robert J.",
    title = "{Implementing a universal gate set on a logical qubit encoded in an oscillator}",
    eprint = "1608.02430",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.1038/s41467-017-00045-1",
    journal = "Nature Commun.",
    volume = "8",
    number = "1",
    pages = "94",
    year = "2017"
}
@article{Kueng:2016whe,
    author = "Kueng, Richard and Long, David M. and Doherty, Andrew C. and Flammia, Steven T.",
    title = "{Comparing Experiments to the Fault-Tolerance Threshold}",
    eprint = "1510.05653",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.1103/PhysRevLett.117.170502",
    journal = "Phys. Rev. Lett.",
    volume = "117",
    number = "17",
    pages = "170502",
    year = "2016"
}
@article{Nguyen:2023svc,
    author = "Nguyen, Long B. and Goss, Noah and Siva, Karthik and Kim, Yosep and Younis, Ed and Qing, Bingcheng and Hashim, Akel and Santiago, David I. and Siddiqi, Irfan",
    title = "{Empowering a qudit-based quantum processor by traversing the dual bosonic ladder}",
    eprint = "2312.17741",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.1038/s41467-024-51434-2",
    journal = "Nature Commun.",
    volume = "15",
    number = "1",
    pages = "7117",
    year = "2024"
}
@article{Blais:2020wjs,
    author = "Blais, Alexandre and Grimsmo, Arne L. and Girvin, S. M. and Wallraff, Andreas",
    title = "{Circuit quantum electrodynamics}",
    eprint = "2005.12667",
    archivePrefix = "arXiv",
    primaryClass = "quant-ph",
    doi = "10.1103/RevModPhys.93.025005",
    journal = "Rev. Mod. Phys.",
    volume = "93",
    number = "2",
    pages = "025005",
    year = "2021"
}
@article{Moore:2003icv,
    author = "Moore, Cristopher and Rockmore, Daniel and Russell, Alexander",
    title = "{Generic quantum Fourier transforms}",
    eprint = "quant-ph/0304064",
    archivePrefix = "arXiv",
    doi = "10.1145/1198513.1198525",
    journal = "ACM Trans. Algorithms",
    volume = "2",
    number = "4",
    pages = "707--723",
    year = "2006"
}
@inproceedings{Beals:1997stoc,
    author = "Beals, Robert",
    title = "{Quantum computation of Fourier transforms over symmetric groups}",
    booktitle = "{Proceedings of the 29th Annual ACM Symposium on Theory of Computing (STOC '97)}",
    publisher = "ACM",
    pages = "48--53",
    doi = "10.1145/258533.258548",
    year = "1997"
}
@article{Diaconis:1990jams,
    author = "Diaconis, Persi and Rockmore, Daniel",
    title = "{Efficient computation of the Fourier transform on finite groups}",
    doi = "10.1090/S0894-0347-1990-1030655-4",
    journal = "J. Amer. Math. Soc.",
    volume = "3",
    number = "2",
    pages = "297--332",
    year = "1990"
}
@article{Liu:1989lbfgs,
    author = "Liu, Dong C. and Nocedal, Jorge",
    title = "{On the limited memory BFGS method for large scale optimization}",
    doi = "10.1007/BF01589116",
    journal = "Math. Program.",
    volume = "45",
    pages = "503--528",
    year = "1989"
}
@article{Levenberg:1944qam,
    author = "Levenberg, Kenneth",
    title = "{A method for the solution of certain non-linear problems in least squares}",
    doi = "10.1090/qam/10666",
    journal = "Q. Appl. Math.",
    volume = "2",
    pages = "164--168",
    year = "1944"
}
@article{Marquardt:1963siam,
    author = "Marquardt, Donald W.",
    title = "{An algorithm for least-squares estimation of nonlinear parameters}",
    doi = "10.1137/0111030",
    journal = "J. Soc. Ind. Appl. Math.",
    volume = "11",
    number = "2",
    pages = "431--441",
    year = "1963"
}
@article{Pedersen:2007fid,
    author = "Pedersen, Line Hjortsh{\o}j and M{\o}ller, Niels Martin and M{\o}lmer, Klaus",
    title = "{Fidelity of quantum operations}",
    doi = "10.1016/j.physleta.2007.02.069",
    journal = "Phys. Lett. A",
    volume = "367",
    pages = "47--51",
    year = "2007"
}
@article{Wang:2008fock,
    author = "Wang, H. and Hofheinz, M. and Ansmann, M. and others",
    title = "{Measurement of the decay of Fock states in a superconducting quantum circuit}",
    eprint = "0808.3279",
    archivePrefix = "arXiv",
    primaryClass = "cond-mat.supr-con",
    doi = "10.1103/PhysRevLett.101.240401",
    journal = "Phys. Rev. Lett.",
    volume = "101",
    pages = "240401",
    year = "2008"
}
```

Notes: Kingma:2014vow, Job:2023huu, Kan:2021xfc and Hoyer:1997qc are arXiv-only on INSPIRE. Kingma is ICLR 2015 if a venue is wanted. Hand-written keys (Beals:1997stoc, Diaconis:1990jams, Liu:1989lbfgs, Levenberg:1944qam, Marquardt:1963siam, Pedersen:2007fid, Wang:2008fock) are not INSPIRE records; their metadata is from Crossref or the arXiv journal_ref. The Moore:2003icv block replaces the existing @misc and keeps the same key.

## (D) Claims that need a citation but have none
- **l.167, "Currently we are in the so called NISQ era"**. Fix: \cite{Preskill:2018jim}. Effort: easy.
- **l.225–239, generalized X_d, Z_d, H_d** defined without a source. Fix: \cite{Gottesman:1998se,Wang:2020ife}. Effort: easy.
- **l.240–248, SNAP and displacement definitions**. Only Kurkcuoglu is cited, and only for D(α)|0⟩ = |α⟩. Fix: \cite{Krastanov:2015rkt,Heeres:2015cnj} at the SNAP definition. Effort: easy.
- **l.254, "This requires an ancilla transmon dispersively coupled to both cavities, with cross-Kerr shifts large enough to resolve every pair (a,b)"**. Fix: \cite{Wang:2016rjg,Xu:2020erx} (shared transmon with χ to both cavities, joint-Fock-selective pulses). Effort: easy.
- **l.263, leakage-aware gate fidelity F = |Tr(U†PU_cP)|²/d²**. Fix: \cite{Pedersen:2007fid} or Kurkcuoglu:2024cfv if the same definition is used there. Effort: easy.
- **l.266, "Adam and L-BFGS optimizers"**. Fix: \cite{Kingma:2014vow,Liu:1989lbfgs}. Effort: easy.
- **l.268, "Levenberg–Marquardt optimizer"**. Fix: \cite{Levenberg:1944qam,Marquardt:1963siam}. Effort: easy.
- **l.269–276, ECD gate and unselective qubit rotation** defined without citation. Fix: \cite{Eickbusch:2021uod}. Effort: easy.
- **l.283–290, "strong generating set" g = ω^p C^q E^r V^s and the reordering relations EC = ωCE, VC = EV, VE = C²V**. These come from Gustafson:2024kym, which is currently cited only at l.395. Fix: \cite{Gustafson:2024kym} at l.283 and l.290. Effort: easy.
- **l.304, "The irreducible representations of Σ(36×3) are 14"** and the explicit 1d/3d/4d irreps (l.307–351). Fix: \cite{Grimus:2010ak,Gustafson:2024kym} at l.304. Effort: easy.
- **l.353–358, Kogut–Susskind Hamiltonian and the finite-group electric term H_E = Σ_γ(1−L_γ) over the 18 elements with Re Tr g = 1**. Fix: \cite{Kogut:1974ag} for H_KS, and \cite{Mariani:2023eix,Gustafson:2024kym} (or the source the group uses for the finite-group H_E) for the electric term. Effort: easy.
- **l.855, "The coupling χ/2 a†a σz splits the transmon transition into photon-number-resolved lines"**. Krastanov/Heeres are cited; add the primary observation \cite{Schuster:2006vxu}. Effort: easy.
- **l.858, "no SNAP gate has yet been run on an SRF cavity"**. This is a negative claim. Fix: "to our knowledge", plus \cite{Kim:2025ywx}, which states that SNAP must be "sufficiently longer than 2π/|χe|" and uses sideband ladders instead. Effort: easy.
- **l.860, "a Fock state |n⟩ decays at the rate n/T1"**. Fix: \cite{Wang:2008fock}. Effort: easy.
- **l.881 (and Fig. error_budget), the formula used to convert SNAP durations and coherence times into p** is not stated or cited. Fix: state it and cite Heeres:2015cnj for the transmon-decoherence estimate (see B, l.881). Effort: easy.
- **l.885, "Coherent errors of the pieces, of order √(1−F_i) in operator norm, can add in amplitude ... M times larger"**. Fix: \cite{Kueng:2016whe}. Effort: easy.
- **l.889, "The number of layers grows only logarithmically with 1/ε"**. This is our own result (Fig. cost_vs_eps). Optionally compare with Huang:2026nbs, who find a log(1/ε) prefactor for JC depth. No citation is strictly required. Effort: easy.

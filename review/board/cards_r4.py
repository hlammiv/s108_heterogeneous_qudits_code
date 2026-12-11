#!/usr/bin/env python3
"""Round-4 cards (PR-xx): proofread and consistency sweep of paper/main.tex.
Writes out_r4/<id>.json (board docs) and hunks_r4.json. Hunk files are relative to the s108_qudits root.
Checks each old text occurs exactly once in main.tex, that PR hunks don't overlap each other, and that they
don't overlap the pending cards' spans (MT-01, EN-01r2 from hunks.json).
Math checks behind the 'verified' cards: analysis/s108.py conventions (a = 9p+3q+r), scratch script reproduced in
each card's 'why'; FFT stage facts from analysis/uf_assembly_check.py."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
M = "paper/main.tex"
CARDS = []

def card(**k):
    k.setdefault("rev", 1); k.setdefault("state", "needs"); k.setdefault("flags", []); k.setdefault("answer", "")
    k["order"] = len(CARDS) + 1; CARDS.append(k)

def h(old, new, file=M):
    return {"file": file, "old": old, "new": new}

# ---------------------------------------------------------------- PR-01 intro + abstract (typos)
card(id="PR-01", kind="edit", chapter="Abstract and Sec. I Introduction", file=M,
     note="Typos and grammar in the abstract and the first two intro paragraphs. No citation or number changes.",
     why="Typos only: among → together with; barionic → baryonic; 'Such a Monte Carlo simulations'; stray period before \\cite; 'leaves' → 'lives'; 'they has'; 'Many work has'; 'throught'; 'with its discrete subgroup' → 'their'; missing space after '.' before 'In this work'.",
     hunks=[h("are realized for the 27-dimensional qudit among the 4-dimensional one.",
              "are realized on a 27-dimensional qudit together with a 4-dimensional one."),
            h("whenever are at finite barionic density in presence of chemical potential face the so called sign problem. Such a Monte Carlo simulations are needed because of a large amount of degrees of freedom which leaves on each link of the lattice. \\cite{",
              "at finite baryonic density, i.e.\\ in presence of a chemical potential, face the so called sign problem. Such Monte Carlo simulations are needed because of the large number of degrees of freedom which live on each link of the lattice~\\cite{"),
            h("and they has to be digitized~", "and they have to be digitized~"),
            h("replacing continuous gauge groups with its discrete subgroup", "replacing continuous gauge groups with their discrete subgroups"),
            h("Many work has been done in such a direction", "Much work has been done in such a direction"),
            h("Usually the real time trotterized evolution is done throught the following gates",
              "Usually the real time trotterized evolution is done through the following gates"),
            h("Kurkcuoglu:2025gik,Eickbusch:2021uod}.In this work we are interested",
              "Kurkcuoglu:2025gik,Eickbusch:2021uod}. In this work we are interested"),
            h("give $27\\times4=108$ states ~\\cite{", "give $27\\times4=108$ states~\\cite{")])

# ---------------------------------------------------------------- PR-02 Secs. II-III (typos in qudit/encoding sections)
card(id="PR-02", kind="edit", chapter="Secs. II Qudits and III Encoding", file=M,
     note="Typos: a d-level qudit lives in H^d (not the tensor power H^{⊗d}), 'add' → 'adds', a misplaced brace in the first reordering relation, a stray \\newline, a missing parenthesis in H_KS.",
     why="H^{⊗d} is the d-fold tensor product; the text two lines below already writes \\ket{j}∈H^d. Brace: as printed, V^{2s+t} sits inside the exponent of E. I checked the relation with the brace fixed for all s,t (V^{2s+t}C^q = C^{(1+s)q(1-t)}E^{t(1+s)q}V^{2s+t}) by hand from VC=EV, VE=C²V. The SNAP sentence hunk ends right before the EN-01r2 anchor ('the displacement creates…'), so they do not overlap.",
     hunks=[h("So it is a multilevel system or state which leaves in $ \\mathcal{H}^{\\otimes d} $ .",
              "So it is a multilevel system which lives in $ \\mathcal{H}^{d} $ ."),
            h("Here the SNAP gate add simply a phase to each level and it's a diagonal operator, ",
              "Here the SNAP gate simply adds a phase to each level and is a diagonal operator, "),
            h("E^{t(1+s)qV^{2s+t}} \\, , \\\\", "E^{t(1+s)q}V^{2s+t} \\, , \\\\"),
            h("eight 3d irreps and two 4d irreps. \n\\newline\n", "eight 3d irreps and two 4d irreps.\n"),
            h("e^{\\beta Tr(g_lh_l^{\\dagger}}\\ket{g_l}", "e^{\\beta Tr(g_lh_l^{\\dagger})}\\ket{g_l}")])

# ---------------------------------------------------------------- PR-03 Sec. IV Generalized gates (typos/notation)
card(id="PR-03", kind="edit", chapter="Sec. IV Generalized gates", file=M,
     note="Typos and notation in the definitions of the primitive gates: 'splitted', stray \\newline, \\mathfrak{U_{Tr}} (fraktur on the subscript), Re Tr written as italic letters, 'Fourier transform of a finite', \\sqrt{d}_\\rho, two sentence fragments.",
     why="Typos only. \\Re\\Tr matches the trace section. \\sqrt{d_\\rho} is what is meant (the subscript sits outside the root as printed).",
     hunks=[h("the final circuit optimization can be splitted into small manageable parts\\cite{Lamm:2019bik}. \\newline\nLet's define the G-register where $ \\ket{g} $ which belongs to such a register is identified with $ g \\in G  $ . One of the possible choices for primitive gates is inversion $ \\mathfrak{U}_{-1} $,multiplication $ \\mathfrak{U}_{\\times} $, trace $ \\mathfrak{U_{Tr}} $ and",
              "the final circuit optimization can be split into small manageable parts~\\cite{Lamm:2019bik}.\nLet us define the G-register, where a state $ \\ket{g} $ of the register is identified with $ g \\in G  $ . One of the possible choices for primitive gates is inversion $ \\mathfrak{U}_{-1} $, multiplication $ \\mathfrak{U}_{\\times} $, trace $ \\mathfrak{U}_{Tr} $ and"),
            h("=e^{i\\theta Re Tr \\, g}\\ket{g} ", "=e^{i\\theta \\Re\\Tr g}\\ket{g} "),
            h("Finally, the group Fourier transform $ \\mathfrak{U}_F $.\nThe Fourier transform of a finite is given by ",
              "Finally, we need the group Fourier transform $ \\mathfrak{U}_F $.\nThe Fourier transform of a function $f$ on a finite group $G$ is given by "),
            h("\\sqrt{d}_{\\rho} Tr(\\hat f(\\rho)", "\\sqrt{d_{\\rho}} Tr(\\hat f(\\rho)"),
            h("Knowing that the Fourier transform over a finite group G is given by",
              "The Fourier transform gate over a finite group G is then given by")])

# ---------------------------------------------------------------- PR-04 Sec. V A/B principal series (verified)
card(id="PR-04", kind="edit", chapter="Sec. V A-B Inverse: swaps and principal series", file=M, flags=["script"],
     note="The definition of the principal series has the quotient upside down and calls the factors simple, and g = ht is said to use G_1, which in the series given is Δ(54), not Δ(27). Plus grammar ('where rewritten', 'is on relying on').",
     why="VERIFIED. (1) With G_j ◁ G_{j-1} the quotient is G_{j-1}/G_j. (2) In {e}◁Z₃◁Δ(27)◁Δ(54)◁Σ(36×3) the factor Δ(27)/Z₃ ≅ Z₃×Z₃ (order 9, abelian) is not simple. All four factors are minimal normal (chief factors: Z₃, Z₃², Z₂, Z₂), which is the definition of a principal (chief) series. Also all G_j are normal in G, so '∀ j≥2' is too weak. (3) Numbering from G_0=G, G_1=Δ(54), so 'h∈G_1, t∈G/G_1' would give t∈Z₂. The text then takes h∈Δ(27), t=V^s∈Z₄ (index 4, Δ(27)=G_2). Rewritten with a generic normal subgroup N to keep the argument as is.",
     hunks=[h("given by the relation of the \\cite{Gustafson:2024kym}. ", "given by the relations of Ref.~\\cite{Gustafson:2024kym}. "),
            h("and the cycles themselves where rewritten", "and the cycles themselves were rewritten"),
            h("Another way to encode the inverse gate on qudits is on relying on the \nfinite series decomposition of the $ \\ds $.",
              "Another way to encode the inverse gate on qudits relies on the \nprincipal series decomposition of $ \\ds $."),
            h("with $ G_j \\triangleleft G \\, , \\forall j\\ge 2$\nand the quotient group $ G_j/G_{j-1} $ is a simple group.",
              "with $ G_j \\triangleleft G $ for all $j$,\nand each quotient group $ G_{j-1}/G_{j} $ is a minimal normal subgroup of $ G/G_j $."),
            h("with $ h \\in G_1 $ and $ t \\in G/G_1 $, where $ G_1 $ is the normal subgroup of G,",
              "with $ h \\in N $ and $ t \\in G/N $, where $ N $ is a normal subgroup of G,")])

# ---------------------------------------------------------------- PR-05 Sec. V B.1 conjugate subsubsection (verified)
card(id="PR-05", kind="edit", chapter="Sec. V B.1 The conjugate gate (cycle lists)", file=M, flags=["denis", "number", "script"],
     note="The cycle list for 𝔘_conj and both the formula and cycle list for the inverse map are wrong. The cycle list for 𝔘_conj⁻¹ is right.",
     why="VERIFIED numerically with analysis/s108.py matrices, a = 9p+3q+r, transpositions applied right to left (the convention that makes the printed 𝔘_conj⁻¹ list correct). "
         "(1) 𝔘_conj: h → VhV⁻¹ = (p+2qr, 2r, q) has six 4-cycles (1 6 2 3)(4 25 8 23)(5 13 7 17)(10 15 11 12)(14 22 16 26)(19 24 20 21), 18 transpositions. The printed (1,2)(4,5)…(25,26) is r ↔ 2r and does not match VhV⁻¹ or V⁻¹hV under any of the 6 digit orders, 0- or 1-based labels, either composition order, nor with V replaced by V* or Vᵀ. New list written in the style of the 𝔘_conj⁻¹ list and checked. "
         "(2) The inverse map ω^{-p-qr}C^{-q}E^{-r} is wrong on 12 of 27 elements; h⁻¹ = ω^{2p+qr}C^{2q}E^{2r} (as the text already says above and in Fig. uinv_d27). "
         "(3) The printed inverse cycles match exactly the wrong formula ω^{-p-qr}; the true h⁻¹ list is (1,2)(3,6)(4,17)(5,25)(7,23)(8,13)(9,18)(10,20)(11,19)(12,24)(14,16)(15,21)(22,26), still 13 transpositions (so TB-02's count of 13 at b=0 stands). "
         "Also U_{-1} → U^{-1}_{d=27} for consistent notation. Denis should confirm which list his swap-gate circuits used.",
     hunks=[h(" & (1,2)(4, 5)(7,8)(10,11)(13,14)(16,17)(19,20)(22,23)\\\\ \n & (25,26).\n",
              " & (1, 6)(6, 2)(2, 3)(4, 25)(25, 8)(8, 23)(5, 13)(13, 7)(7, 17)\\\\ \n & (10, 15)(15, 11)(11, 12)(14, 22)(22, 16)(16, 26)(19, 24) \\\\\n & (24, 20)(20, 21).\n"),
            h("\\omega^pC^qE^r \\rightarrow \\omega^{-p-q\\cdot r}C^{-q}E^{-r}", "\\omega^pC^qE^r \\rightarrow \\omega^{2p+q\\cdot r}C^{2q}E^{2r}"),
            h("     & (1, 2)(3, 6)(4, 26)(5, 16)(7, 14)(8, 22)(9, 18)(10, 20)(11, 19) \\\\\n  & (12, 24)(13, 17)(15, 21)(23, 25) \\\\\n",
              "     & (1, 2)(3, 6)(4, 17)(5, 25)(7, 23)(8, 13)(9, 18)(10, 20)(11, 19) \\\\\n  & (12, 24)(14, 16)(15, 21)(22, 26) \\\\\n"),
            h("So we have defined the generalized gates $ \\Uc $, $ \\Uc^{\\dagger}=\\Uc^{-1}  $ and $ U_{-1} $ all acting on the qudit of dimension 27.",
              "So we have defined the gates $ \\Uc $, $ \\Uc^{\\dagger}=\\Uc^{-1}  $ and $ U^{-1}_{d=27} $, all acting on the qudit of dimension 27.")])

# ---------------------------------------------------------------- PR-06 Sec. V C Other gates (duplicate + verified U_conj^-1 map)
_D6 = (HERE / "pr06_dup_old.tex").read_text()
card(id="PR-06", kind="edit", chapter="Sec. V C Other gates (swap-gate circuits)", file=M, flags=["script"],
     note="Remove the duplicated 𝔘_conj⁻¹ / U⁻¹ passage (second copy, 31 lines), fix the 𝔘_conj⁻¹ map, make the D_{(n0,n1,n2)} definition match how it is used, replace the undefined Ũ by 𝔘_conj, and fix grammar and stray \\newline.",
     why="(1) Lines 'We have also to implement…' to '…given by Fig. \\ref{fig:uinv_d27}.' repeat the passage just above almost verbatim. The first copy is kept. "
         "(2) VERIFIED: with input written ω^pC^rE^q (C-exponent r), 𝔘_conj⁻¹ = V⁻¹hV gives ω^{p+2qr}C^qE^{2r}. The printed RHS C^rE^{2q} is wrong on 18 of 27 elements, and the three steps that follow end at (p+2qr, q, 2r), i.e. C^qE^{2r}, so only the RHS changes. "
         "(3) As defined, D_{n0,n1,n2}|β⟩ = |n0β0 + …⟩ sets β0 to zero for D_{(0,2,0)}, but the next equation and the circuits use D_{(0,2,0)}|β0,β1,β2⟩ = |β0,2β1,β2⟩ and D_{(2,0,0)}, D_{(0,0,2)} (circ_uinv_d27). Added one sentence saying n_i = 0 leaves β_i unchanged, and dropped 'a kind of displacement gate', since D_{(n)} is a permutation and the letter D is already the displacement. "
         "(4) Ũ(p,q,r) is never used again; it is 𝔘_conj. (5) α_i ∈ F_3 for all three digits.",
     hunks=[h(_D6, ""),
            h("We can also rewrite the circuits described in the previous section. Let us suppose that\n\\begin{equation}\n    \\tilde U(p,q,r)=(p+2qr,2r,q) \\, ,",
              "We can also rewrite the circuits described in the previous section. Recall that the conjugation acts as\n\\begin{equation}\n    \\Uc:\\ (p,q,r)\\rightarrow(p+2qr,2r,q) \\, ,"),
            h("with $ \\alpha \\in F_{27} $ , $ \\theta \\in F_{27} $ and $ \\alpha_1 \\in F_3 $ .\n\\newline\nThen after have defined the so called partial swap gate",
              "with $ \\alpha \\in F_{27} $ , $ \\theta \\in F_{27} $ and $ \\alpha_i \\in F_3 $ .\nThen, after defining the so called partial swap gate"),
            h("    D_{n_0,n_1,n_2}\\ket{\\beta}=\\ket{n_0\\beta_0+n_1\\beta_1 \\theta+n_2\\beta_2 \\theta^2 }\n\\end{equation}\n",
              "    D_{n_0,n_1,n_2}\\ket{\\beta}=\\ket{n_0\\beta_0+n_1\\beta_1 \\theta+n_2\\beta_2 \\theta^2 }\n\\end{equation}\nwhere $n_i=0$ means that $\\beta_i$ is left unchanged.\n"),
            h("\\end{figure}\n\\newline\nwe have also to implement the $ \\Uc^{-1} $ and $ U^{-1} $.", "\\end{figure}\nwe have also to implement the $ \\Uc^{-1} $ and $ U^{-1}_{d=27} $."),
            h("  \\omega^{p}C^r E^{q} \\rightarrow  \\omega^{p+2qr}C^rE^{2q} \n\\end{equation}\nIt will be sufficient to do the operations in the following order, acting first with a kind of displacement gate $ D_{(0,2,0)} $",
              "  \\omega^{p}C^r E^{q} \\rightarrow  \\omega^{p+2qr}C^qE^{2r} \n\\end{equation}\nIt will be sufficient to do the operations in the following order, acting first with the gate $ D_{(0,2,0)} $"),
            h("The correct circuit is the following one, Fig.\\ref{fig:uconj_inv}.\n\\newline\n", "The circuit is shown in \\cref{fig:uconj_inv}.\n"),
            h("\\end{figure}\n\\newline\nFinally, the inverse one gate $ U^{-1} $ is given by", "\\end{figure}\nFinally, the inverse gate $ U^{-1}_{d=27} $ is given by"),
            h("The circuit with previously defined gates is given by Fig. \\ref{fig:uinv_d27}.", "The circuit with the previously defined gates is shown in \\cref{fig:uinv_d27}.")])

# ---------------------------------------------------------------- PR-07 Sec. VI multiplication (verified primes, stale U_conj^-1)
card(id="PR-07", kind="edit", chapter="Sec. VI The multiplication gate", file=M, flags=["figure", "script"],
     note="The d=27 product formula and the Fig. mult_d27 caption put the primes on the control, while the text above and Fig. mult_full use a as control and a′ as target. Also a stale 'implement it with 𝔘_conj⁻¹', a dangling sentence whose map was commented out, and stray \\newline.",
     why="VERIFIED on all 27×27 pairs (analysis/s108.py): h h′ = ω^pC^qE^r ω^{p′}C^{q′}E^{r′} = ω^{p+p′+rq′}C^{q+q′}E^{r+r′}. The printed h′·h formula is also right, but it multiplies the primed element from the left, i.e. treats g′ as the control, which contradicts '𝔘_× applies … multiplies |a′⟩ from the left by h (controlled by |a⟩)' and the Fig. mult_full caption ('|a⟩ as control and |a′⟩ as target'). So the formula and the Fig. mult_d27 caption are rewritten with a′ as target. circ_mult_d27.tex has symmetric two-wire boxes, so no figure change is needed, but check the wire labels against the new caption. "
         "The multiplication uses 𝔘_conj^b controlled by b, so 'We can implement it with 𝔘_conj⁻¹ as we previously have done' is stale. The 'have to write down the following map' sentence points at a map that is commented out. Its content is the Fig. mult_d27 caption. The sentence 'The control register |g⟩ is not changed.' (EN-01r2 anchor) is left untouched.",
     hunks=[h("we can evaluate all the X controlled gates acting on a subspaces of dimension 2 of a qudit.",
              "we can evaluate all the controlled X gates acting on a subspace of dimension 2 of a qudit."),
            h("\t\t\\newline\n\\begin{figure}[t]\n\\centering\n\\includegraphics{circ_mult_decomp}", "\\begin{figure}[t]\n\\centering\n\\includegraphics{circ_mult_decomp}"),
            h("\t\t\th'\\cdot h=  \\omega^{p'} C^{q'} E^{r'} \\omega^{p} C^{q}E^{r}= \\omega^{p+p'+r'q}C^{q+q'}E^{r+r'}",
              "\t\t\th\\cdot h'=  \\omega^{p} C^{q} E^{r} \\omega^{p'} C^{q'}E^{r'}= \\omega^{p+p'+rq'}C^{q+q'}E^{r+r'}"),
            h("The multiplication circuit is given by the following gates (if the qudit $ \\ket{b}  $ is in the first level). We can implement it with $ \\Uc^{-1} $ as we previously have done.",
              "The multiplication circuit is given by the following gates (if the qudit $ \\ket{b}  $ is in the first level). For $b\\neq0$ we first apply $ \\Uc^{b} $ to $\\ket{a'}_{27}$, as described above."),
            h("\\end{figure} Now about d=27 multiplication gate. We have to write down the following map",
              "\\end{figure} Now we turn to the d=27 multiplication gate. It realizes the map given in the caption of \\cref{fig:mult_d27}"),
            h("\t\tand the gates satisfying such condition are \\newline\n", "\t\tand the gates that realize it are shown there.\n"),
            h("$(p,q,r;p',q',r')\\to(p+p'+r'q,\\,q+q',\\,r+r';\\,p',q',r')$", "$(p,q,r;p',q',r')\\to(p,q,r;\\,p+p'+rq',\\,q+q',\\,r+r')$"),
            h("\\label{fig:mult_d27}\n\\end{figure}\n\t\t\\newline\n", "\\label{fig:mult_d27}\n\\end{figure}\n"),
            h("\\label{fig:mult_full}\n\\end{figure}\n\t\t\\newline\n", "\\label{fig:mult_full}\n\\end{figure}\n")])

# ---------------------------------------------------------------- PR-08 Sec. VIII Fourier transform (duplicate + verified controls)
_D8 = (HERE / "pr08_dup_old.tex").read_text()
card(id="PR-08", kind="edit", chapter="Sec. VIII The Fourier transform gate", file=M, flags=["script"],
     note="Remove the duplicated Δ(27) passage, fix the b-controls in T_Δ(54) and Φ_Δ(54), replace the Δ(27) 'whole transformation' (undefined χ, χ₂) by the stage product, and fix typos ('Fourier transfor', 'The let us', b1, missing |b⟩ kets, missing commas, |c⟩ for |C⟩).",
     why="(1) The text before \\subsection{Fourier transform of Δ(27)} repeats the subsection almost verbatim (the TeX already has a '% duplicated passage' comment). The subsection copy is kept. "
         "(2) VERIFIED with analysis/uf_assembly_check.py (corrected U_F block-diagonalizes all 108 L_g and R_g): T_Δ(54) and Φ_Δ(54) are controlled by b₁ (b∈{2,3}, the V² qubit in Fig. fft_delta54), and the r-swap in T_Δ(54) is controlled on p=0. Eq. for the r-swap writes C^{a_0,b_1} without the level, the second Φ_Δ(54) equation has b₂ (no such bit), and the third has b₀. The 'whole circuit' line below already writes C^{a_0^0,b_1} for all three. "
         "(3) χ and χ₂ are not defined anywhere. The stage product uses the names of Fig. fft_delta27 and sec:matrices, in the order of uf_assembly_check.build(). "
         "(4) \\texorpdfstring on the three subsection titles removes the hyperref 'Token not allowed in a PDF string' warnings from the build.",
     hunks=[h("\\newline \nIn order to realize the whole Fourier Transform we have to first start with its realization for the $ \\Delta(27) $ group which for the  qutrits $ \\ket{\\omega}\\ket{c}\\ket{E}$ looks like",
              "In order to realize the whole Fourier transform we have to first start with its realization for the $ \\Delta(27) $ group which for the  qutrits $ \\ket{\\omega}\\ket{C}\\ket{E}$ looks like"),
            h("We know actually how to realize Quantum Fourier Transform on qutrit + qubit register for $ \\ds $\\cite{Murairi:2024xpc}",
              "We already know how to realize the quantum Fourier transform on a qutrit + qubit register for $ \\ds $~\\cite{Murairi:2024xpc}"),
            h(_D8, "\\subsection{Fourier transform of \\texorpdfstring{$\\Delta(27)$}{Delta(27)}}\n"),
            h("So the whole transformation is given by $   \\ket{a_0,a_1,a_2} \\rightarrow $\n\\begin{align}\n   \\ket{H_3a_0, H_3^{\\dagger}(\\chi_2(H_3(\\chi(H_3 a_1)...} \\\\\\ket{...+H_3a_0 \\cdot a_2))+H_3a_0\\cdot H_3 a_2), H_3 a_2}\n\\end{align}\n",
              "So the whole transformation on $\\ket{a}_{27}$ is given by\n\\begin{equation}\n   FFT_{\\Delta(27)}=\\Phi_{\\Delta(27)}\\,DFT_{\\Delta(27)}\\,T_{\\Delta(27)}\\,FFT_{\\mathbb{Z}_3}\\,.\n\\end{equation}\n"),
            h("\\subsection{Fourier transform of $ \\Delta(54) $}", "\\subsection{Fourier transform of \\texorpdfstring{$\\Delta(54)$}{Delta(54)}}"),
            h("\\ket{a_0,a_1,C^{a_0,b_1}SWAP_{(1,2)}(a_2)}", "\\ket{a_0,a_1,C^{a_0^0,b_1}SWAP_{(1,2)}(a_2)}"),
            h("\\ket{a_0,C^{a_0^{0},b_2}Z_2 a_1, a_2}", "\\ket{a_0,C^{a_0^{0},b_1}Z_2 a_1, a_2}"),
            h("\\ket{a_0,a_1, C^{a_0^0,a_1^0,b_0}Z_2a_2}", "\\ket{a_0,a_1, C^{a_0^0,a_1^0,b_1}Z_2a_2}"),
            h("\\subsection{Fourier transfor of $\\ds$}", "\\subsection{Fourier transform of \\texorpdfstring{$\\ds$}{Sigma(36x3)}}"),
            h("The $ FFT_{\\Delta(54)} $ which is on the \nquheptacosadit and ququart register.\nThe let us define the twiddle operator",
              "We start from the $ FFT_{\\Delta(54)} $ on the \nquheptacosadit and ququart register.\nThen let us define the twiddle operator"),
            h("\\ket{a_0,C^{a_0^0,b_0}U[a_1,a_2]}\n", "\\ket{a_0,C^{a_0^0,b_0}U[a_1,a_2]}\\ket{b_0,b_1}\n"),
            h("\\ket{a_0,C^{a_0^1b_0}Va_1,a_2}\\ket{b_0,b_1}", "\\ket{a_0,C^{a_0^1,b_0}Va_1,a_2}\\ket{b_0,b_1}"),
            h("\\ket{a_0,C^{a_0^2,b_0}\\bar V a_1,a_2}\n", "\\ket{a_0,C^{a_0^2,b_0}\\bar V a_1,a_2}\\ket{b_0,b_1}\n"),
            h("\\ket{a_0,a_1,a_2}\\ket{b_0,b1}\\rightarrow", "\\ket{a_0,a_1,a_2}\\ket{b_0,b_1}\\rightarrow"),
            h("\\bar V[C^{a_0^1b_0}V[", "\\bar V[C^{a_0^1,b_0}V[")])

# ---------------------------------------------------------------- PR-09 Sec. X Gate-matrices (verified Phi_D54 register; Lambda(S))
card(id="PR-09", kind="edit", chapter="Sec. X Gate-matrices", file=M, flags=["script"],
     note="Φ_Δ(54) is said to act on |a⟩_4, T_Δ(27) is described via an undefined χ gate, and Λ(S) is listed as one of four controlled twiddle gates although it is a single-qudit phase on |b⟩_4. Plus 'adcting', 'costful', 'Snap', stray \\newline.",
     why="VERIFIED (analysis/uf_assembly_check.py): Φ_Δ(54) is a ±1 diagonal on the 27 levels of |a⟩ applied for b∈{2,3}, i.e. one SNAP on |a⟩_27 controlled by |b⟩_4 (|a⟩_4 does not exist). T_Δ(27) is the permutation q → q+pr of the levels of |a⟩_27, with no χ gate defined anywhere. Λ(S) = diag(1,1,1,i) on |b⟩_4 for every a (Sec. VIII and Fig. fft_sigma108 caption), so the twiddle has three controlled blocks plus one single-qudit phase. DFT_Δ(27) acts on r, which is a tensor product with H₃ as stated, unchanged. Cost claims ('most costly') are left as they are pending TB-03.",
     hunks=[h("so it's realizable with a Snap gate acting on $ \\ket{a}_{27} $.", "so it can be realized exactly with a SNAP gate acting on $ \\ket{a}_{27} $."),
            h("$ T_{\\Delta(27)} $ can also be realized with a $ \\chi $ gate defined above controlled by the so called $ p,r $  and it will be the most costful gate in terms of its decompositions in snap and displacement compared to the other.\n\\newline\n",
              "$ T_{\\Delta(27)} $ is the permutation $q\\rightarrow q+pr$ of the levels of $\\ket{a}_{27}$, and it will be the most costly gate in terms of its decomposition in SNAP and displacement gates compared to the others.\n"),
            h("the $ DFT$ gate is just adcting on $ \\ket{b}_4 $", "the $ DFT$ gate is just acting on $ \\ket{b}_4 $"),
            h("which means that it's one single Snap controlled gate acting on $ \\ket{a}_4 $. \n\\newline\n",
              "which means that it is one single SNAP gate on $ \\ket{a}_{27} $ controlled by the value of $ \\ket{b}_4 $.\n"),
            h("The more costful block of the $ FFT $ over $ \\Sigma(36\\times 3) $ is Twiddle gate, which is realized by 4 different controlled gate as in the Fig.\\ref{fig:fft_sigma108} $ \\Lambda(S) , \\Lambda(U), \\Lambda(V), \\Lambda(\\bar V) $.  Then the $ DFT $ and $ \\Phi $ blocks are just acting on register $ \\ket{b} $  and are very cheap in terms of Snap and Displacement.",
              "The most costly block of the $ FFT $ over $ \\Sigma(36\\times 3) $ is the twiddle gate, which is realized by the three controlled gates $ \\Lambda(U), \\Lambda(V), \\Lambda(\\bar V) $ and the single-qudit phase $ \\Lambda(S) $ on $ \\ket{b}_4 $, as in \\cref{fig:fft_sigma108}.  Then the $ DFT $ and $ \\Phi $ blocks are just acting on register $ \\ket{b} $  and are very cheap in terms of SNAP and displacement gates.")])

# ---------------------------------------------------------------- PR-10 Sec. XI Resource cost prose (typos/notation; numbers untouched)
card(id="PR-10", kind="edit", chapter="Sec. XI Resource cost (prose only)", file=M,
     note="Typos and notation in the resource prose: 'Let's us', 'resources cost', Σ(108), T_{Σ_(36×3)}, V⁻¹ for V̄, the multiplication pieces are controlled by |a⟩ (the text says a′), 'generealized', Snap, Fig.\\ref → \\cref. Table I and the 15063 total are NOT touched (TB-03).",
     why="Typos and consistency only. 'controlled by p, q, r of |a⟩' matches the Fig. infid_multiplication caption and Sec. VI (a is the control). Σ(108) is not the paper's name for the group (\\ds elsewhere). The twiddle pieces are U, V, V̄ in Fig. fft_sigma108.",
     hunks=[h("Let's us start to evaluate the resources cost of the generalized gates written before.",
              "Let us start to evaluate the resource cost of the generalized gates written before."),
            h("For the inverse generalized gate you can see the resources in the Fig.\\ref{fig:infid_inverse}. For the multiplication generalized gate we have used three different decomposition for the control on levels p,q,r of the 27 dimensional qudit $a'$,",
              "For the inverse generalized gate you can see the resources in \\cref{fig:infid_inverse}. For the multiplication generalized gate we have used three different decompositions for the control on the digits p,q,r of the 27 dimensional qudit $\\ket{a}_{27}$,"),
            h("we've used already in the inverse gate Fig.\\ref{fig:infid_multiplication}.", "we have used already in the inverse gate (\\cref{fig:infid_multiplication})."),
            h("$ \\Delta(27), \\Delta(54) $ and $ \\Sigma(108) $ in which", "$ \\Delta(27), \\Delta(54) $ and $ \\ds $ in which"),
            h("T_{\\Sigma_(36\\times 3)}:(U, V, V^{-1})$ (Fig.\\ref{fig:infid_fft_delta27},\\ref{fig:infid_fft_delta54},\\ref{fig:infid_fft_sigma108}).",
              "T_{\\ds}:(U, V, \\bar V)$ (\\cref{fig:infid_fft_delta27,fig:infid_fft_delta54,fig:infid_fft_sigma108})."),
            h("for a different value of infidelities and summing them up for the four generealized gates we were looking at we obtain the following results Tab.\\ref{tab:data}.",
              "for different values of the infidelity, and summing them up for the four generalized gates we obtain the results in \\cref{tab:data}."),
            h("Finally, we have estimated the total resources cost in terms of number of layers of Snap and Displacement gates.",
              "Finally, we have estimated the total resource cost in terms of number of layers of SNAP and displacement gates.")])

# ---------------------------------------------------------------- PR-11 Outlook (stale d=7 ancilla + typos)
card(id="PR-11", kind="edit", chapter="Sec. XII Outlook", file=M,
     note="The outlook still lists a d=7 qudit (the old trace ancilla, now gone). Typos: costructed, costful, Snap, stray \\newline. The 'most costly gate is the Fourier transform' claim is left as is, pending TB-03.",
     why="The trace gate is now four b-controlled SNAPs with no ancilla (Sec. VII, Fig. trace), so the register is d=27 and d=4 only. Note: with the current Table I, 𝔘_× (702) costs more than 𝔘_F (313) at 10⁻³ and less at 0.1 (154 vs 221), so the 'most costly' sentence has to be rechecked once TB-03 lands.",
     hunks=[h("on a register of qudits of dimension $d=27 $, $ d=4 $ and $ d=7 $ for the simulation",
              "on a register of qudits of dimension $d=27 $ and $ d=4 $ for the simulation"),
            h("and costructed some unitaries relative to subgates", "and constructed some unitaries relative to subgates"),
            h("which in our case are Snap and Displacement gates. The most costful gate is the Fourier Transform in our case, which is in agreement with other constructions.\n\\newline \n",
              "which in our case are SNAP and displacement gates. The most costly gate is the Fourier transform in our case, which is in agreement with other constructions.\n\n"),
            h("even if the circuit depth will be higher. \n\\newline\nIt will be also interesting to investigate on how to incorporate",
              "even if the circuit depth will be higher.\n\nIt will be also interesting to investigate how to incorporate")])

# ---------------------------------------------------------------- PR-12 Acknowledgments (Denis's Overleaf edit)
card(id="PR-12", kind="edit", chapter="Acknowledgments", file=M, flags=["denis"],
     note="Typos in the acknowledgment text merged from Overleaf (e2bc588): 118/20239, aknowledges, Re-silience.",
     why="The decree is no. 118/2023 (as before the merge). 'Re-silience' is a hyphenation artifact from a copied PDF. Denis should confirm the decree number.",
     hunks=[h("National Recovery and Re-silience Plan", "National Recovery and Resilience Plan"),
            h("Ministerial Decree no. 118/20239) and DB gratefully aknowledges SQMS", "Ministerial Decree no. 118/2023) and DB gratefully acknowledges SQMS")])

# ---------------------------------------------------------------- write and check
out = HERE / "out_r4"; out.mkdir(exist_ok=True)
text = (ROOT / M).read_text()
hunks = {}
spans = []
for c in CARDS:
    hs = c.pop("hunks", [])
    if hs:
        hunks[c["id"]] = hs
        c["current"] = "\n…\n".join(x["old"] for x in hs); c["proposed"] = "\n…\n".join(x["new"] for x in hs)
    for x in hs:
        assert x["file"] == M
        n = text.count(x["old"]); assert n == 1, (c["id"], n, x["old"][:70])
        i = text.index(x["old"]); spans.append((i, i + len(x["old"]), c["id"]))
    (out / f"{c['id']}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False))
# pending cards (not yet applied) from round 3
pend = json.loads((HERE / "hunks.json").read_text())
for pid in ("MT-01", "EN-01r2"):
    for x in pend.get(pid, []):
        n = text.count(x["old"]); assert n == 1, (pid, n)
        i = text.index(x["old"]); spans.append((i, i + len(x["old"]), pid))
spans.sort()
for a, b in zip(spans, spans[1:]):
    assert a[1] <= b[0], ("overlap", a[2], b[2], text[b[0]:b[0] + 60])
(HERE / "hunks_r4.json").write_text(json.dumps(hunks, indent=1, ensure_ascii=False))
print(len(CARDS), "cards;", sum(len(v) for v in hunks.values()), "hunks; all anchors unique, no overlaps (incl. MT-01, EN-01r2)")

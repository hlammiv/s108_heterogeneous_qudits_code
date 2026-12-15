r"""Round 24i: voice pass on paper/main.tex (Henry: many paragraphs are very long).
voicecheck before: verdict 'reads like him'; out of range: 13% sentences > 35 words (his 8%); 14 paragraphs > 130 words.
Cards split paragraphs and long sentences, remove the A-flags (semicolons, economics words), and reorder the p-estimate
paragraph so 'This gives p ~ 4.7e-2' follows the formula it refers to. No equation, number, citation, label or claim changed.
Independent of IV-03, MU-01, FT-01, IF-02 (no overlapping text; tested together)."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
src = sys.argv[1] if len(sys.argv) > 1 else "paper/main.tex"
tex = (ROOT / src).read_text(); H = {}
def rep(card, old, new):
    global tex
    assert tex.count(old) == 1, (card, old[:70]); tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))

# VP-01 intro: one 213-word paragraph -> three
rep("VP-01", "\n  One of these digitizations is the discrete subgroup approximation,",
             "\n\nOne of these digitizations is the discrete subgroup approximation,")
rep("VP-01", "\n   $\\ds$ is the smallest crystal-like subgroup of SU(3)",
             "\n\n$\\ds$ is the smallest crystal-like subgroup of SU(3)")
# VP-02 intro: 51-word sentence split; paragraph split before the compilation summary
rep("VP-02", r"Compared to these works, the new elements are the encoding on a $d=27$ and a $d=4$ qudit, the conjugation gate controlled by the $d=4$ qudit and compiled as one circuit with joint SNAP gates on two cavities, and the trace and phase gates as single joint SNAP gates without an ancilla. We compile every piece",
    r"Compared to these works, the new elements are the encoding on a $d=27$ and a $d=4$ qudit and the conjugation gate controlled by the $d=4$ qudit, which we compile as one circuit with joint SNAP gates on two cavities. In addition, the trace and phase gates are single joint SNAP gates without an ancilla." "\n\n" r"We compile every piece")
# VP-03 semicolons in Sec. IV
rep("VP-03", r"to resolve every pair $(a,b)$; we assume this throughout.", r"to resolve every pair $(a,b)$. We assume this throughout.")
rep("VP-03", r"$N+1$ SNAP gates; we count a displacement", r"$N+1$ SNAP gates. We count a displacement")
# VP-04 optimizer: 54-word sentence
rep("VP-04", r"of \cref{sec:fourier}, this stalls, and we instead optimize all $N$ layers at once",
             r"of \cref{sec:fourier}, this stalls. For these we instead optimize all $N$ layers at once")
# VP-05 LM paragraph (214 w): semicolon, split before the checks
rep("VP-05", r"compared with L-BFGS; for the multiplication piece controlled by $p$ at $N=76$, for example, from",
             r"compared with L-BFGS. For the multiplication piece controlled by $p$ at $N=76$, for example, it goes from")
rep("VP-05", "$3\\times10^{-9}$. We have checked the final circuits independently",
             "$3\\times10^{-9}$.\n\nWe have checked the final circuits independently")
# VP-06 multiplication: paragraph break before the d=27 part, math-mode d
rep("VP-06", r"multiplication for the qudits of d=4 and d=27. The first one can be implemented directly on the space of the qudit with d=4.",
             r"multiplication for the qudits of $d=4$ and $d=27$. The first one can be implemented directly on the space of the qudit with $d=4$.")
rep("VP-06", "\\end{figure} Now we turn to the d=27 multiplication gate.", "\\end{figure}\nNow we turn to the $d=27$ multiplication gate.")
# VP-07 economics word in the trace section
rep("VP-07", r"On a register of qubits a diagonal phase on all 108 elements is costly.",
             r"On a register of qubits a diagonal phase on all 108 elements requires many entangling gates.")
# VP-08 joint-SNAP paragraph (215 w)
rep("VP-08", r"in the same way as the SNAP layers of the joint $C\Uc$ circuit. In a cavity architecture",
             "in the same way as the SNAP layers of the joint $C\\Uc$ circuit.\n\nIn a cavity architecture")
rep("VP-08", r"the spectrum is more crowded and the drive power is larger, so a joint SNAP may take longer than a single-cavity SNAP, and we do not account for this.",
             r"the spectrum is more crowded and the drive power is larger. A joint SNAP may therefore take longer than a single-cavity SNAP, and we do not account for this.")
rep("VP-08", r"each of these gates costs four layers instead, and one Trotter step of a single plaquette with its four links requires 15 more layers.",
             r"each of these gates costs four layers instead. One Trotter step of a single plaquette with its four links then requires 15 more layers.")
# VP-09 Trotter-step paragraph (214 w)
rep("VP-09", r"each piece has a smaller infidelity than in \cref{tab:data}, and the step costs more than the sum",
             r"each piece has a smaller infidelity than in \cref{tab:data}. The step therefore costs more than the sum")
rep("VP-09", r"(1507, 1883, and 2161 layers). The plaquette term alone",
             "(1507, 1883, and 2161 layers).\n\nThe plaquette term alone")
# VP-10 hardware p paragraph (427 w): reorder so 'This gives' follows the formula; checks in their own paragraphs
i = tex.index(r"Present hardware is far from these values."); j = tex.index(r"The controlled pieces require the joint SNAP")
old = tex[i:j]
s = lambda a, b=None: old[old.index(a): (old.index(b) if b else len(old))]
A = s(r"Present hardware is far from these values.", r"We have checked the cavity term")
B = s(r"We have checked the cavity term", r"We have also checked how sensitive")
C = s(r"We have also checked how sensitive", r"This gives $p\approx4.7")
D = s(r"This gives $p\approx4.7", r"These estimates include photon loss only")
E = s(r"These estimates include photon loss only")
B_new = B.replace(r"We have checked the cavity term by simulating photon loss on five compiled circuits, $\Uc$ at $N=20$ and 24, $U^{-1}_{d=27}$ at $N=30$, and the multiplication piece controlled by $p$ at $N=24$ and 44, with the exact amplitude-damping channel acting during each layer of duration $t_L$.",
                  r"We have checked the cavity term by simulating photon loss on five compiled circuits, with the exact amplitude-damping channel acting during each layer of duration $t_L$. The circuits are $\Uc$ at $N=20$ and 24, $U^{-1}_{d=27}$ at $N=30$, and the multiplication piece controlled by $p$ at $N=24$ and 44.")
assert B_new != B
new = A + D.rstrip() + "\n\n" + B_new.rstrip() + "\n\n" + E.rstrip() + "\n\n" + C.rstrip() + "\n\n"
rep("VP-10", old, new)
# VP-11 controlled-pieces paragraph (402 w): three paragraphs, two long sentences, economics word
rep("VP-11", r"and we expect the duration to be set by the smallest line spacing. The pieces of $\mathfrak{U}_\times$",
             "and we expect the duration to be set by the smallest line spacing.\n\nThe pieces of $\\mathfrak{U}_\\times$")
rep("VP-11", r"in the same way as $C\Uc$, whose joint circuit is only two layers deeper than the circuit of $\Uc$ alone",
             r"in the same way as $C\Uc$. The joint circuit of $C\Uc$ is only two layers deeper than the circuit of $\Uc$ alone")
rep("VP-11", r"can then be the same as for a SNAP gate on one cavity, but the pulse has about 27 times as many tones,",
             r"can then be the same as for a SNAP gate on one cavity. The pulse, however, has about 27 times as many tones,")
rep("VP-11", r"grow accordingly. We have compiled one of these joint circuits,",
             "grow accordingly.\n\nWe have compiled one of these joint circuits,")
rep("VP-11", r"such as mapping the control digit onto the ancilla transmon, is cheaper, is left for future work.",
             r"such as mapping the control digit onto the ancilla transmon, needs fewer layers, is left for future work.")
rep("VP-11", r"(22 versus 20 layers at $\mathcal{I}\le10^{-3}$). This joint SNAP must resolve",
             "(22 versus 20 layers at $\\mathcal{I}\\le10^{-3}$).\n\nThis joint SNAP must resolve")
rep("VP-13", r"In this section we construct it on the register of qudits with $ d=27 $ and $ d=4 $." "\n" r"In order to realize the whole Fourier transform,",
             r"In this section we construct it on the register of qudits with $ d=27 $ and $ d=4 $." "\n\n" r"In order to realize the whole Fourier transform,")
# VP-12 outlook first paragraph (186 w)
rep("VP-12", r"construction of Ref.~\cite{Murairi:2024xpc}. We have then compiled every piece",
             "construction of Ref.~\\cite{Murairi:2024xpc}.\n\nWe have then compiled every piece")
json.dump(H, open(ROOT / "review/board/hunks_r24i.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r24i_preview.tex").write_text(tex)
print({k: len(v) for k, v in H.items()})
# VP-14 orphans/runts (orphans.py on the build with all round-24 cards)
H2 = {}
rep("VP-14", "\\begin{document} \n", "\\begin{document} \n% revtex keeps the real club/widow penalties in \\clubpenalty@ltx etc. (revtex4-2.cls, set@linepenalties)\n\\makeatletter\\def\\clubpenalty@ltx{10000}\\def\\widowpenalty@ltx{10000}\\def\\displaywidowpenalty@ltx{10000}\\makeatother\n")
rep("VP-14", r"and $\mathfrak{U}_{Tr}$ acts in the group-element basis.", r"and $\mathfrak{U}_{Tr}$ acts in the group-element~\mbox{basis}.")
rep("VP-14", r"which should read $\lambda_1=24$ and $\lambda_2=12$.", r"which should read $\lambda_1=24$ and \mbox{$\lambda_2=12$}.")
rep("VP-14", r"drafting, and editorial review.", r"drafting, and editorial~\mbox{review}.")
json.dump(H, open(ROOT / "review/board/hunks_r24i.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r24i_preview.tex").write_text(tex)
print("VP-14", len(H["VP-14"]))

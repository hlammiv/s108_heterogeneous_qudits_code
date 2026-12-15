r"""Round 27: Henry's marks on main_draft pp. 5-7 (archived annotated/main_draft_r27.pdf), on paper commit fd986a1.
CP-01: Fig. 2 caption: struck the group-by-group explanation and '(as one joint circuit)'; note 'U_conj = u^-1 u^2 u' at
       'the conjugation' -> name the conjugation by its three blocks. 'separately' dropped (the blocks are compiled jointly).
FF-01: Sec. VIII: subsection headings A-C struck, 'write these sections so they flow as one passage, but still separate
       paragraphs' -> headings removed, opening sentences of the Delta(54) and Sigma paragraphs rewritten as transitions."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text(); H = {}
def rep(card, old, new):
    global tex
    assert tex.count(old) == 1, (card, old[:70]); tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))
rep("CP-01",
 r"The first group is $U^{-1}_{d=27}=M_2\,M_1\,A_0\,M_0$ on $\ket{a}$. The next three groups form the conjugation $\sum_b\ket{b}\bra{b}\otimes\Uc^{-b}$ of \cref{eq:cuconj}. A black disc with value $v$ applies its gate only when $\ket{b}_4$ is in level $v$, so $b=1$ applies $\Uc^{-1}=A_0\,S_{12}\,M_1$, $b=2$ applies $\Uc^{2}=M_1\,M_2$, and $b=3$ applies $\Uc=A_0\,M_1\,S_{12}$. The last group is $U^{-1}_{d=4}=X^{(2)}_{(1,3)}$ on $\ket{b}$. We compile $U^{-1}_{d=27}$, the conjugation (as one joint circuit), and $U^{-1}_{d=4}$ separately, and their costs",
 r"A black disc with value $v$ applies its gate only when $\ket{b}_4$ is in level $v$. We compile $U^{-1}_{d=27}$, the conjugation $\Uc^{-1}$, $\Uc^{2}$, $\Uc$, and $U^{-1}_{d=4}$, and their costs")
rep("FF-01", "\\subsection{Fourier transform of \\texorpdfstring{$\\Delta(27)$}{Delta(27)}}\n", "\n")
rep("FF-01", "\\subsection{Fourier transform of \\texorpdfstring{$\\Delta(54)$}{Delta(54)}}\n" r"We now focus on the FFT for the finite group $ \Delta(54) $. The FFT on the qutrit and qubit register is given in Ref.~\cite{Murairi:2024xpc}, and its stages",
    "\n" r"The next step is the FFT for $\Delta(54)$. Its circuit on the qutrit and qubit register is given in Ref.~\cite{Murairi:2024xpc}, and its stages")
rep("FF-01", "\\subsection{Fourier transform of \\texorpdfstring{$\\ds$}{Sigma(36x3)}}\n", "\n")
rep("FF-01", r"We start from the FFT on $\Delta(54)$ on the quheptacosadit and ququart register, and",
             r"Finally, the FFT for $\ds$ starts from the FFT on $\Delta(54)$ on the quheptacosadit and ququart register, and")
json.dump(H, open(ROOT / "review/board/hunks_r27.json", "w"), indent=1, ensure_ascii=False)
print({k: len(v) for k, v in H.items()})

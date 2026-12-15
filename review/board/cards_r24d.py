r"""Round 24d (Henry's questions on the inverse gate):
IV-01: Fig. inverse_full: U^-1_{d=4} drawn as the single swap X^(2)_(1,3) inside a gate group labeled U^-1_{d=4}; text says so.
IV-02: define the b-controlled conjugation explicitly, sum_b |b><b| (x) Uc^{-b} = 1, Uc^-1, Uc^2, Uc for b = 0..3, and name the
       joint circuit C Uc = sum_b |b><b| (x) Uc^b used by U_x and (inverted) by U_-1.
Checked with explicit 3x3 matrices on all 108 elements: U^-1_27, then Uc^{-b} controlled by b, then b -> -b gives g^-1;
Uc = V h V^-1; Uc^2 (p,q,r) = (p,2q,2r).  On top of paper commit ff08a7f; independent of PT-01r3 (no overlap, tested)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text(); H = {}
def rep(card, old, new):
    global tex
    assert tex.count(old) == 1, (card, old[:70]); tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))
rep("IV-01", r"and $t\to t^{-1}$ is the permutation $b\to-b \bmod 4$ of $\ket{b}_4$.",
    r"and $t\to t^{-1}$ is the permutation $b\to-b \bmod 4$ of $\ket{b}_4$, which is the single swap $U^{-1}_{d=4}=X^{(2)}_{(1,3)}$.")
rep("IV-01", r"conjugation of $\ket{a}$ controlled by $\ket{b}$, and $U^{-1}_{d=4}$ on $\ket{b}$;",
    r"the conjugation $\sum_b\ket{b}\bra{b}\otimes\Uc^{-b}$ of \cref{eq:cuconj}, and $U^{-1}_{d=4}=X^{(2)}_{(1,3)}$ on $\ket{b}$;")
rep("IV-02", r"Since the conjugation is a homomorphism, $\Uct{V^k}=\Uc^{k}$, and with $V^4=1$ only $k$ modulo 4 is relevant.",
    r"Since the conjugation is a homomorphism, $\Uct{V^k}=\Uc^{k}$, and with $V^4=1$ only $k$ modulo 4 is relevant." "\n"
    r"For $g=hV^b$ the inverse therefore needs $\Uc^{-b}$ on $\ket{a}_{27}$, with the power set by the value of $\ket{b}_4$," "\n"
    r"\begin{align}" "\n"
    r"    \sum_{b=0}^{3}\ket{b}\bra{b}\otimes\Uc^{-b}={}&\ket{0}\bra{0}\otimes\mathbb{1}+\ket{1}\bra{1}\otimes\Uc^{-1}\nonumber\\" "\n"
    r"    &+\ket{2}\bra{2}\otimes\Uc^{2}+\ket{3}\bra{3}\otimes\Uc\,," "\n"
    r"    \label{eq:cuconj}" "\n" r"\end{align}" "\n"
    r"where we used $\Uc^{-2}=\Uc^{2}$ and $\Uc^{-3}=\Uc$, and $\Uc^2$ maps $(p,q,r)\to(p,2q,2r)$. This is the inverse of $C\Uc\equiv\sum_b\ket{b}\bra{b}\otimes\Uc^{b}$, which the multiplication gate uses (\cref{sec:mult}). We compile $C\Uc$ as one circuit in which the four blocks share the displacements and the joint SNAP of \cref{eq:joint_snap} applies the phases of each block.")
json.dump(H, open(ROOT / "review/board/hunks_r24d.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r24d_preview.tex").write_text(tex)
s = (ROOT / "circuits/circ_inverse_full.tex").read_text()
for a, b in [("(ORDER TO BE CHECKED)", "(order checked with explicit matrices on all 108 elements, review/board/cards_r24d.py)"),
             (r"\gate[style={fill=blugrn!30}]{U^{-1}_{d=4}} &",
              r"\gate[style={fill=blugrn!30}]{X^{(2)}_{(1,3)}}\gategroup[1,steps=1,style={grp=blugrn},background,label style={grplbl,label position=below,anchor=north,yshift=-0.1cm}]{$U^{-1}_{d=4}$} &")]:
    assert s.count(a) == 1, a; s = s.replace(a, b)
(ROOT / "review/board/r24d_circuits/circ_inverse_full.tex").write_text(s)
print({k: len(v) for k, v in H.items()})

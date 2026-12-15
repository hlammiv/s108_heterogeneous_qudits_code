r"""Round 24f (Henry: Fig. 2 as one circuit; Figs. 6 and 9 inconsistent):
IV-03: Fig. inverse_full drawn as one circuit in the digit gates: U^-1_{d=27} = M_2 M_1 A_0 M_0 in a gate group, the
       conjugation sum_b |b><b| x Uc^{-b} as three value-controlled groups (Uc^-1 = A_0 S_12 M_1, Uc^2 = M_1 M_2, Uc = A_0 M_1 S_12),
       and a white X^(2)_(1,3) in the U^-1_{d=4} group. Figs. uconj_inv and uinv_d27 removed; figure stays in place
       (cited before Fig. uconj), as figure*.  Source review/board/r24f_circuits/circ_inverse_full.tex.
MU-01: Figs. mult_decomp and mult_full merged into one figure with value controls and the names U_x^(27), U_x^(4) = SUM,
       also used in the captions of Figs. sum_d4 and mult_d27.  Source review/board/r24f_circuits/circ_mult_decomp.tex.
Gate orders: circuit left to right = operator product right to left; checked against the products in cards_r24c.py.
On top of paper commit 2e035a8; IV-03 then MU-01."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text(); H = {}
def rep(card, old, new):
    global tex
    assert tex.count(old) == 1, (card, old[:70]); tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))

old_fig2 = (r"\begin{figure}[t]" "\n" r"\centering" "\n" r"\includegraphics{circ_inverse_full}" "\n"
  r"\caption{Generalized inverse gate $\mathfrak{U}_{-1}$ on $\ket{a}_{27}\ket{b}_4$: $U^{-1}_{d=27}$ on $\ket{a}$, the conjugation $\sum_b\ket{b}\bra{b}\otimes\Uc^{-b}$ of \cref{eq:cuconj}, and $U^{-1}_{d=4}=X^{(2)}_{(1,3)}$ on $\ket{b}$; their compiled costs add up to the $\mathfrak{U}_{-1}$ row of \cref{tab:data}.}" "\n"
  r"\label{fig:inverse_full}" "\n" r"\end{figure}" "\n")
new_fig2 = (r"\begin{figure*}[t]" "\n" r"\centering" "\n" r"\includegraphics{circ_inverse_full}" "\n"
  r"\caption{Generalized inverse gate $\mathfrak{U}_{-1}$ on $\ket{a}_{27}\ket{b}_4$, written with the digit gates of \cref{eq:pt}. "
  r"The first group is $U^{-1}_{d=27}=M_2\,M_1\,A_0\,M_0$ on $\ket{a}$. "
  r"The next three groups form the conjugation $\sum_b\ket{b}\bra{b}\otimes\Uc^{-b}$ of \cref{eq:cuconj}. "
  r"A black disc with value $v$ applies its gate only when $\ket{b}_4$ is in level $v$, so $b=1$ applies $\Uc^{-1}=A_0\,S_{12}\,M_1$, $b=2$ applies $\Uc^{2}=M_1\,M_2$, and $b=3$ applies $\Uc=A_0\,M_1\,S_{12}$. "
  r"The last group is $U^{-1}_{d=4}=X^{(2)}_{(1,3)}$ on $\ket{b}$. "
  r"We compile $U^{-1}_{d=27}$, the conjugation (as one joint circuit), and $U^{-1}_{d=4}$ separately, and their costs add up to the $\mathfrak{U}_{-1}$ row of \cref{tab:data}.}" "\n"
  r"\label{fig:inverse_full}" "\n" r"\end{figure*}" "\n")
rep("IV-03", old_fig2, new_fig2)
rep("IV-03", r"which realizes $(p,q,r)\to(p+2qr,r,2q)$ (\cref{fig:uconj_inv})." "\n"
  r"\begin{figure}[t]" "\n" r"\centering" "\n" r"\includegraphics{circ_uconj_inv}" "\n"
  r"\caption{Circuit for $\Uc^{-1}$ on $\ket{a}_{27}$. }" "\n" r"\label{fig:uconj_inv}" "\n" r"\end{figure}" "\n",
  r"which realizes $(p,q,r)\to(p+2qr,r,2q)$ (the $b=1$ group of \cref{fig:inverse_full})." "\n")
rep("IV-03", r"so that it adds $qr$ rather than $2qr$ (\cref{fig:uinv_d27})." "\n"
  r"\begin{figure}[t]" "\n" r"\centering" "\n" r"\includegraphics{circ_uinv_d27}" "\n"
  r"\caption{Circuit for the inverse $U^{-1}_{d=27}$ on $\ket{a}_{27}$, realizing $\omega^pC^qE^r\to\omega^{2p+qr}C^{2q}E^{2r}$. }" "\n"
  r"\label{fig:uinv_d27}" "\n" r"\end{figure}" "\n",
  r"so that it adds $qr$ rather than $2qr$ (the first group of \cref{fig:inverse_full})." "\n")

rep("MU-01", r"The control register $\ket{g}$ is not changed.",
             r"The control register $\ket{g}$ is not changed (\cref{fig:mult_decomp}).")
rep("MU-01", r"\caption{Multiplication $\ket{g}\ket{g'}\to\ket{g}\ket{gg'}$ for $g=(a,b)$ and $g'=(a',b')$ using the conjugation trick: $\Uc^{b}$ on $\ket{a'}$ controlled by $\ket{b}$, followed by register-controlled multiplications $\mathfrak{U}_\times$ on each qudit.}",
  r"\caption{Multiplication gate $\mathfrak{U}_\times\ket{g}\ket{g'}=\ket{g}\ket{gg'}$ for $g=(a,b)$ and $g'=(a',b')$. "
  r"The first group is $\sum_b\ket{b}\bra{b}\otimes\Uc^{b}$ on $\ket{a'}$, with value controls on $\ket{b}_4$ as in \cref{fig:inverse_full}. "
  r"It is followed by $\mathfrak{U}_\times^{(27)}$ of \cref{fig:mult_d27} on $\ket{a'}$ controlled by $\ket{a}$, and by $\mathfrak{U}_\times^{(4)}=\mathrm{SUM}$ of \cref{fig:sum_d4} on $\ket{b'}$ controlled by $\ket{b}$.}")
rep("MU-01", r"we have constructed the multiplication gate for d=4.", r"we have constructed the multiplication gate for $d=4$ (\cref{fig:sum_d4}).")
rep("MU-01", r"\caption{Multiplication on the $d=4$ qudit, $\mathrm{SUM}\ket{b}\ket{b'}=\ket{b}\ket{b+b'}$.}",
             r"\caption{Multiplication $\mathfrak{U}_\times^{(4)}=\mathrm{SUM}$ on the $d=4$ qudits, $\mathrm{SUM}\ket{b}\ket{b'}=\ket{b}\ket{b+b'}$.}")
rep("MU-01", r"\caption{Multiplication on the $d=27$ qudits, $(p,q,r;p',q',r')",
             r"\caption{Multiplication $\mathfrak{U}_\times^{(27)}$ on the $d=27$ qudits, $(p,q,r;p',q',r')")
i = tex.index(r"\includegraphics[width=\linewidth]{circ_mult_full}")
a = tex.rindex(r"\begin{figure}[t]", 0, i); b = tex.index(r"\end{figure}", i) + len(r"\end{figure}") + 1
rep("MU-01", tex[a:b], "")
json.dump(H, open(ROOT / "review/board/hunks_r24f.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r24f_preview.tex").write_text(tex)
print({k: len(v) for k, v in H.items()})

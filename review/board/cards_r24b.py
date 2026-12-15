r"""Round 24b: rev 2 of HE-01 (operator form with kets and bras) and TS-01 (say how the permutations are fixed:
a = 9p+3q+r and Eq. three_maps reproduce the three cycle lists exactly, checked), on top of paper commit 40d2b8b.
PT-01 rev 2 is a question (notation options), no hunks.  Run from s108_qudits -> hunks_r24b.json"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text(); H = {}
def rep(card, old, new):
    global tex
    assert tex.count(old) == 1, (card, old[:60]); tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))
rep("HE-01r2", r"&+\beta_E\sum_l H_{E,l} \, , " "\n" r"\end{align}" "\n" r"where $\beta_B$ and $\beta_E$ are the magnetic and electric couplings, and the electric term on link $l$ is $H_E=\sum_{\gamma\in\Gamma}(1-L_\gamma)$~\cite{Mariani:2023eix,Gustafson:2024kym}, with $L_\gamma\ket{g}=\ket{\gamma g}$ and $\Gamma$",
    r"&+\beta_E\sum_l H_{E,l} \, , \nonumber\\" "\n" r"H_{E,l}=&\sum_{\gamma\in\Gamma}\sum_{g\in\ds}\big(\ket{g}\bra{g}-\ket{\gamma g}\bra{g}\big)_l\, ," "\n" r"\end{align}" "\n" r"where $\beta_B$ and $\beta_E$ are the magnetic and electric couplings, the subscript $l$ denotes the link on which the electric term acts~\cite{Mariani:2023eix,Gustafson:2024kym}, and $\Gamma$")
a = tex.index(r"After decomposing the map into cycles"); b = tex.index(r"\begin{figure}[t]" "\n" r"\centering" "\n" r"\includegraphics{circ_inverse_full}")
rep("TS-01r2", tex[a:b], r"With the levels labeled $a=9p+3q+r$, \cref{eq:three_maps} fixes each of these permutations level by level. $\Uc$ and $\Uc^{-1}$ each consist of six four-cycles and fix the three levels $a=0$, 9, and 18 of the center $\omega^p$, and $U^{-1}_{d=27}$ consists of 13 transpositions and fixes only $a=0$." "\n")
json.dump(H, open(ROOT / "review/board/hunks_r24b.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r24b_preview.tex").write_text(tex); print({k: len(v) for k, v in H.items()})

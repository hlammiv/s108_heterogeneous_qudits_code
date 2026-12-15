r"""Round 25: Henry's annotations on main_draft.pdf p. 9 (archived review/board/annotated/main_draft_r25.pdf).
TB-06: 'Table instead of text?' on the Trotter-step paragraphs -> Table tab:trotter (numbers from
       analysis/resources/derive_costs.out sec. 10; each entry has its own budget eps), text keeps the rule and the conclusions.
TS-11: 'therefore' struck, 'thus' written: 'The SNAP gate thus sets the duration of a layer.'
On top of paper main.tex after IF-02, VP-01..14, RF-01."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text(); H = {}
def rep(card, old, new):
    global tex
    assert tex.count(old) == 1, (card, old[:70]); tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))
old = tex[tex.index(r"Distributing the budget $\epsilon$ over all the compiled pieces of the step"):tex.index(r"The cost grows slowly as $\epsilon$ decreases")]
rep("TB-06", old,
 r"We distribute the budget $\epsilon$ over all the compiled pieces of the step with the same rule. \Cref{tab:trotter} lists the resulting number of layers, together with the plaquette term and one link alone and the cost per site of a periodic lattice in 2+1 dimensions, with two links and one plaquette per site (see also \cref{fig:cost_vs_eps}). Since the budget is now shared by all pieces of the step, each piece has a smaller infidelity than in \cref{tab:data}. The step therefore costs more than the sum of the rows of \cref{tab:data}, which is the last row of \cref{tab:trotter}." "\n"
 r"\begin{table}[t]" "\n"
 r"\caption{Number of layers of one Trotter step and of its parts, with the budget $\epsilon$ distributed over the compiled pieces of each entry. The last row is the sum of the rows of \cref{tab:data}.}" "\n"
 r"\label{tab:trotter}" "\n" r"\begin{tabular}{lccc}" "\n" r"\hline\hline" "\n"
 r" & $\epsilon=0.1$ & $\epsilon=0.01$ & $\epsilon=0.001$\\ \hline" "\n"
 r"plaquette with four links & 1941 & 2220 & 2455\\" "\n"
 r"plaquette term alone & 1153 & 1329 & 1494\\" "\n"
 r"one link & 160 & 186 & 213\\" "\n"
 r"per site, 2+1 dimensions & 1545 & 1772 & 1974\\" "\n"
 r"sum of \cref{tab:data} & 1507 & 1883 & 2161\\" "\n"
 r"\hline\hline" "\n" r"\end{tabular}" "\n" r"\end{table}" "\n\n")
rep("TS-11", r"The SNAP gate therefore sets the duration of a layer.", r"The SNAP gate thus sets the duration of a layer.")
json.dump(H, open(ROOT / "review/board/hunks_r25.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r25_preview.tex").write_text(tex)
print({k: len(v) for k, v in H.items()})

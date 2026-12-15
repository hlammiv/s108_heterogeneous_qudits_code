r"""Round 24h (Henry: Fig. 15 caption too long; shorter name for the last series, less white space on top):
IF-02: legend labels without 'on |a>_27' etc., the joint series as C U_conj (defined after Eq. cuconj), ytop 1e4 -> 10,
       height 2.7 -> 2.4 in, legend in two columns (review/board/r24h_plots/fig_inverse_generalized.py); caption cut to three sentences."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text(); H = {}
def rep(card, old, new):
    global tex
    assert tex.count(old) == 1, (card, old[:70]); tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))
rep("IF-02", r"\caption{Circuit infidelity versus number of SNAP--displacement layers for the pieces of the generalized inverse gate: $\Uc$ and $U^{-1}_{d=27}$ on $\ket{a}_{27}$, $U^{-1}_{d=4}$ on $\ket{b}_4$, and $\sum_b\ket{b}\bra{b}\otimes\Uc^{b}$ compiled as a single circuit whose SNAP phases depend on $b$ (fidelity over all 108 states). The inverse gate uses this circuit inverted, $\sum_b\ket{b}\bra{b}\otimes\Uc^{-b}$, which has the same depth and fidelity; the multiplication gate uses it as it is. This joint circuit is shown up to $N=32$. Deeper circuits did not converge within our optimization time and stay at $\mathcal{I}\gtrsim7\times10^{-8}$.}",
    r"\caption{Infidelity of the pieces of the inverse gate: $\Uc$ and $U^{-1}_{d=27}$ on $\ket{a}_{27}$, $U^{-1}_{d=4}$ on $\ket{b}_4$, and the joint circuit $C\Uc$ defined below \cref{eq:cuconj}, with $\mathcal{I}$ over all 108 states. The inverse gate uses $C\Uc$ inverted, which has the same depth and fidelity. Deeper joint circuits did not converge and stay at $\mathcal{I}\gtrsim7\times10^{-8}$.}")
json.dump(H, open(ROOT / "review/board/hunks_r24h.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r24h_preview.tex").write_text(tex)
print({k: len(v) for k, v in H.items()})

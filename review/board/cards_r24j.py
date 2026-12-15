r"""Round 24j (Henry: is every figure and table referenced, in order?):
RF-01: Fig. snap_displacement is cited in the text; Sec. IV no longer cites the infidelity plots of Sec. X by number
       (they were the first text citations, ahead of Fig. 2). With IV-03 (figure kept in place) and MU-01 (mult_decomp and
       sum_d4 cited, mult_full removed), all figures are cited in the text in numerical order; tables already were."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text(); H = {}
def rep(card, old, new):
    global tex
    assert tex.count(old) == 1, (card, old[:70]); tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))
rep("RF-01", r"We decompose each piece $U_t$ of the primitive gates as", r"We decompose each piece $U_t$ of the primitive gates into the layers of \cref{fig:snap_displacement},")
rep("RF-01", r"The horizontal axis of \cref{fig:infid_inverse,fig:infid_fft_delta27,fig:infid_fft_delta54,fig:infid_fft_sigma108,fig:infid_multiplication} is the number of layers $N$",
             r"The horizontal axis of the infidelity plots in \cref{sec:resources} is the number of layers $N$")
rep("RF-01", r"In \cref{fig:infid_inverse,fig:infid_fft_delta27,fig:infid_fft_delta54,fig:infid_fft_sigma108,fig:infid_multiplication} each series therefore ends",
             r"In the infidelity plots of \cref{sec:resources} each series therefore ends")
json.dump(H, open(ROOT / "review/board/hunks_r24j.json", "w"), indent=1, ensure_ascii=False)
print({k: len(v) for k, v in H.items()})

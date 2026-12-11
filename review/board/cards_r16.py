"""Round 16: FG-02, say in the text and captions why the infidelity series end where they do (plots/paper_style.py:
FLOOR = 1e-9 cut at the LM stopping tolerance; DEPTH_MAX cuts that still bind: cuconj at L32, fft_z3 at L48).
Every plotted point is from our pipeline (checked: no archive points survive the filters), so no caption needs to
mention dropped older data.  Deeper values: cuconj L34-61 1.3e-7 .. 2.7e-6; fft_z3 L50-122 1.8e-8 .. 1.7e-7.
Run from s108_qudits:  python3 review/board/cards_r16.py   -> hunks_r16.json (key FG-02)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text()
FIGS = r"\cref{fig:infid_inverse,fig:infid_fft_delta27,fig:infid_fft_delta54,fig:infid_fft_sigma108,fig:infid_multiplication}"
R = [(r"rebuilding them from their gate lists on 120 and 200 levels.",
      r"rebuilding them from their gate lists on 120 and 200 levels. The optimizer stops when the squared residual falls"
      r" below $10^{-11}$, so values of $1-F$ below about $10^{-9}$ carry no information. In " + FIGS +
      r" each series therefore ends at its first circuit with $1-F\le10^{-9}$."),
     (r"which has the same depth and fidelity; the multiplication gate uses it as it is.}",
      r"which has the same depth and fidelity; the multiplication gate uses it as it is. This joint circuit is shown up to"
      r" $N=32$. Deeper circuits did not converge within our optimization time and stay at $1-F\gtrsim10^{-7}$.}"),
     (r"FFT stages on $\ket{a}_{27}$ (cf.\ \cref{fig:fft_delta27}).}",
      r"FFT stages on $\ket{a}_{27}$ (cf.\ \cref{fig:fft_delta27}). The $FFT_{\mathbb{Z}_3}$ series is shown up to"
      r" $N=48$, where $1-F=1.4\times10^{-9}$. Deeper circuits did not converge within our optimization time and stay"
      r" between $10^{-8}$ and $10^{-7}$.}")]
H = []
for a, b in R:
    assert tex.count(a) == 1, (a, tex.count(a))
    H.append(dict(file="paper/main.tex", old=a, new=b))
json.dump({"FG-02": H}, open(ROOT / "review/board/hunks_r16.json", "w"), indent=1, ensure_ascii=False)
print(len(H), "hunks")

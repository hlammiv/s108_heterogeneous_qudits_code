r"""Round 28: Henry in chat, on paper commit d7781a0.
FG-07: 'for fig 13, i meant put them on the same plot...not split figures' -> one axes, stage colors, open = Delta(27), filled = Delta(54).
FG-08: 'fig 6 has a bunch of undefined L gates' -> L_x written in digit gates: L_w = X_p', L_C = X_q', L_E = X_r' SUM_q'p';
       |a> drawn as its digits p, q, r with value discs (Fig. 2 notation).  Checked on all 27x27 pairs; order L_E before L_C needed.
FG-09: 'fig 5 and 6 use b0=1 ... when fig 2 just uses (1)' -> Fig. 5 draws |b>_4 as its bits b_1, b_0 with value discs."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text(); H = {}
def rep(card, old, new):
    global tex
    assert tex.count(old) == 1, (card, old[:70]); tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))
rep("FG-07",
 r"\caption{Infidelity of the compiled FFT stages of (a) $\Delta(27)$ on $\ket{a}_{27}$ and (b) $\Delta(54)$ (cf.\ \cref{fig:fft_delta27,fig:fft_delta54}).",
 r"\caption{Infidelity of the compiled FFT stages of $\Delta(27)$ on $\ket{a}_{27}$ (open markers) and of $\Delta(54)$ (filled markers), with the stage colors of \cref{fig:fft_delta27,fig:fft_delta54}.")
rep("FG-08",
 r"Each left multiplication $L_x:h'\to x\,h'$ is a permutation of the levels of $\ket{a'}_{27}$. For the digit value 2 we apply $L_x^2=L_x^{-1}$, so that $\mathfrak{U}_\times^{(27)}$ consists of the three left multiplications and their inverses.",
 r"Each left multiplication $L_x:h'\to x\,h'$ is a permutation of the levels of $\ket{a'}_{27}$. By the multiplication rule it acts on the digits $(p',q',r')$ of $\ket{a'}_{27}$ as $L_\omega=X_{p'}$, $L_C=X_{q'}$, and $L_E=X_{r'}\,\mathrm{SUM}_{q'p'}$, where $X_{x'}$ adds 1 to the digit $x'$ and $\mathrm{SUM}_{q'p'}$ adds $q'$ to $p'$. For the digit value 2 we apply $L_x^2=L_x^{-1}$. The pieces controlled by $q$ and $p$ are therefore the qutrit SUM gates $q'\to q'+q$ and $p'\to p'+p$, and the piece controlled by $r$ has to act first, since it reads the digit $q'$.")
rep("FG-08",
 r"The left multiplications $L_E$, $L_C$, and $L_\omega$ on $\ket{a'}_{27}$ and their inverses act when the digit $r$, $q$, or $p$ of $\ket{a}_{27}$ has the value shown.}",
 r"$\ket{a}_{27}$ is drawn as its digits $p$, $q$, $r$, and a black disc with value $v$ applies its gate when that digit is in level $v$. $X_{x'}$ adds 1 to the digit $x'$ of $\ket{a'}_{27}$ and $\mathrm{SUM}_{q'p'}$ adds $q'$ to $p'$. Each group is one compiled piece.}")
rep("FG-09",
 r"as the shift $X_4$ controlled on $b_0=1$ and $X_4^2$ controlled on $b_1=1$, with $b=2b_1+b_0$.}",
 r"with $\ket{b}_4$ drawn as its bits, $b=2b_1+b_0$. A black disc with value $v$ applies its gate when that bit is in level $v$, so $X_4$ acts when $b_0=1$ and $X_4^2$ when $b_1=1$.}")
json.dump(H, open(ROOT / "review/board/hunks_r28.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r28_preview.tex").write_text(tex)
print({k: len(v) for k, v in H.items()})

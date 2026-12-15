r"""Round 24g (Henry: are Eqs. 27-43 all needed?):
FT-01: the 17 stage-by-stage displays of Sec. VIII (Fourier transform) become one table of stages (group, stage, control, gate)
       and one composition equation per group. Every map in the old displays is a row of the table; the explanatory sentences
       (H_3, twiddle as a level permutation, Phi as an exact SNAP, S/U/V/Vbar remarks) are kept. Stage order checked against
       circuits/circ_fft_*_qudit.tex.  On top of paper commit 2e035a8 (independent of IV-03 and MU-01)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text(); H = {}
def rep(card, old, new):
    global tex
    assert tex.count(old) == 1, (card, old[:70]); tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))
def span(a, b):  # exact text from marker a up to (not including) marker b
    i = tex.index(a); j = tex.index(b, i); return tex[i:j]
FFT = r"\mathrm{FFT}"; DFT = r"\mathrm{DFT}"
table = (r"\begin{table}[t]" "\n"
r"\caption{Stages of the Fourier transforms on $\ket{a}_{27}\ket{b}_4$, with $a=9a_0+3a_1+a_2$ and $b=2b_1+b_0$. Each stage applies the gate in the last column when its control holds. $H_3$ and $H$ are the qutrit and qubit DFTs, $M_i$ doubles digit $a_i$ (\cref{eq:pt}), and $Z_2=\mathrm{diag}(1,1,-1)$.}" "\n"
r"\label{tab:fft}" "\n" r"\begin{tabular}{llll}" "\n" r"\hline\hline" "\n"
r"group & stage & control & gate\\ \hline" "\n"
r"$\Delta(27)$ & $\mathrm{FFT}_{\mathbb{Z}_3}$ & -- & $H_3$ on $a_0$ and $a_1$\\" "\n"
r" & $T_{\Delta(27)}$ & -- & $a_1\to a_1+a_0a_2$\\" "\n"
r" & $\mathrm{DFT}_{\Delta(27)}$ & -- & $H_3$ on $a_2$\\" "\n"
r" & $\Phi_{\Delta(27)}$ & -- & phase $\omega^{2a_0a_1a_2}$\\ \hline" "\n"
r"$\Delta(54)$ & $T_{\Delta(54)}$ & $b_1=1$ & $M_1$\\" "\n"
r" & & $a_0=0,\ b_1=1$ & $M_2$\\" "\n"
r" & $\mathrm{DFT}_{\Delta(54)}$ & -- & $H$ on $b_1$\\" "\n"
r" & $\Phi_{\Delta(54)}$ & $b_1=1$ & $Z_2$ on $a_0$\\" "\n"
r" & & $a_0=0,\ b_1=1$ & $Z_2$ on $a_1$\\" "\n"
r" & & $a_0=a_1=0,\ b_1=1$ & $Z_2$ on $a_2$\\ \hline" "\n"
r"$\ds$ & $T_{\ds}$ & $b_1=1$ & $S$ on $b_0$\\" "\n"
r" & & $a_0=0,\ b_0=1$ & $U$ on $(a_1,a_2)$\\" "\n"
r" & & $a_0=1,\ b_0=1$ & $V$ on $a_1$\\" "\n"
r" & & $a_0=2,\ b_0=1$ & $\bar V$ on $a_1$\\" "\n"
r" & $\mathrm{DFT}_{\ds}$ & -- & $H$ on $b_0$\\" "\n"
r" & $\Phi_{\ds}$ & $b_1=1$ & $Z$ on $b_0$\\" "\n"
r"\hline\hline" "\n" r"\end{tabular}" "\n" r"\end{table}" "\n")
# Delta(27)
old = span(r"In the digit notation, under the action of two $ H_3 $", r"\subsection{Fourier transform of \texorpdfstring{$\Delta(54)$}")
rep("FT-01", old,
 r"\Cref{tab:fft} lists the stages of the three transforms as gates on the digits of $\ket{a}_{27}$ and the bits of $\ket{b}_4$, each with its control. For $\Delta(27)$ none of the stages is controlled, and" "\n"
 r"\begin{equation}" "\n"
 rf"   {FFT}_{{\Delta(27)}}=\Phi_{{\Delta(27)}}\,{DFT}_{{\Delta(27)}}\,T_{{\Delta(27)}}\,{FFT}_{{\mathbb{{Z}}_3}}\,." "\n"
 r"\end{equation}" "\n"
 r"Here $H_3$ is the qutrit DFT with entries $\omega^{jk}/\sqrt{3}$. The twiddle $T_{\Delta(27)}$ adds $a_0a_2$ to $a_1$, which is a permutation of the levels of $\ket{a}_{27}$ like $A_0$ of \cref{eq:pt}. The final phase gate $\Phi_{\Delta(27)}$ multiplies $\ket{a_0,a_1,a_2}$ by $\omega^{2a_0a_1a_2}$. Being diagonal, it is a single SNAP gate on $\ket{a}_{27}$ and is implemented~\mbox{exactly}." "\n"
 + table)
# Delta(54)
old = span(r"The first part of the circuit is the FFT acting on $ \Delta(27) $.", r"\subsection{Fourier transform of \texorpdfstring{$\ds$}")
rep("FT-01", old,
 r"The circuit starts with the FFT on $\Delta(27)$, so that" "\n"
 r"\begin{equation}" "\n"
 rf"   {FFT}_{{\Delta(54)}}=\Phi_{{\Delta(54)}}\,{DFT}_{{\Delta(54)}}\,T_{{\Delta(54)}}\,{FFT}_{{\Delta(27)}}\,." "\n"
 r"\end{equation}" "\n"
 r"The twiddle $T_{\Delta(54)}$ doubles $a_1$ when $b_1=1$, and doubles $a_2$ when also $a_0=0$. The phase $\Phi_{\Delta(54)}$ is a sequence of three controlled $Z_2$ gates on the qutrit digits (\cref{tab:fft})." "\n")
# Sigma(36x3)
old = span(r"We start from the $ FFT_{\Delta(54)} $ on the quheptacosadit and ququart register.", r"The phase $S$ acts on $b_0=b_1=1$")
rep("FT-01", old,
 r"We start from the FFT on $\Delta(54)$ on the quheptacosadit and ququart register, and" "\n"
 r"\begin{equation}" "\n"
 rf"   {FFT}_{{\ds}}=\Phi_{{\ds}}\,{DFT}_{{\ds}}\,T_{{\ds}}\,{FFT}_{{\Delta(54)}}\,," "\n"
 r"\end{equation}" "\n"
 r"where the twiddle $T_{\ds}$ consists of the four controlled pieces listed in \cref{tab:fft}, and $\Phi_{\ds}$ is a $Z$ gate on $b_0$ controlled by $b_1$." "\n")
old = span(r"The blocks applied on $a_0=1$ and $a_0=2$ are $iV=H_3$", r"The whole transformation is shown in \cref{fig:fft_sigma108}.")
rep("FT-01", old, r"The blocks applied on $a_0=1$ and $a_0=2$ are $iV=H_3$ and $i\bar V=-\bar H_3$ on $a_1$." "\n")
json.dump(H, open(ROOT / "review/board/hunks_r24g.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r24g_preview.tex").write_text(tex)
print({k: len(v) for k, v in H.items()})

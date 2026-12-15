r"""Round 26 (on paper commit fd986a1):
DA-01: data statement -> https://github.com/hlammiv/s108_heterogeneous_qudits_code (Henry). Clean-clone test: all plots and checks
       run except derive_costs.py and uf_assembly_check.py (need 200 files / 2.4 MB of denis_data, untracked) and the stale
       table1_from_data.py (fails locally too).
OL-01..06: Henry's marks on main_draft p. 12 (archived annotated/main_draft_r26.pdf), Outlook.
OL-07: citation to Hidalgo et al., arXiv:2612.19261 (INSPIRE Hidalgo:2026saa), added to references.bib.
FG-05: Figs. infid_fft_delta27 + infid_fft_delta54 -> one two-panel figure (review/board/r26_plots/).
FG-06: Figs. sum_d4 and mult_d27 drawn in compiled pieces: SUM = X_4 on b_0=1, X_4^2 on b_1=1; U_x^(27) = L_E, L_C, L_omega
       controlled by the values of r, q, p (value 2: inverse). Checked on all pairs. Sources review/board/r26_circuits/."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text(); H = {}
def rep(card, old, new, file="paper/main.tex"):
    global tex
    assert tex.count(old) == 1, (card, old[:70]); tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file=file, old=old, new=new))

rep("DA-01", r"are available at [repository URL to be added].",
             r"are available at \url{https://github.com/hlammiv/s108_heterogeneous_qudits_code}.")
rep("OL-01", r"via the discrete subgroup $\ds$, using $\ds/\Delta(27)\cong\mathbb{Z}_4$.", r"via the discrete subgroup $\ds$.")
rep("OL-02", r"requires 1941, 2220, and 2455 layers for $\epsilon=0.1$, $0.01$, and $10^{-3}$. For $10^{-3}\le\epsilon\le0.1$ the number of layers grows only logarithmically with $1/\epsilon$ (\cref{fig:cost_vs_eps}),",
             r"requires about 2000 layers for $\epsilon\ge10^{-3}$, and the number of layers grows only logarithmically with $1/\epsilon$ (\cref{fig:cost_vs_eps}),")
rep("OL-03", r"requires the most layers, followed by the Fourier transform.", r"requires the most layers.")
rep("OL-04", r"~\cite{Landgraf:2023ogf,You:2025efu}, which shortens every estimate in this paper without changing the compilation.",
             r"~\cite{Landgraf:2023ogf,You:2025efu}.")
rep("OL-05", r"and choosing among them at random in each step, as in randomized compiling,", r"and choosing among them, as in randomized compiling,")
rep("OL-06", r"Other constructions of larger groups on qudits are required, such as $\Sigma(1080)$~\cite{Alexandru:2021jpm}, which will have lower",
             r"Other constructions, such as $\Sigma(1080)$~\cite{Alexandru:2021jpm}, will have lower")
rep("OL-07", r"without and with a pure gauge group.", r"without and with a pure gauge group, building on the primitive gates for fermions of Ref.~\cite{Hidalgo:2026saa}.")
# FG-05
i = tex.index(r"\includegraphics[width=\linewidth]{infid_fft_delta27}"); a = tex.rindex(r"\begin{figure}[t]", 0, i)
j = tex.index(r"\label{fig:infid_fft_delta54}"); b = tex.index(r"\end{figure}", j) + len(r"\end{figure}")
rep("FG-05", tex[a:b], r"\begin{figure}[t]" "\n" r"\centering" "\n" r"\includegraphics[width=\linewidth]{infid_fft_delta}" "\n"
    r"\caption{Infidelity of the compiled FFT stages of (a) $\Delta(27)$ on $\ket{a}_{27}$ and (b) $\Delta(54)$ (cf.\ \cref{fig:fft_delta27,fig:fft_delta54}). The $\mathrm{FFT}_{\mathbb{Z}_3}$ series is shown up to $N=48$, where $\mathcal{I}=1.4\times10^{-9}$. Deeper circuits did not converge within our optimization time and stay between $10^{-8}$ and $2\times10^{-7}$.}" "\n"
    r"\label{fig:infid_fft_delta}" "\n" r"\end{figure}")
rep("FG-05", r"Stage colors match the series in \cref{fig:infid_fft_delta27}.", r"Stage colors match the series in \cref{fig:infid_fft_delta}.")
rep("FG-05", r"fig:infid_fft_delta27,fig:infid_fft_delta54", r"fig:infid_fft_delta")
# FG-06
rep("FG-06", r"It is a $+1$ shift $X_4$ on $\ket{b'}_4$ controlled on $b\in\{1,3\}$ followed by $X_4^2$ controlled on $b\in\{2,3\}$.",
             r"It is a $+1$ shift $X_4$ on $\ket{b'}_4$ controlled on $b\in\{1,3\}$ followed by $X_4^2$ controlled on $b\in\{2,3\}$. With $b=2b_1+b_0$ these are the controls $b_0=1$ and $b_1=1$.")
rep("FG-06", r"\caption{Multiplication $\mathfrak{U}_\times^{(4)}=\mathrm{SUM}$ on the $d=4$ qudits, $\mathrm{SUM}\ket{b}\ket{b'}=\ket{b}\ket{b+b'}$.}",
             r"\caption{Multiplication $\mathfrak{U}_\times^{(4)}=\mathrm{SUM}$ on the $d=4$ qudits, $\mathrm{SUM}\ket{b}\ket{b'}=\ket{b}\ket{b+b'}$, as the shift $X_4$ controlled on $b_0=1$ and $X_4^2$ controlled on $b_1=1$, with $b=2b_1+b_0$.}")
old = tex[tex.index(r"Now we turn to the $d=27$ multiplication gate."):tex.index(r"Both circuits realize the same map.") + len(r"Both circuits realize the same map.")]
rep("FG-06", old,
    r"Now we turn to the $d=27$ multiplication gate $\mathfrak{U}_\times^{(27)}$. We write $h\,h'=\omega^pC^qE^r\,h'$ and multiply $\ket{a'}_{27}$ from the left by $E$, $C$, and $\omega$ in this order, each controlled by the value of the digit $r$, $q$, or $p$ of $\ket{a}_{27}$ (\cref{fig:mult_d27}). Each left multiplication $L_x:h'\to x\,h'$ is a permutation of the levels of $\ket{a'}_{27}$. For the digit value 2 we apply $L_x^2=L_x^{-1}$, so that $\mathfrak{U}_\times^{(27)}$ consists of the three left multiplications and their inverses.")
rep("FG-06", r"\caption{Multiplication $\mathfrak{U}_\times^{(27)}$ on the $d=27$ qudits, $(p,q,r;p',q',r')\to(p,q,r;\,p+p'+rq',\,q+q',\,r+r')$, built from $\mathrm{SUM}_i$, which adds digit $i$ of $\ket{a}_{27}$ to digit $i$ of $\ket{a'}_{27}$, and a two-register version of $A_0$ (\cref{eq:pt}) that adds $rq'$ to $p'$.}",
             r"\caption{Multiplication $\mathfrak{U}_\times^{(27)}$ on the $d=27$ qudits, $(p,q,r;p',q',r')\to(p,q,r;\,p+p'+rq',\,q+q',\,r+r')$. The left multiplications $L_E$, $L_C$, and $L_\omega$ on $\ket{a'}_{27}$ and their inverses act when the digit $r$, $q$, or $p$ of $\ket{a}_{27}$ has the value shown.}")
json.dump(H, open(ROOT / "review/board/hunks_r26.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r26_preview.tex").write_text(tex)
print({k: len(v) for k, v in H.items()})

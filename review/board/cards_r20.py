r"""Round 20 (Henry's layout review): TB-05 (tables: caption above, fermion_primitives style: \hline\hline frame, one
\hline under the header, no vertical rules), IF-01 (define the infidelity I = 1-F after eq:fidelity and use it in the
text; plot axes already 'Infidelity I'), FG-04 (Figs. cost_vs_eps and error_budget moved after the infidelity plots;
error_budget redrawn as one panel, new caption; all legends inside the axes in one style, plots/paper_style.LEGEND_KW).
Hunks are SEQUENTIAL: each card's hunks are written against main.tex with the earlier cards applied (order TB-05, IF-01,
FG-04).  Run from s108_qudits:  python3 review/board/cards_r20.py   -> hunks_r20.json"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text()
H = {}


def card(key, R):
    global tex
    H[key] = []
    for a, b in R:
        assert tex.count(a) == 1, (key, a[:70], tex.count(a))
        H[key].append(dict(file="paper/main.tex", old=a, new=b)); tex = tex.replace(a, b)


# ---------------------------------------------------------------- TB-05
CAP_TRACE = r"\caption{Values of $\Re\Tr g$ on the conjugacy classes of $\ds$, labeled as in Ref.~\cite{Grimus:2010ak}, and the number of elements with each value.}" "\n" r"\label{tab:trace}" "\n"
CAP_DATA_START = r"\caption{Number of SNAP--displacement layers of each primitive gate"
i0 = tex.index(CAP_DATA_START); i1 = tex.index(r"\label{tab:data}", i0) + len(r"\label{tab:data}") + 1
CAP_DATA = tex[i0:i1]
CAP_WALL_START = r"\caption{Estimated duration in ms of one Trotter step"
j0 = tex.index(CAP_WALL_START); j1 = tex.index(r"\label{tab:walltime}", j0) + len(r"\label{tab:walltime}") + 1
CAP_WALL = tex[j0:j1]
card("TB-05", [
    (r"""\begin{table}[htbp!]
\centering
\begin{tabular}{c|c|c}
$\Re\Tr g$ & classes & $\mathcal{N}$ elements\\ \hline
""", r"""\begin{table}[t]
""" + CAP_TRACE + r"""\begin{tabular}{ccc}
\hline\hline
$\Re\Tr g$ & classes & $\mathcal{N}$ elements\\ \hline
"""),
    (r"""$-1/2$ & $\mathbb{C}_{10},\,\mathbb{C}_{11},\,\mathbb{C}_{13},\,\mathbb{C}_{14}$ & 36 \\
\end{tabular}
""" + CAP_TRACE, r"""$-1/2$ & $\mathbb{C}_{10},\,\mathbb{C}_{11},\,\mathbb{C}_{13},\,\mathbb{C}_{14}$ & 36 \\
\hline\hline
\end{tabular}
"""),
    (r"""\begin{table}[htbp!]
\centering
\begin{tabular}{c|c|c|c}
\hline\hline  Layers / $1-F$ & 0.1 & 0.01 & 0.001  \\ \hline
$ \mathfrak{U}_{-1} $ & 32 & 42 & 49 \\
\hline
$ \mathfrak{U}_{\times} $ & 121 & 151 & 173 \\
\hline
$ \mathfrak{U}_{F} $ & 73 & 90 & 103 \\
\hline
$ \mathfrak{U}_{\rm phase} $ & 1 & 1 & 1 \\
\hline
$ \mathfrak{U}_{Tr} $ & 1 & 1 & 1 \\
\hline\hline
\end{tabular}
""" + CAP_DATA, r"""\begin{table}[t]
""" + CAP_DATA + r"""\begin{tabular}{cccc}
\hline\hline
Primitive & $\epsilon=0.1$ & $\epsilon=0.01$ & $\epsilon=0.001$ \\ \hline
$\mathfrak{U}_{-1}$ & 32 & 42 & 49 \\
$\mathfrak{U}_{\times}$ & 121 & 151 & 173 \\
$\mathfrak{U}_{F}$ & 73 & 90 & 103 \\
$\mathfrak{U}_{\rm phase}$ & 1 & 1 & 1 \\
$\mathfrak{U}_{Tr}$ & 1 & 1 & 1 \\
\hline\hline
\end{tabular}
"""),
    (r"""\begin{table}[t]
\centering
\SetTableProperties
\begin{tabular}{lccc}
\TopRule
SNAP duration & $\epsilon=0.1$ & $\epsilon=0.01$ & $\epsilon=0.001$ \\
\HeaderRule
""", r"""\begin{table}[t]
""" + CAP_WALL + r"""\begin{tabular}{lccc}
\hline\hline
SNAP duration & $\epsilon=0.1$ & $\epsilon=0.01$ & $\epsilon=0.001$ \\ \hline
"""),
    (r"""\BotRule
\end{tabular}
""" + CAP_WALL, r"""\hline\hline
\end{tabular}
"""),
])
# the header of Table I now names the budget; the caption's 'value in the header' is fine as is

# ---------------------------------------------------------------- IF-01
card("IF-01", [
    (r"Population left above level $d-1$ at the end of the circuit therefore counts as an error.",
     r"Population left above level $d-1$ at the end of the circuit therefore counts as an error. We call $\mathcal{I}=1-F$ the infidelity of the circuit."),
    (r"This reaches $1-F\le10^{-3}$ for $\Uc$", r"This reaches $\mathcal{I}\le10^{-3}$ for $\Uc$"),
    (r"which equals $1-F$ to leading order", r"which equals $\mathcal{I}$ to leading order"),
    (r"At fixed depth this lowers $1-F$ by one", r"At fixed depth this lowers $\mathcal{I}$ by one"),
    (r"so values of $1-F$ below about", r"so values of $\mathcal{I}$ below about"),
    (r"ends at its first circuit with $1-F\le10^{-9}$", r"ends at its first circuit with $\mathcal{I}\le10^{-9}$"),
    (r"the infidelity of the product equals $\sum_i(1-F_i)$ to better", r"the infidelity of the product equals $\sum_i\mathcal{I}_i$ to better"),
    (r"The second option reaches $1-F\le10^{-3}$ at", r"The second option reaches $\mathcal{I}\le10^{-3}$ at"),
    (r"add up to at most the value in the header, $\sum_i(1-F_i)\le\epsilon$.", r"add up to at most $\epsilon$, $\sum_i\mathcal{I}_i\le\epsilon$."),
    (r"add up to at most $\epsilon$, $\sum_i(1-F_i)\le\epsilon$. This gives", r"add up to at most $\epsilon$, $\sum_i\mathcal{I}_i\le\epsilon$. This gives"),
    (r"versus the budget $\epsilon=\sum_i(1-F_i)$ on the infidelities", r"versus the budget $\epsilon=\sum_i\mathcal{I}_i$ on the infidelities"),
    (r"stay at $1-F\gtrsim7\times10^{-8}$", r"stay at $\mathcal{I}\gtrsim7\times10^{-8}$"),
    (r"where $1-F=1.4\times10^{-9}$", r"where $\mathcal{I}=1.4\times10^{-9}$"),
    (r"(22 versus 20 layers at $1-F\le10^{-3}$)", r"(22 versus 20 layers at $\mathcal{I}\le10^{-3}$)"),
    (r"Finally, the rule $\sum_i(1-F_i)\le\epsilon$", r"Finally, the rule $\sum_i\mathcal{I}_i\le\epsilon$"),
    (r"of order $\sqrt{1-F_i}$ in operator norm", r"of order $\sqrt{\mathcal{I}_i}$ in operator norm"),
    (r"$M$ times larger than $\sum_i(1-F_i)$~\cite{Kueng:2016whe}", r"$M$ times larger than $\sum_i\mathcal{I}_i$~\cite{Kueng:2016whe}"),
    (r"faster than the first-order estimate $\sum_i(1-F_i)$.", r"faster than the first-order estimate $\sum_i\mathcal{I}_i$."),
])
import re as _re
for _m in _re.finditer(r"1-F", tex.split(r"\begin{document}")[1]): print("LEFT:", tex.split(r"\begin{document}")[1][max(0,_m.start()-80):_m.end()+30].replace("\n"," "))

# ---------------------------------------------------------------- FG-04
k0 = tex.index("\\begin{figure}[t]\n\\centering\n\\includegraphics[width=\\linewidth]{cost_vs_eps}")
k1 = tex.index("\\label{fig:error_budget}\n\\end{figure}\n", k0) + len("\\label{fig:error_budget}\n\\end{figure}\n")
BLOCK = tex[k0:k1]
c0 = BLOCK.index(r"\caption{Total error"); c1 = BLOCK.index("}\n\\label{fig:error_budget}", c0) + 1
NEWCAP = (r"\caption{Error per Trotter step of the single plaquette, $E=1-(1-\epsilon)e^{-N(\epsilon)p}$, versus the hardware"
          r" error $p$ per SNAP--displacement layer, with $N(\epsilon)$ the layer count of \cref{fig:cost_vs_eps}. Each gray"
          r" curve has a fixed synthesis budget $\epsilon$: its error is set by $\epsilon$ at small $p$ and by $N(\epsilon)p$"
          r" at large $p$. The blue curve uses the $\epsilon$ that minimizes $E$ at each $p$, and the points mark the largest"
          r" $p$ that gives $E\le0.1$, $0.01$, and $10^{-3}$. The markers in the shaded band are estimates of $p$ for present"
          r" devices (\cref{sec:hardware}). The top axis gives the cavity lifetime for which photon loss alone causes the"
          r" error $p$, $T_1^c=\bar n\,t_L/p$ with $\bar n=13$ and $t_L=1.55\,\mu$s.}")
NEWBLOCK = BLOCK[:c0] + NEWCAP + BLOCK[c1:]
card("FG-04", [
    (BLOCK, ""),
    ("\\label{fig:infid_multiplication}\n\\end{figure}\n", "\\label{fig:infid_multiplication}\n\\end{figure}\n" + NEWBLOCK),
])
json.dump(H, open(ROOT / "review/board/hunks_r20.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r20_preview.tex").write_text(tex)
print({k: len(v) for k, v in H.items()}, "hunks")

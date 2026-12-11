"""Round 19: FG-03 (x-axis 'Number of layers N' in plots/paper_style.py; drop the unused U_conj^-1 series from
plots/fig_multiplication.py; captions and Table I header follow) and UF-01 (R4a item 7: in the two 4d irreps, two of
the four copies come out of U_F in a different basis; checked on our own assembly analysis/uf_assembly_check.py for
both L and R and all 8 free sign conventions; harmless for U_phase (f=18 on all 32 states) and U_Tr (group basis)).
Own check of the phase-gate spectrum (no s108.py, no character table): H_E = sum_Gamma(1-L_g) on the regular rep has
eigenvalues {0,12,18,24,36} x {1,18,70,18,1}; the paper's 24/12 correction stands, no card.
Run from s108_qudits:  python3 review/board/cards_r19.py   -> hunks_r19.json (keys FG-03, UF-01)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text()
FIGS = r"\cref{fig:infid_inverse,fig:infid_fft_delta27,fig:infid_fft_delta54,fig:infid_fft_sigma108,fig:infid_multiplication}"
FG = [(r"The ``number of gates'' on the horizontal axis of " + FIGS + r" is the number of layers $N$, i.e.\ the number of displacements.}",
       r"The horizontal axis of " + FIGS + r" is the number of layers $N$, i.e.\ the number of displacements.}"),
      (r"$\mathfrak{U}_\times$ controlled by $p$, $q$, and $r$ on $\ket{a}_{27}$, the shifts $X_4$ and $X_4^2$ on $\ket{b}_4$, and, for comparison, $\mathfrak{U}_{\rm conj}^{-1}$, obtained by inverting compiled $\mathfrak{U}_{\rm conj}$ circuits, which no primitive uses.",
       r"$\mathfrak{U}_\times$ controlled by $p$, $q$, and $r$ on $\ket{a}_{27}$, and the shifts $X_4$ and $X_4^2$ on $\ket{b}_4$."),
      (r"another inverse acting on qudit $ \ket{b} $, the conjugate and its inverse.",
       r"another inverse acting on qudit $ \ket{b} $, and the conjugation $\Uc$, alone and controlled by $\ket{b}_4$."),
      (r"\hline\hline  Gates/Inf & 0.1 & 0.01 & 0.001  \\ \hline",
       r"\hline\hline  Layers / $1-F$ & 0.1 & 0.01 & 0.001  \\ \hline")]
UF = [(r"are SNAP gates, on one cavity or joint, and are implemented exactly.",
       r"are SNAP gates, on one cavity or joint, and are implemented exactly." "\n\n"
       r"We assembled $\mathfrak{U}_F$ from these stages and checked that it block-diagonalizes both left and right"
       r" multiplication into the 14 irreps of $\ds$. The one- and three-dimensional irreps come out in the form of"
       r" \cref{sec:generalized}, with all copies of an irrep carried by the same matrices. In each of the two"
       r" four-dimensional irreps, however, two of the four copies come out in a different basis. Our $\mathfrak{U}_F$"
       r" is therefore the Fourier transform of \cref{sec:generalized} up to a unitary inside each four-dimensional"
       r" block. This does not affect the Trotter step. The phase gate is constant on these blocks, since $f=18$ on all"
       r" of their states (\cref{sec:phase}), and $\mathfrak{U}_{Tr}$ acts in the group-element basis.")]
H = {}
for key, R in (("FG-03", FG), ("UF-01", UF)):
    H[key] = []
    for a, b in R:
        assert tex.count(a) == 1, (key, a[:60], tex.count(a))
        H[key].append(dict(file="paper/main.tex", old=a, new=b))
json.dump(H, open(ROOT / "review/board/hunks_r19.json", "w"), indent=1, ensure_ascii=False)
print({k: len(v) for k, v in H.items()}, "hunks")

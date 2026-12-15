r"""Round 24c: PT-01 rev 3 (Henry chose option A): one notation for the digit permutations.
S_{12} swaps digits 1 and 2 (was P_SWAP(1,2)); M_i doubles digit i mod 3 (was M_(n0,n1,n2), and SWAP_(1,2)(a_i) in the
Delta(54) twiddle: swapping the values 1 and 2 of a digit is doubling it, checked against recompile_joint/targets.py tw54
'q -> -q, r -> -r iff p = 0'); A_0 adds beta_1 beta_2 to beta_0 (was PT); two-register SUM_i (was SUM_(1,0,0) etc.).
On top of paper commit ff08a7f.  Figure sources in review/board/r24c_circuits/ (copy to circuits/ on accept, then
circuits/build.sh for the four, copy figures/circ_{uconj,uconj_inv,uinv_d27,mult_d27}.pdf to paper/)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text(); H = {}
def rep(old, new, card="PT-01r3"):
    global tex
    assert tex.count(old) == 1, old[:70]; tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))
rep(r"We define the partial swap gate, which acts on $\ket{a}_{27}$ as" "\n" r"\begin{equation}" "\n" r"    P_{\rm SWAP(1,2)}\ket{\beta_0,\beta_1,\beta_2}=\ket{\beta_0,\beta_2,\beta_1} \,," "\n" r"\end{equation}" "\n"
    r"which is the product of the nine swaps $X^{(2)}_{(i,j)}$ that exchange the levels with $\beta_1\neq\beta_2$." "\n"
    r"We also define the digit-multiplication gates" "\n" r"\begin{equation}" "\n" r"    M_{(n_0,n_1,n_2)}\ket{\beta_0,\beta_1,\beta_2}=\ket{\tilde n_0\beta_0,\tilde n_1\beta_1,\tilde n_2\beta_2}\,," "\n" r"\end{equation}" "\n"
    r"with $\tilde n_i=n_i$ for $n_i\neq0$ and $\tilde n_i=1$ for $n_i=0$, so that the digits with $n_i=0$ are left unchanged." "\n"
    r"Finally, the gate $PT$ adds the product of the last two digits to the first one," "\n" r"\begin{equation}" "\n" r"    PT\ket{\beta}=\ket{\beta_0+\beta_1\beta_2, \beta_1, \beta_2}\,," "\n" r"    \label{eq:pt}" "\n" r"\end{equation}",
    r"All three maps are built from three permutations of the digits, which swap two digits, double one digit, or add the product of two digits to a third," "\n"
    r"\begin{align}" "\n"
    r"    S_{12}\ket{\beta_0,\beta_1,\beta_2}&=\ket{\beta_0,\beta_2,\beta_1}\,, \nonumber\\" "\n"
    r"    M_{1}\ket{\beta_0,\beta_1,\beta_2}&=\ket{\beta_0,2\beta_1,\beta_2}\,, \nonumber\\" "\n"
    r"    A_{0}\ket{\beta_0,\beta_1,\beta_2}&=\ket{\beta_0+\beta_1\beta_2,\beta_1,\beta_2}\,," "\n"
    r"    \label{eq:pt}" "\n" r"\end{align}" "\n"
    r"with all digits modulo 3, and $M_0$ and $M_2$ defined like $M_1$. Doubling a digit exchanges its values 1 and 2, and $S_{12}$ is the product of the nine swaps $X^{(2)}_{(i,j)}$ that exchange the levels with $\beta_1\neq\beta_2$. With these gates")
rep(r"so that $\Uc=PT\,M_{(0,2,0)}\,P_{\rm SWAP(1,2)}$ (\cref{fig:uconj}).", r"$\Uc=A_0\,M_1\,S_{12}$ (\cref{fig:uconj}).")
rep(r"In the same way $\Uc^{-1}=PT\,P_{\rm SWAP(1,2)}\,M_{(0,2,0)}$,", r"In the same way $\Uc^{-1}=A_0\,S_{12}\,M_1$,")
rep(r"as $U^{-1}_{d=27}=M_{(0,2,2)}\,PT\,M_{(2,0,0)}$, where $PT$ acts before $q$ is doubled,", r"as $U^{-1}_{d=27}=M_2\,M_1\,A_0\,M_0$, where $A_0$ acts before $q$ is doubled,")
rep(r"built from $\mathrm{SUM}$ and a two-register version of $PT$ (\cref{eq:pt}) that adds $rq'$ to $p'$.}",
    r"built from $\mathrm{SUM}_i$, which adds digit $i$ of $\ket{a}_{27}$ to digit $i$ of $\ket{a'}_{27}$, and a two-register version of $A_0$ (\cref{eq:pt}) that adds $rq'$ to $p'$.}")
rep(r"\ket{a_0,a_1,a_2}\ket{ b_0,b_1} \rightarrow \ket{a_0,C^{b_1} SWAP_{(1,2)}(a_1), a_2}\ket{b_0,b_1} " "\n" r"\end{equation}" "\n" r"where $C^{b_1}$ denotes control on $b_1=1$, and $C^{a_0^0,b_1}$ control on $a_0=0$ and $b_1=1$. The other transformation is given by",
    r"\ket{a_0,a_1,a_2}\ket{ b_0,b_1} \rightarrow \ket{a_0,C^{b_1} M(a_1), a_2}\ket{b_0,b_1} " "\n" r"\end{equation}" "\n" r"where $M(x)=2x \bmod 3$ doubles a digit as $M_i$ of \cref{sec:inverse}, $C^{b_1}$ denotes control on $b_1=1$, and $C^{a_0^0,b_1}$ control on $a_0=0$ and $b_1=1$. The other transformation is given by")
rep(r"\ket{a_0,a_1,C^{a_0^0,b_1}SWAP_{(1,2)}(a_2)}", r"\ket{a_0,a_1,C^{a_0^0,b_1}M(a_2)}")
json.dump(H, open(ROOT / "review/board/hunks_r24c.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r24c_preview.tex").write_text(tex)
# figure sources
C = ROOT / "circuits"; O = ROOT / "review/board/r24c_circuits"
subs = {"circ_uconj.tex": [(r"\gate{P_{\rm SWAP(1,2)}}", r"\gate{S_{12}}"), (r"\gate{M_{(0,2,0)}}", r"\gate{M_1}"), (r"\gate{PT}", r"\gate{A_0}")],
        "circ_uconj_inv.tex": [(r"\gate{M_{(0,2,0)}}", r"\gate{M_1}"), (r"\gate{P_{\rm SWAP(1,2)}}", r"\gate{S_{12}}"), (r"\gate{PT}", r"\gate{A_0}")],
        "circ_uinv_d27.tex": [(r"\gate{M_{(2,0,0)}}", r"\gate{M_0}"), (r"\gate{PT}", r"\gate{A_0}"), (r"\gate{M_{(0,2,0)}}", r"\gate{M_1}"), (r"\gate{M_{(0,0,2)}}", r"\gate{M_2}")],
        "circ_mult_d27.tex": [(r"\mathrm{SUM}_{(1,0,0)}", r"\mathrm{SUM}_0"), (r"\gate[2]{PT}", r"\gate[2]{A_0}"), (r"\mathrm{SUM}_{(0,1,0)}", r"\mathrm{SUM}_1"), (r"\mathrm{SUM}_{(0,0,1)}", r"\mathrm{SUM}_2"),
                              ("(p,q,r;p',q',r') -> (p+p'+r'q, q+q', r+r'; p',q',r')", "(p,q,r;p',q',r') -> (p,q,r; p+p'+rq', q+q', r+r')")]}
for f, ss in subs.items():
    s = (C / f).read_text()
    for a, b in ss:
        assert s.count(a) == 1, (f, a); s = s.replace(a, b)
    (O / f).write_text(s)
print({k: len(v) for k, v in H.items()}, "figures:", list(subs))

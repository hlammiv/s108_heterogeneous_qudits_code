r"""Round 24: Henry's annotations on main_draft.pdf pp. 1-5 (archived review/board/annotated/main_draft_r24.pdf).
Hunks are SEQUENTIAL in the order of CARDS below (each old text is checked against main.tex after the earlier cards);
RO-01 (move Secs. III-IV before II) must go last.  Writes hunks_r24.json and main_r24_preview.tex.
Run from s108_qudits: python3 review/board/cards_r24.py"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text()
H = {}


def rep(card, old, new):
    global tex
    n = tex.count(old)
    assert n == 1, (card, n, old[:80])
    tex = tex.replace(old, new)
    H.setdefault(card, []).append(dict(file="paper/main.tex", old=old, new=new))


def cut(a, b):
    """the text from anchor a up to (not including) anchor b"""
    i = tex.index(a); j = tex.index(b, i)
    assert tex.count(a) == 1
    return tex[i:j]


# ---- AB-02: abstract strikes
rep("AB-02", r" The inversion and multiplication gates are built from a conjugation gate controlled by the ququart, the trace and phase gates are single joint SNAP gates, and the Fourier transform follows a chain of subgroups of $\ds$.", "")
rep("AB-02", r"a hardware error per layer, from noise such as photon loss and transmon decoherence, of about", r"a hardware error per layer of about")

# ---- AC-01: abbreviations defined at first use
rep("AC-01", r"such as QCD at finite baryon density", r"such as quantum chromodynamics (QCD) at finite baryon density")
rep("AC-01", r"and SRF cavities reach photon lifetimes", r"and superconducting radio-frequency (SRF) cavities reach photon lifetimes")
rep("AC-01", r"are controlled by SNAP and displacement gates~\cite{Heeres:2015cnj", r"are controlled by selective number-dependent arbitrary phase (SNAP) and displacement gates~\cite{Heeres:2015cnj")
rep("AC-01", r"or by echoed conditional displacements~\cite{Eickbusch:2021uod}", r"or by echoed conditional displacements (ECD)~\cite{Eickbusch:2021uod}")
rep("AC-01", r"$\mathfrak{U}_F$ is an FFT along", r"$\mathfrak{U}_F$ is a fast Fourier transform (FFT) along")
rep("AC-01", r"For the DFT we then apply", r"For the discrete Fourier transform (DFT) we then apply")
rep("AC-01", r"has implemented a CZ gate with", r"has implemented a controlled-$Z$ (CZ) gate with")

# ---- IN-05: drop the list of groups
rep("IN-05", r"Such primitives have been already constructed for dihedral groups, $\mathbb{BT}$, $\mathbb{BO}$, $\mathbb{BI}$, $\Sigma(36\times3)$, $\Sigma(72\times3)$, and $\Sigma(216\times3)$, mostly on qubits",
    r"Such primitives have already been constructed for several discrete subgroups of SU(2) and SU(3), mostly on qubits")

# ---- IN-06: more on Sigma(36x3), clean citations
rep("IN-06", r"   $\ds$ is the smallest crystal-like subgroup of $SU(3)$. Its 108 elements fit in 7 qubits, with 20 unused states. Encoding each generator power in its own register instead takes 8 qubits, with 148 unused states, or a mixed 3-qutrit plus 2-qubit register~\cite{Fairbairn:1964sga,Gustafson:2024kym}.",
    r"   $\ds$ is the smallest crystal-like subgroup of SU(3)~\cite{Fairbairn:1964sga,Grimus:2010ak}. It has 108 elements and 14 irreducible representations, and it contains the group $\Delta(27)$ as a normal subgroup with $\ds/\Delta(27)\cong\mathbb{Z}_4$~\cite{Grimus:2010ak}. On qubits its 108 elements fit in 7 qubits, with 20 unused states. Encoding each generator power in its own register instead takes 8 qubits, with 148 unused states, or a mixed register of 3 qutrits and 2 qubits~\cite{Gustafson:2024kym}.")

# ---- IN-07: 'can give links ... which match'
rep("IN-07", r"Qudits give each link a local Hilbert space that matches the group, which reduces",
    r"Qudits can give each link a local Hilbert space that matches the group. This reduces")

# ---- QN-01: just name the qudits
rep("QN-01", r"In this work we encode $\ds$ on a $d=27$ qudit for $\omega^pC^qE^r$ and a $d=4$ qudit for $V^s$. Since $\ds/\Delta(27)\cong\mathbb{Z}_4$, this register has $27\times4=108$ states and no unused states~\cite{Luhn:2007uq,Grimus:2011fk,Grimus:2010ak}.",
    r"In this work we encode $\ds$ on a register of a quheptacosadit ($d=27$) and a ququart ($d=4$). This register has $27\times4=108$ states and no unused states~\cite{Luhn:2007uq,Grimus:2011fk,Grimus:2010ak}.")

# ---- MT-03: split the methods paragraph, drop the digressions
rep("MT-03", r" We call $\mathcal{I}=1-F$ the infidelity of the circuit. All fidelities reported in this paper are evaluated with the circuit acting on 120 Fock levels, which agrees with 200 levels to $10^{-6}$. During the optimization",
    r" We call $\mathcal{I}=1-F$ the infidelity of the circuit. All fidelities reported in this paper are evaluated with the circuit acting on 120 Fock levels, which agrees with 200 levels to $10^{-6}$." "\n\n" r"During the optimization")
rep("MT-03", r" Truncating the mode at $d+8$ levels instead overestimates $F$: the optimizer then finds circuits that rely on the truncation, and their infidelity in the full cavity is several times larger. For most gates it is enough to add layers one at a time, starting close to the identity. For the permutations with the largest jumps in Fock number, namely $\Uc$, the inverse $U^{-1}_{d=27}$, and the blocks $\Lambda(V)$ and $\Lambda(\bar V)$ of \cref{sec:fourier}, this strategy stalls. For $\Uc$, for example, the fidelity stays at $F\simeq(25/27)^2$ from $N=30$ to $N=80$ layers: the circuit maps 25 of the 27 levels correctly but exchanges two levels of the four-cycle $\ket{4}\to\ket{25}\to\ket{8}\to\ket{23}\to\ket{4}$, and adding layers does not repair it. For these gates we instead optimize",
    r" For most gates we add layers one at a time, starting close to the identity. For the permutations with the largest jumps in Fock number, namely $\Uc$, the inverse $U^{-1}_{d=27}$, and the blocks $\Lambda(V)$ and $\Lambda(\bar V)$ of \cref{sec:fourier}, this stalls, and we instead optimize")
rep("MT-03", r" Deeper circuits are then started from the best shallower one, with near-identity layers inserted. This reaches $\mathcal{I}\le10^{-3}$ for $\Uc$ at $N=20$ rather than $N=90$.",
    r" Deeper circuits are then started from the best shallower one, with near-identity layers inserted.")

# ---- DG-01: \mathrm{diag} everywhere
rep("DG-01", r"\rho_c^{(4)}(C)=Diag(\omega^c, \omega, \omega^{2c}, \omega^2),", r"\rho_c^{(4)}(C)=\mathrm{diag}(\omega^c, \omega, \omega^{2c}, \omega^2),")
rep("DG-01", r"\rho_c^{(4)}(E)=Diag(\omega, \omega^{2c}, \omega^2, \omega^c),", r"\rho_c^{(4)}(E)=\mathrm{diag}(\omega, \omega^{2c}, \omega^2, \omega^c),")
rep("DG-01", r"the single-qudit phase ${\rm diag}(1,1,1,i)$ on $\ket{b}_4$. Colors", r"the single-qudit phase $\mathrm{diag}(1,1,1,i)$ on $\ket{b}_4$. Colors")
rep("DG-01", r"the single-qudit gate ${\rm diag}(1,1,1,i)$ on $\ket{b}_4$, and needs", r"the single-qudit gate $\mathrm{diag}(1,1,1,i)$ on $\ket{b}_4$, and needs")

# ---- IR-01: list only the defining irrep
old_ir = cut(r"$\ds$ has 14 irreducible representations (irreps)~\cite{Grimus:2010ak,Gustafson:2024kym}", r"The Hamiltonian we are interested in")
new_ir = (r"$\ds$ has 14 irreducible representations (irreps): four one-dimensional, eight three-dimensional, and two four-dimensional. They and the character table are given in Refs.~\cite{Grimus:2010ak,Gustafson:2024kym}. In this work we only need the defining representation of SU(3) restricted to $\ds$, in which the generators are" "\n"
          + old_ir[old_ir.index(r"\begin{equation}" "\n" r"\omega=e^"):old_ir.index(r"The irrep $\rho_{0,0}^{(3)}$")])
new_ir = new_ir.replace("and, finally, V is \n", "and\n")
rep("IR-01", old_ir, new_ir)
rep("IR-01", r"are the four one-dimensional irreps $\rho^{(1)}_k$ of $\ds$. The eight three-dimensional irreps are $\three\otimes\lambda_k=\rho^{(3)}_{k,0}$ and $\bar{\three}\otimes\lambda_k=\rho^{(3)}_{k,1}$, where",
    r"are the four one-dimensional irreps of $\ds$. The eight three-dimensional irreps are $\three\otimes\lambda_k$ and $\bar{\three}\otimes\lambda_k$, where")
rep("IR-01", r"The one- and three-dimensional irreps come out in the form of \cref{sec:generalized}, with all copies of an irrep carried by the same matrices.",
    r"The one- and three-dimensional irreps come out with all copies of an irrep carried by the same matrices.")

# ---- HE-01: electric term inside Eq. (18)
rep("HE-01", r"&+\beta_E\sum_l H_{E,l} \, , " "\n" r"\end{align}" "\n" r"where $\beta_B$ and $\beta_E$ are the magnetic and electric couplings, and the electric term on link $l$ is $H_E=\sum_{\gamma\in\Gamma}(1-L_\gamma)$~\cite{Mariani:2023eix,Gustafson:2024kym}, with $L_\gamma\ket{g}=\ket{\gamma g}$ and $\Gamma$",
    r"&+\beta_E\sum_l H_{E,l} \, , \nonumber\\" "\n" r"H_{E,l}=&\sum_{\gamma\in\Gamma}(1-L_{\gamma,l})\, ," "\n" r"\end{align}" "\n" r"where $\beta_B$ and $\beta_E$ are the magnetic and electric couplings, $L_{\gamma,l}\ket{g}_l=\ket{\gamma g}_l$ acts on link $l$~\cite{Mariani:2023eix,Gustafson:2024kym}, and $\Gamma$")

# ---- SW-01: no subsection for the direct construction we do not compile
old_sw = cut(r"\subsection{Encoding via Swap gates}", r"We start by defining the principal series of a group")
new_sw = (r"The inverse can be written directly as a permutation of the 108 states. For each value of $\ket{b}_4$ it permutes the levels of $\ket{a}_{27}$, which takes 60 swaps $X^{(2)}_{(i,j)}$ on $\ket{a}_{27}$, each controlled by the value of $\ket{b}_4$ (13, 19, 9, and 19 for $b=0,1,2,3$), and one $X^{(2)}_{(1,3)}$ on $\ket{b}_4$. We do not compile this construction and use instead the principal series of $\ds$." "\n"
          r"\subsection{Principal series technique}" "\n")
rep("SW-01", old_sw, new_sw)

# ---- INL-01: principal series paragraph, fewer inline equations
old_i1 = cut(r"Given an element of G, we can decompose it as", r"Now, focusing on the $ \ds $ group")
new_i1 = (r"Given a normal subgroup $N$ of $G$, every $g\in G$ can be written as $g=ht$ with $h\in N$ and $t$ a representative of the coset $Ng$. With the conjugation $\Uct{t}(h)=t\,h\,t^{-1}$ the inverse is" "\n"
          r"\begin{equation}" "\n" r"    g^{-1}=t^{-1}h^{-1}=\Uct{t^{-1}}(h^{-1})\,t^{-1}\,." "\n" r"    \label{eq:ginv}" "\n" r"\end{equation}" "\n"
          r"On the register this is $U^{-1}_{d=27}$ on $\ket{a}_{27}$, then $\Uc^{-b}$ on $\ket{a}_{27}$ controlled by the value of $\ket{b}_4$, then $U^{-1}_{d=4}$ on $\ket{b}_4$ (\cref{fig:inverse_full}). " "\n"
          r"We implement this conjugation as a gate acting on the qudit register" "\n"
          r"\begin{equation}" "\n" r"    \Uct{t}\ket{h}=\ket{t\,h\,t^{-1}} \, ," "\n" r"    \label{eq:uconj}" "\n" r"\end{equation}" "\n"
          r"and denote the conjugation by the generator $V$ as $\Uc\equiv\Uct{V}$. Since the conjugation is a homomorphism, $\Uct{V^k}=\Uc^{k}$, and with $V^4=1$ only $k$ modulo 4 is relevant." "\n"
          r"A compiled $\Uc^{-1}=\Uc^{\dagger}$ is obtained from a compiled $\Uc$ by reversing the order of its layers and negating every SNAP phase and displacement amplitude, so both have the same depth and fidelity." "\n")
rep("INL-01", old_i1, new_i1)

# ---- INL-02: the three maps as one display; drop the step-by-step conjugation
old_i2 = cut(r"Now, focusing on the $ \ds $ group", r"After decomposing the map into cycles")
new_i2 = (r"For $\ds$ the principal series is" "\n" r"\begin{equation}" "\n" r"\{e\} \triangleleft \mathbb{Z}_3\triangleleft \Delta(27) \triangleleft \Delta(54) \triangleleft \ds \,, " "\n" r"\end{equation} " "\n"
          r"and we take $N=\Delta(27)$, so that $h=\omega^pC^qE^r$ and $t=V^s$. From the reordering relations of \cref{sec:encoding} we then need three maps," "\n"
          r"\begin{align}" "\n" r"    h^{-1}&=\omega^{2p+qr}C^{2q}E^{2r}\,, \nonumber\\" "\n" r"    t^{-1}&=V^{-s}=V^{3s}\,, \nonumber\\" "\n" r"    \Uc(h)&=VhV^{-1}=\omega^{p+2qr}C^{2r}E^q \,." "\n" r"    \label{eq:three_maps}" "\n" r"\end{align}" "\n"
          r"The maps $h\to h^{-1}$ and $h\to\Uc(h)$ are permutations of the levels of $\ket{a}_{27}$, and $t\to t^{-1}$ is the permutation $b\to-b \bmod 4$ of $\ket{b}_4$." "\n")
rep("INL-02", old_i2, new_i2)

# ---- TS-01: drop the transposition lists
old_t1 = cut(r"After decomposing the map into cycles", r"\begin{figure}[t]" "\n" r"\centering" "\n" r"\includegraphics{circ_inverse_full}")
new_t1 = (r"As permutations of the 27 levels, $\Uc$ and $\Uc^{-1}$ each consist of six four-cycles and fix the three levels $a=0$, 9, and 18 of the center $\omega^p$, and $U^{-1}_{d=27}$ consists of 13 transpositions and fixes only $a=0$." "\n")
rep("TS-01", old_t1, new_t1)

# ---- PS-01: P_SWAP is a product of nine X^(2)
rep("PS-01", r"$$P_{\rm SWAP(1,2)}\ket{\beta_0,\beta_1,\beta_2}=\ket{\beta_0,\beta_2,\beta_1} " "\n" r"\end{equation}".replace("$$", ""),
    r"P_{\rm SWAP(1,2)}\ket{\beta_0,\beta_1,\beta_2}=\ket{\beta_0,\beta_2,\beta_1} \,," "\n" r"\end{equation}" "\n" r"which is the product of the nine swaps $X^{(2)}_{(i,j)}$ that exchange the levels with $\beta_1\neq\beta_2$. With it")

# ---- TS-02: Uconj circuit as a composition
old_t2 = cut(r" With it" "\n" r"we obtain the map" "\n" r"\begin{equation}" "\n" r"    (p,q,r) \rightarrow (p,r,q)\,.", r"Let us define the digit-multiplication gates")
rep("TS-02", old_t2, "\n")
rep("TS-02", r"After defining the partial swap gate, which acts on $\ket{a}_{27}$ as", r"We define the partial swap gate, which acts on $\ket{a}_{27}$ as")
rep("TS-02", r"Let us define the digit-multiplication gates", r"We also define the digit-multiplication gates")
old_t2b = cut(r"So for our case in order to have $ (p,r,q) \rightarrow (p,2r,q) $", r"After that it will be sufficient to define the gate $PT$")
rep("TS-02", old_t2b, "")
rep("TS-02", r"After that it will be sufficient to define the gate $PT$, which adds the product of the last two digits to the first one,",
    r"Finally, the gate $PT$ adds the product of the last two digits to the first one,")
rep("TS-02", r"PT\ket{\beta}=\ket{\beta_0+\beta_1\beta_2, \beta_1, \beta_2}\,.", r"PT\ket{\beta}=\ket{\beta_0+\beta_1\beta_2, \beta_1, \beta_2}\,,")
old_t2c = cut(r"so the map is " "\n" r"\begin{equation}" "\n" r"    (p,2r,q)\rightarrow (p+2qr,2r,q)", r"Once we have defined the conjugate gate")
rep("TS-02", old_t2c, r"so that $\Uc=PT\,M_{(0,2,0)}\,P_{\rm SWAP(1,2)}$ (\cref{fig:uconj})." "\n")

# ---- TS-03: Uconj^-1 as a composition
old_t3 = cut(r"Once we have defined the conjugate gate", r"\begin{figure}[t]" "\n" r"\centering" "\n" r"\includegraphics{circ_uconj_inv}")
fig_uc = old_t3[old_t3.index(r"\begin{figure}[t]"):old_t3.index(r"\end{figure}") + len(r"\end{figure}") + 1]
rep("TS-03", old_t3, fig_uc + r"In the same way $\Uc^{-1}=PT\,P_{\rm SWAP(1,2)}\,M_{(0,2,0)}$, which realizes $(p,q,r)\to(p+2qr,r,2q)$ (\cref{fig:uconj_inv})." "\n")

# ---- TS-04: U^-1_{d=27} as a composition
old_t4 = cut(r"Finally, the inverse gate $ U^{-1}_{d=27} $ is given by", r"\begin{figure}[t]" "\n" r"\centering" "\n" r"\includegraphics{circ_uinv_d27}")
rep("TS-04", old_t4, r"Finally, $U^{-1}_{d=27}$ realizes $h\to h^{-1}$ of \cref{eq:three_maps} as $U^{-1}_{d=27}=M_{(0,2,2)}\,PT\,M_{(2,0,0)}$, where $PT$ acts before $q$ is doubled, so that it adds $qr$ rather than $2qr$ (\cref{fig:uinv_d27})." "\n")

# ---- PT-01 (question, option A): say that the digit circuits describe the maps, the compiled object is the whole permutation
rep("PT-01", r"so that $\Uc=PT\,M_{(0,2,0)}\,P_{\rm SWAP(1,2)}$ (\cref{fig:uconj}).",
    r"so that $\Uc=PT\,M_{(0,2,0)}\,P_{\rm SWAP(1,2)}$ (\cref{fig:uconj}). These digit gates only describe the map: we compile each of $\Uc$, $\Uc^{-1}$, and $U^{-1}_{d=27}$ as one permutation of the 27 levels, so we do not need circuits for $P_{\rm SWAP(1,2)}$, $M$, and $PT$ separately.")

# ---- TS-05: qudit basics that are never used
old_t5 = cut(r"The qudit is given by $ \ket{\psi}", r"The other useful gates are SNAP and Displacement gates")
new_t5 = (r"Since we encode a finite gauge group on cavity modes with many levels, we need gates for qudits. The generalized X gate and the generalized Hadamard gate~\cite{Gottesman:1998se,Wang:2020ife} are" "\n"
          r"\begin{equation}" "\n" r"    X_d\ket{j}=\ket{j+1 \bmod d} \,, \qquad H_d\ket{j}=\frac{1}{\sqrt{d}}\sum_{i=0}^{d-1}\omega_d^{ij}\ket{i} \, ," "\n" r"\end{equation}" "\n"
          r"with $\omega_d=e^{2\pi i/d}$, and $X^{(2)}_{(i,j)}$ denotes the swap of the two levels $i$ and $j$ of a qudit." "\n")
rep("TS-05", old_t5, new_t5)

# ---- TS-06: Fourier transform definitions: drop the inverse transform
old_t6 = cut(r"Finally, we need the group Fourier transform", r"\section{The inverse gate}")
new_t6 = (r"Finally, we need the group Fourier transform $ \mathfrak{U}_F $~\cite{Beals:1997stoc,Hoyer:1997qc,Pueschel:1998zzo,Moore:2003icv}," "\n"
          r"\begin{equation}" "\n" r"    \mathfrak{U}_F \sum_{g \in G} f(g)\ket{g}=\sum_{\rho \in \hat G} \hat f(\rho)_{ij}\ket{\rho, i, j} \, ," "\n" r"\end{equation}" "\n"
          r"where $\hat f(\rho)=\sqrt{d_\rho/|G|}\,\sum_{g \in G}f(g)\rho(g)$ is the Fourier transform of a function $f$ on $G$." "\n\n\n")
rep("TS-06", old_t6, new_t6)

# ---- TS-07: trace gate defined twice
rep("TS-07", r"In this section we construct the trace gate" "\n" r"\begin{equation}" "\n" r"\mathfrak{U}_{Tr}(\theta)\ket{g}=e^{i\theta\,\Re\Tr g}\ket{g}" "\n" r"\end{equation}" "\n" r"which is diagonal in the group-element basis.",
    r"The trace gate $\mathfrak{U}_{Tr}(\theta)$ of \cref{sec:generalized} is diagonal in the group-element basis.")

# ---- TS-08: the lone |p,q,r> equation in the Delta(27) FFT
rep("TS-08", r"In order to see it acting on the qudit $ \ket{a} $ of d=27, we write its levels in terms of the three digits," "\n" r"\begin{equation}" "\n" r"\ket{p,q,r} " "\n" r"\end{equation}" "\n" r"Under the action of two $ H_3 $",
    r"In the digit notation, under the action of two $ H_3 $")

# ---- TS-09: Resource cost opening restates the earlier sections
old_t9 = cut(r"In this section we evaluate the resource cost of the generalized gates constructed above.", r"\begin{table}[t]" "\n" r"\caption{Number of SNAP--displacement layers of each primitive")
rep("TS-09", old_t9, r"We now evaluate the resource cost of the primitive gates. For each piece we write down the target unitary $U_t$, compile it into SNAP and displacement layers as in \cref{sec:qudits}, and keep the best circuit found at each depth. The infidelities of the pieces are shown in \cref{fig:infid_inverse,fig:infid_multiplication,fig:infid_fft_delta27,fig:infid_fft_delta54,fig:infid_fft_sigma108}." "\n")

# ---- TS-10: commented-out equations in the multiplication section
old_t10 = cut(r"   % \begin{equation}" "\n" r"    %    (p,q,r;p',q',r') \rightarrow (p+p',q,r;p',q',r') \rightarrow", r"		and the gates that realize it are shown there.")
rep("TS-10", old_t10, "")

# ---- RO-01 (last): Secs. III and IV before Sec. II
old_ro = cut(r"\section{Qudits and the Primitive gate set}\label{sec:qudits}", r"\section{Encoding on qudits}\label{sec:encoding}")
rep("RO-01", old_ro, "")
rep("RO-01", r"\section{The inverse gate}\label{sec:inverse}", old_ro + r"\section{The inverse gate}\label{sec:inverse}")

json.dump(H, open(ROOT / "review/board/hunks_r24.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r24_preview.tex").write_text(tex)
for k, v in H.items():
    print(k, len(v), "hunks")

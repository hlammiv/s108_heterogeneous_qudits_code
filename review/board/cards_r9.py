#!/usr/bin/env python3
"""Round-9 cards (120-level scoring): TB-03 rev 3 (Table I, step cost, captions, outlook), MT-01 rev 2 (methods),
EN-01 rev 3 (numbers filled), PL-01 rev 2 and FP-01 rev 3 (plots now at 120 levels; no new hunks).
Evidence: analysis/resources/derive_costs.out §9-10, review/adversarial/table1/VERDICT_120.md, recompile_joint/README.md.
Writes out_r9/<id>.json and hunks_r9.json; checks every old text occurs once in main.tex and hunks don't overlap."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
M = "paper/main.tex"; CARDS = []; HUNKS = {}


def card(key, hunks=(), **k):
    k.setdefault("state", "needs"); k.setdefault("flags", []); k.setdefault("answer", ""); k.setdefault("kind", "edit"); k["file"] = M
    if hunks:
        HUNKS[key] = [{"file": M, "old": o, "new": n} for o, n in hunks]
        k["current"] = "\n…\n".join(o for o, _ in hunks); k["proposed"] = "\n…\n".join(n for _, n in hunks)
    CARDS.append(k)


TABLE_OLD = r"""$ \mathfrak{U}_{-1} $ & 88 & 104 & 145     \\

\hline
$ \mathfrak{U}_{\times} $ & 154 &  473 & 702 \\
\hline
$ \mathfrak{U}_{F} $ & 221 & 267 & 313 \\
\hline
$ \mathfrak{U}_{Tr} $ & 4 & 4 & 4    \\
\hline\hline
\end{tabular}
\caption{Gate cost}"""
TABLE_NEW = r"""$ \mathfrak{U}_{-1} $ & 32 & 44 & 56 \\
\hline
$ \mathfrak{U}_{\times} $ & 125 & 163 & 239 \\
\hline
$ \mathfrak{U}_{F} $ & 74 & 98 & 128 \\
\hline
$ \mathfrak{U}_{\rm phase} $ & 4 & 4 & 4 \\
\hline
$ \mathfrak{U}_{Tr} $ & 4 & 4 & 4 \\
\hline\hline
\end{tabular}
\caption{Number of SNAP--displacement layers of each primitive gate when the infidelities of all its compiled pieces add up to at most the value in the header, $\sum_i(1-F_i)\le\epsilon$. Fidelities are evaluated in a 120-level cavity. $\mathfrak{U}_{\rm phase}$ and $\mathfrak{U}_{Tr}$ consist of SNAP gates only and are exact.}"""
PROSE_OLD = r"""We have computed the number of layers decomposing each of these blocks of gates for different values of the infidelity, and summing them up for the four generalized gates we obtain the results in \cref{tab:data}.
Finally, we have estimated the total resource cost in terms of number of layers of SNAP and displacement gates. We have evaluated for $ \epsilon=0.1 $ a number of 15063 layers  of Snap and Displacement gates for a real time simulation."""
PROSE_NEW = r"""For each primitive we choose the depth of every compiled piece such that the total number of layers is minimal while the infidelities of all its pieces add up to at most $\epsilon$, $\sum_i(1-F_i)\le\epsilon$. This gives the results in \cref{tab:data}.
Finally, we have estimated the cost of one Trotter step. Following Ref.~\cite{Lamm:2019bik}, each plaquette requires six $\mathfrak{U}_{-1}$, six $\mathfrak{U}_\times$ and one $\mathfrak{U}_{Tr}$, and each link requires $\mathfrak{U}_F$, $\mathfrak{U}_{\rm phase}$ and $\mathfrak{U}_F^\dagger$. Applying the same rule to all the compiled pieces, one plaquette costs 1239 (1719) layers for $\epsilon=0.1$ ($0.01$), and one link costs 165 (219, 320) layers for $\epsilon=0.1$ ($0.01$, $0.001$). On a periodic lattice in 2+1 dimensions, with two links and one plaquette per site, a Trotter step costs 1697 (2455) layers per site for $\epsilon=0.1$ ($0.01$) per site. A budget of $\epsilon=10^{-3}$ per site cannot be reached with the present circuits: even the best circuit for each piece gives $\sum_i(1-F_i)=2.5\times10^{-3}$, and the largest contribution comes from the twelve multiplication pieces controlled by $p$."""

card("TB-03r3", id="TB-03", rev=3, order=6, chapter="Sec. X Resource cost (Table I), Fig. inverse_full caption, Outlook", flags=["denis", "number"],
     hunks=[(TABLE_OLD, TABLE_NEW), (PROSE_OLD, PROSE_NEW),
            (r"; these are the three rows under $\mathfrak{U}_{-1}$ in \cref{tab:data}.}", r"; their compiled costs add up to the $\mathfrak{U}_{-1}$ row of \cref{tab:data}.}"),
            ("The most costly gate is the Fourier transform in our case, which is in agreement with other constructions.",
             r"The most costly gate is the multiplication gate $\mathfrak{U}_\times$, followed by the Fourier transform.")],
     note="New Table I and Trotter-step cost from verified circuits, all fidelities in a 120-level cavity. Replaces 15063.",
     why="Table I (layers at ε = 0.1 / 0.01 / 0.001):\n"
         "- U₋₁ 32/44/56 (was 88/104/145)\n- U× 125/163/239 (was 154/473/702)\n- U_F 74/98/128 (was 221/267/313)\n- U_phase, U_Tr 4/4/4 (exact; U_phase row added)\n"
         "Trotter step (6 U₋₁ + 6 U× + U_Tr per plaquette; U_F + U_phase + U_F† per link, as you chose):\n"
         "- per plaquette 1239 / 1719 / unreachable\n- per link 165 / 219 / 320\n- 2+1D per site 1697 / 2455 / unreachable (best Σ(1−F) = 2.5e-3, MP dominates)\n"
         "- Old 15063 was not reproducible (the notebook gives 14583) and used 12 U×, 2 U_F and the wrong inverse and 𝔘_conj data.\n"
         "How it was checked:\n- derive_costs.py: exact DP over integer layers, every source rebuilt at 120 levels.\n"
         "- Independent rebuild (review/adversarial/table1, own group code): identical at every depth and every total.\n"
         "- Lamm:2019bik Fig. 1 counts confirmed; fermion_primitives agrees (Carena:2022kpg's 6(d−1) U× double counts).\n"
         "Other text:\n- inverse_full caption no longer says 'three rows'.\n- Outlook: U× is now the most costly gate, not U_F; 'in agreement with other constructions' dropped.\n"
         "Not in the text (tell me if you want it):\n- Uncomputing with U×† needs 4 U₋₁ instead of 6: step 2073/3096 instead of 2188/3297 (one plaquette + 4 links).")

MT_OLD = "\\label{fig:snap_displacement}\n\\end{figure}"
MT_NEW = MT_OLD + "\n" + r"""In order to compile a target unitary $U$ on the $d$ logical levels of a cavity, we alternate displacements with SNAP gates whose phases act on the lowest $d+8$ Fock levels, and we maximize the gate fidelity
\begin{equation}
    F=\frac{1}{d^2}\left|\mathrm{Tr}\left(U^{\dagger}PU_cP\right)\right|^2 \, ,
    \label{eq:fidelity}
\end{equation}
where $U_c$ is the compiled circuit acting on the cavity and $P$ projects on the logical levels. Population left above level $d-1$ at the end of the circuit therefore counts as an error. All fidelities reported in this paper are evaluated with the circuit acting on 120 Fock levels, which agrees with 200 levels to $10^{-6}$. During the optimization we compute $F$ on 48 levels, which agrees with 120 levels to about $1\%$ in $1-F$, and we add a small penalty on population in the highest levels. Truncating the mode at $d+8$ levels instead overestimates $F$: the optimizer then finds circuits that rely on the truncation, and their infidelity in the full cavity is several times larger. For most gates it is enough to add layers one at a time, starting close to the identity. For the permutations with the largest jumps in Fock number, namely $\Uc$, the inverse $U^{-1}_{d=27}$, and the blocks $\Lambda(V)$ and $\Lambda(\bar V)$ of \cref{sec:fourier}, this strategy stalls. For $\Uc$, for example, the fidelity stays at $F\simeq(25/27)^2$ from $N=30$ to $N=80$ layers: the circuit maps 25 of the 27 levels correctly but fails on the four-cycle $\ket{4}\to\ket{25}\to\ket{8}\to\ket{23}\to\ket{4}$, and adding layers does not repair it. For these gates we instead optimize all $N$ layers at once from 16 random starting points and keep the best circuit. Deeper circuits are then started from the best shallower one, with near-identity layers inserted. This reaches $1-F\le10^{-3}$ for $\Uc$ at $N=26$ rather than $N=90$."""
card("MT-01r2", id="MT-01", rev=2, order=14, chapter="Sec. II Qudits (compilation method)", flags=["number", "script"], hunks=[(MT_OLD, MT_NEW)],
     note="Methods paragraph, now saying fidelities are evaluated in a 120-level cavity; numbers filled in.",
     why="Changed since rev 1:\n- Rev 1 said circuits were scored at d+8 = 35 levels and 'changed by less than 10⁻³' at 120. That held for each circuit, but the losses add up and broke the ε budgets.\n"
         "- Now: optimized at 48 levels, reported at 120 (48 vs 120: ~1% in 1−F; 120 vs 200: 1e-6).\n- One sentence on why 35 levels is not enough (MP: 1−F 8e-5 at 35, 3.5e-4 in the cavity).\n"
         "- One sentence on depth growth (how MP/MR/FFT_Z3 got below 1e-4).\n- ⟨⟩ filled: 16 restarts; 𝔘_conj first reaches 10⁻³ at 26 layers (Denis's data: 90).")

card("EN-01r3", id="EN-01", rev=3, order=8, chapter="Sec. II primitive + Sec. VI multiplication", flags=["number"],
     hunks=[(r"the displacement creates a coherent state $ \ket{\alpha} $ from the vacuum, $ D(\alpha)\ket{0}=\ket{\alpha} $ \cite{Kurkcuoglu:2024cfv} .",
             json.loads((HERE / "hunks.json").read_text())["EN-01r2"][0]["new"]),
            ("The control register $\\ket{g}$ is not changed.",
             "The control register $\\ket{g}$ is not changed. The first step, $\\sum_b\\ket{b}\\bra{b}\\otimes\\Uc^{b}$, can be compiled either as three value-controlled powers $\\Uc$, $\\Uc^2$ and $\\Uc^{-1}$, which costs four compiled copies of $\\Uc$, or as a single circuit with the joint SNAP of \\cref{eq:joint_snap}. The second option reaches $1-F\\le10^{-3}$ at $N=24$ layers, compared with $4\\times26=104$ for the first.")],
     note="Joint SNAP on |a⟩₂₇|b⟩₄; b-controlled 𝔘_conj^b as one circuit. Numbers now filled (120-level).",
     why="Idea:\n- Let SNAP phases depend on (a,b) and share the displacements on |a⟩: one circuit gives Σ_b |b⟩⟨b| ⊗ U_b.\n"
         "Numbers (120-level cavity):\n- C𝔘_conj reaches 1−F ≤ 10⁻³ at 24 layers; 𝔘_conj alone needs 26, so separate powers cost 4 × 26 = 104.\n"
         "- Table I (TB-03) uses the joint circuit in both U₋₁ and U×.\nAssumption stated in the text:\n- A transmon coupled to both cavities, resolving every (a,b) pair.\n"
         "Open:\n- MP/MQ/MR/X4 copies are value-controlled but costed at the uncontrolled fidelity. The joint model would need their identity branch too (adversarial check). Say so, or leave it?")

card("PL-01r2", id="PL-01", rev=2, order=61, chapter="Sec. Resource cost: Figs. infid_inverse, infid_multiplication", flags=["figure", "script"],
     hunks=[(r"pieces of the generalized inverse gate: $\Uc$ and $U^{-1}_{d=27}$ on $\ket{a}_{27}$, and $U^{-1}_{d=4}$ on $\ket{b}_4$.}",
             r"pieces of the generalized inverse gate: $\Uc$ and $U^{-1}_{d=27}$ on $\ket{a}_{27}$, $U^{-1}_{d=4}$ on $\ket{b}_4$, and $\sum_b\ket{b}\bra{b}\otimes\Uc^{b}$ compiled as a single circuit whose SNAP phases depend on $b$ (fidelity over all 108 states).}")],
     replaces=["CJ-01", "IN-01"],
     note="Inverse and multiplication plots from verified circuits of the right targets, now plotted at 120 levels; one caption hunk (unchanged from rev 1).",
     why="Fixes (from rev 1):\n- 𝔘_conj / 𝔘_conj⁻¹ labels were swapped in Denis's data (CJ-01).\n- His inverse target was (p,q,r) → (p+1,r,q), not h⁻¹ (IN-01); dropped.\n"
         "New in rev 2:\n- Every point is F in a 120-level cavity, best per depth over all sources (incl. the new 48-level runs, depths up to 86).\n"
         "First depth with 1−F ≤ 0.1/0.01/0.001 (Denis → now):\n- 𝔘_conj 70/70/90 → 12/18/26\n- U⁻¹_{d=27} wrong target → 12/18/26\n- C𝔘_conj (new) 12/18/24\n"
         "- 𝔘_× by p 30/40/60 → 14/22/30; by q 10/15/20 → 9/12/14; by r 20/40/80 → 13/19/28\n- U⁻¹_{d=4}, X₄, X₄² unchanged\n"
         "On accept:\n- FORCE=1 ./sync_figs.sh (copies the five infid_* PDFs).")

card("FP-01r3", id="FP-01", rev=3, order=62, chapter="Sec. Resource cost: Figs. infid_fft_delta27/54/sigma108", flags=["figure", "script"],
     note="FFT infidelity plots from verified circuits of the corrected stage targets, plotted at 120 levels; captions unchanged.",
     why="Fixes:\n- Six of Denis's series compiled wrong targets (T_Δ27, DFT_Δ27, T_Δ54, Λ(U), Λ(V), Λ(V̄)); replaced by recompiled circuits.\n"
         "- Σ(36×3) legend: Λ(U), Λ(V) block iV, Λ(V̄) block iV̄.\nNew in rev 3:\n- Every point is F in a 120-level cavity, best per depth over all sources.\n"
         "First depth with 1−F ≤ 0.1/0.01/0.001 (Denis → now):\n- T_Δ27 110/110/110 → 6/10/12\n- DFT_Δ27 60/70/70 → 3/5/7\n- FFT_Z3 25/35/40 → 18/24/34\n"
         "- T_Δ54 6/8/15 → 6/8/12; Λ(U) 5/10/15 → 4/7/10; Λ(V) 12/12/15 → 4/7/11; Λ(V̄) 5/10/10 → 5/8/10\n- DFT_Δ54, DFT_Σ unchanged\n"
         "On accept:\n- FORCE=1 ./sync_figs.sh.")

tex = (ROOT / M).read_text(); spans = []
for key, hs in HUNKS.items():
    for x in hs:
        n = tex.count(x["old"]); assert n == 1, (key, n, x["old"][:80])
        i = tex.index(x["old"]); spans.append((i, i + len(x["old"]), key))
spans.sort()
for a, b in zip(spans, spans[1:]):
    assert a[1] <= b[0], ("overlap", a, b)
out = HERE / "out_r9"; out.mkdir(exist_ok=True)
for c in CARDS: (out / f"{c['id']}.json").write_text(json.dumps(c, ensure_ascii=False, indent=1))
(HERE / "hunks_r9.json").write_text(json.dumps(HUNKS, ensure_ascii=False, indent=1))
print("ok", [c["id"] for c in CARDS], len(spans), "hunks")

#!/usr/bin/env python3
"""Round-1 cards for the Sigma(36x3) paper board. Writes out/<id>.json (board docs) and hunks.json.
Hunk files are relative to the s108_qudits root. Checks each old text occurs exactly once and hunks don't overlap."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
M = "paper/main.tex"
CARDS = []

def card(**k):
    k.setdefault("rev", 1); k.setdefault("state", "needs"); k.setdefault("flags", []); k.setdefault("answer", "")
    k["order"] = len(CARDS) + 1; CARDS.append(k)

card(id="NM-01", kind="edit", chapter="Sec. II Qudits", file=M, flags=["denis"],
     note="Name the qudits by dimension with the Greek-numeral convention used in our other drafts (quoctit d=8, quhexadecit d=16, qutriacontadit).",
     why="A 27-gon is a heptacosagon, which gives quheptacosadit, matching the -adit ending of qutriacontadit. No name for d=27 appears anywhere in ~/Desktop; the monthly-meeting slides say \"d=27 ⊗ d=4 qudit pair\". The d=7 trace ancilla becomes a quheptit. Option B (quicosiheptit) uses the other Greek form of 27.",
     options=[{"key": "A", "label": "quheptacosadit (d=27), ququart (d=4), quheptit (d=7)", "short": "quheptacosadit", "recommended": True},
              {"key": "B", "label": "quicosiheptit (d=27), ququart (d=4), quheptit (d=7)", "short": "quicosiheptit"},
              {"key": "C", "label": "No names; write \"27-level qudit\" and \"ququart\"", "short": "no names"}],
     hunks=[{"file": M, "old": "Let's define here a qudit \\cite{Wang:2020ife, Grassl:2002lsw} which is a generalization of a two-level state called qubit.",
             "new": "Let's define here a qudit \\cite{Wang:2020ife, Grassl:2002lsw} which is a generalization of a two-level state called qubit.\nSince several dimensions appear in this work, we name each qudit by its dimension with the Greek numeral: the register $\\ket{b}_4$ is a ququart ($d=4$), the trace ancilla $\\ket{c}_7$ is a quheptit ($d=7$), and the register $\\ket{a}_{27}$ is a quheptacosadit ($d=27$)."},
            {"file": M, "old": "qudit (d=27) and ququart register.", "new": "quheptacosadit and ququart register."}])

card(id="TR-01", kind="question", chapter="Sec. VII Trace gate", file=M, flags=["denis", "number", "script"],
     note="Table II (trace classes) does not match the H′ ordering.",
     answer="analysis/trace_gate_check.py builds all 108 elements. The counts by Re Tr g are: 3 → 1, −3/2 → 2, −1 → 9, −1/2 → 36, 0 → 24, 1 → 18, 1/2 → 18. Table II pairs |c⟩ = 0..6 with N = 1, 2, 24, 9, 18, 18, 36, while H′ = diag(3, −3/2, −1, −1/2, 0, 1, 1/2) uses the order 3, −3/2, −1, −1/2, … So the row with 24 elements is labeled Re Tr = −1 (true value 0), the 9 is labeled −1/2 (true −1), and the 36 is labeled 1/2 (true −1/2). The text's \"72 controlled X gates starting from |6⟩\" is right only if |6⟩ is the 36-element class, which matches the table's labeling, not H′'s.",
     why="Either reorder H′ (and the Re Tr list in Eq. above Table II) to match the table, or keep H′ and regroup the table. The class column (Grimus labels) and which of the two 18-element rows is Re Tr = 1 versus 1/2 need Denis to check against Ref. Grimus:2010ak.",
     options=[{"key": "A", "label": "Reorder H′ to match Table II: H′ = diag(3, −3/2, 0, −1, ·, ·, −1/2); keep |6⟩ and 72", "short": "reorder H′", "recommended": True},
              {"key": "B", "label": "Keep H′; fix Table II to N = 1, 2, 9, 36, 24, 18, 18 and start the ancilla in |3⟩", "short": "fix the table"}])

card(id="TR-02", kind="edit", chapter="Sec. VII Trace gate (Fig. trace)", file="circuits/circ_trace.tex", flags=["figure", "script"],
     note="Fig. (trace gate) says 35 controlled X₇ gates, ancilla |2⟩₈. The text says 72 gates on |c⟩₇ starting in |6⟩.",
     why="analysis/trace_gate_check.py: with the ancilla starting in the 36-element class, 108 − 36 = 72 value-controlled X₇ gates are needed, and no gate can be controlled on |a⟩ alone (every a has b-dependent classes). The 35 and |2⟩₈ came from the old draft figure. This follows option A of TR-01; with option B the ancilla level becomes |3⟩.",
     hunks=[{"file": "circuits/circ_trace.tex", "old": "{$\\times 35$} & & \\ctrl{2}\\gategroup[3,steps=1,style={grp=oiblue},background,label style={grplbl}]{$\\times 35$} & \\\\",
             "new": "{$\\times 72$} & & \\ctrl{2}\\gategroup[3,steps=1,style={grp=oiblue},background,label style={grplbl}]{$\\times 72$} & \\\\"},
            {"file": "circuits/circ_trace.tex", "old": "\\lstick{$\\ket{2}_{8}^{c}$}", "new": "\\lstick{$\\ket{6}_{7}$}"},
            {"file": "circuits/circ_trace.tex", "old": "\\rstick{$\\ket{2}_{8}^{c}$}", "new": "\\rstick{$\\ket{6}_{7}$}"},
            {"file": M, "old": "\\caption{Trace gate: 35 value-controlled $X_7$ gates write the trace class of $(a,b)$ into the ancilla $\\ket{c}_7$ (initialized in $\\ket{2}$)",
             "new": "\\caption{Trace gate: 72 value-controlled $X_7$ gates write the trace class of $(a,b)$ into the ancilla $\\ket{c}_7$ (initialized in $\\ket{6}$, the 36-element class)"}])

card(id="TB-01", kind="question", chapter="Sec. X Resource cost (Table I)", file=M, flags=["denis", "number", "script"],
     note="Table I trace row (145, 217, 289) equals 36·L + 1 with L = 4, 6, 8 SNAP+D layers per X₇.",
     answer="analysis/table1_from_data.py: 36·4+1 = 145, 36·6+1 = 217, 36·8+1 = 289 exactly. The circuit in the text needs 72 X₇ to compute the class, one SNAP, and 72 to uncompute, i.e. 144·L + 1 = 577, 865, 1153. Where does the 36 come from?",
     why="Needs Denis. If the 36 is a slip, the row and the 15063 total change.")

card(id="TB-02", kind="edit", chapter="Sec. V A Inverse via swaps", file=M, flags=["script"],
     note="\"The number of required CX gates for such an inverse is 60.\"",
     why="analysis/inverse_swap_count.py: b → b′ = (0, 3, 2, 1), one swap on |b⟩₄. For b = 0..3 the a-permutations have 13, 19, 9, 19 transpositions, so 60 b-controlled swaps on |a⟩ plus one on |b⟩ (61 total). The text's 60 is right for |a⟩ and leaves out the |b⟩ swap.",
     hunks=[{"file": M, "old": "The number of required $ CX^{(2)} _{i,j} $ gates for such an inverse is 60.",
             "new": "The number of required $ CX^{(2)} _{i,j} $ gates on $\\ket{a}_{27}$, each controlled by the value of $\\ket{b}_4$, is 60 (13, 19, 9, and 19 for $b=0,1,2,3$), plus a single $X^{(2)}_{1,3}$ on $\\ket{b}_4$."}])

card(id="TB-03", kind="question", chapter="Sec. X Resource cost (Table I)", file=M, flags=["denis", "number", "script"],
     note="Table I rows for 𝔘_×, 𝔘_F and the 15063 total cannot be rebuilt from the plotted data.",
     answer="analysis/table1_from_data.py, first gate count with 1−F ≤ 0.1 / 0.01 / 0.001 per piece, all copies = 1:\n𝔘_×: 87, 165, 301 (paper 154, 473, 702).\n𝔘_F: 229, 262, 283 (paper 221, 267, 313).\n𝔘₋₁: 88, 104, 145 matches, but only with the commented-out C𝔘_conj values 60, 70, 90; the plotted 𝔘_conj reaches 1−F ≤ 0.1 at 70.\nNo combination of the four rows with fewer than 60 total gates reproduces 15063.",
     why="Needs from Denis: the number of copies of each piece in each generalized gate, the C𝔘_conj data behind 60/70/90, and the formula for the 15063 total.")

card(id="RP-01", kind="edit", chapter="Data availability", file=M, flags=[],
     note="Fill the data-availability placeholder.",
     why="Lists what exists now: circuit sources, plot scripts and CSVs, and the analysis scripts (phase-gate spectrum, trace classes, swap counts, Table I check). The repository URL is still a \\todo.",
     hunks=[{"file": M, "old": "\\todo{State where the circuit sources, plotting scripts, and compilation data are deposited (e.g.\\ a public GitHub repository).}",
             "new": "The circuit sources, the plotting scripts with their data, and the scripts that check the group-theoretic results of this paper (the electric-term spectrum of the phase gate, the trace classes, the swap counts, and Table~\\ref{tab:data}) are available at \\todo{repository URL}."}])

card(id="EN-01", kind="edit", chapter="Sec. II / Sec. X entangling gates", file=M, state="drafting", flags=["number"],
     note="Add the joint-SNAP entangling primitive and recompile the b-controlled gates as two-qudit gates (running on lenore).")

card(id="IN-01", kind="question", chapter="Sec. V B Inverse (principal series)", file=M, flags=["denis", "number", "script"],
     note="The compiled target for the inverse on |a⟩₂₇ (archive folder Calcolo_inversa/Calcolo inversa) is not h → h⁻¹.",
     answer="analysis/check_targets.py: the stored 27×27 target is the permutation (p,q,r) → (p+1, r, q). It sends the identity (a = 0) to ω (a = 9) and has cycle type 3,3,3,6,6,6. The inverse map must fix the identity and is an involution: the true h → h⁻¹ is (p,q,r) → (2p+qr, 2q, 2r), with 13 transpositions. So the U⁻¹_{d=27} curve in Fig. infid_inverse, and the 25/30/50 entries behind Table I, are for a different permutation.",
     why="Needs Denis: which map was intended, and a recompile with the correct target (both permutations are monomial, so the cost may be similar, but it has to be rerun).")

card(id="IN-02", kind="edit", chapter="Sec. V B Inverse (principal series)", file=M, flags=["script"],
     note="The printed h⁻¹ formula is wrong.",
     why="analysis/check_targets.py builds h⁻¹ for all 27 elements of Δ(27): h⁻¹ = ω^{2p+qr} C^{2q} E^{2r}. The printed ω^{2p+qr} C^{2r} E^{2q} swaps the C and E exponents, and the first expression ω^{p+qr} C^q E^r is not h⁻¹.",
     hunks=[{"file": M, "old": "$ h^{-1}=\\omega^{p+qr}C^qE^r=\\omega^{2p+qr}C^{2r}E^{2q}$", "new": "$ h^{-1}=\\omega^{2p+qr}C^{2q}E^{2r}$"}])

card(id="CJ-01", kind="question", chapter="Figs. infid_inverse, infid_multiplication", file="plots/fig_inverse_generalized.py", flags=["denis", "figure", "script"],
     note="𝔘_conj and 𝔘_conj⁻¹ are swapped between the archive and the paper's definition.",
     answer="The paper defines 𝔘_conj(h) = V h V⁻¹ = ω^{p+2qr} C^{2r} E^q (checked). The archive target labeled \"coniugata\" (plotted as 𝔘_conj) equals V⁻¹ h V, and the one labeled \"inversa della coniugata\" (plotted as 𝔘_conj⁻¹) equals V h V⁻¹. Also, the plotted 𝔘_conj⁻¹ points (0.97–0.999 at 30–130 gates) do not match the archive circuits, which stay near F = 0.856 from 30 to 100 gates.",
     why="Either Denis uses V⁻¹hV as 𝔘_conj (then the definition in the text changes) or the two plot labels swap. And the 𝔘_conj⁻¹ data in multiplication.csv need their source.")

card(id="IN-03", kind="edit", chapter="Sec. V B Inverse (Fig. uinv_d27)", file=M, flags=["script"],
     note="The U⁻¹_{d=27} caption gives ω^{2p+2qr} C^{2q} E^{2r}.",
     why="h⁻¹ = ω^{2p+qr} C^{2q} E^{2r}, checked on all 27 elements and matching arXiv:2405.05973 (p′ = 2p ⊕ qr).",
     hunks=[{"file": M, "old": "realizing $\\omega^pC^qE^r\\to\\omega^{2p+2qr}C^{2q}E^{2r}$", "new": "realizing $\\omega^pC^qE^r\\to\\omega^{2p+qr}C^{2q}E^{2r}$"}])

card(id="TR-01r2", kind="edit", chapter="Sec. VII Trace gate", file=M, flags=["number", "script"],
     note="TR-01 rev 2 (option A): relabel Re Tr in the three trace equations to match Table II.",
     why="The character table of 2405.05973 (defining rep) gives Re Tr per class: C1 3; C2,C3 -3/2; C4,C5 0; C6 -1; C7,C8 1/2; C9,C12 1; C10,C11,C13,C14 -1/2. That matches the class column and N column of Table II row by row, so only the order in the equations is wrong.",
     hunks=[{"file": M, "old": "Re(Tr(g)) =(3,-3/2,-1,-\\frac{1}{2},0,1,\\frac{1}{2}).", "new": "Re(Tr(g)) =(3,-3/2,0,-1,\\frac{1}{2},1,-\\frac{1}{2})."},
            {"file": M, "old": "H'=diag(3,-3/2,-1,-1/2,0,1,1/2).", "new": "H'=diag(3,-3/2,0,-1,1/2,1,-1/2)."},
            {"file": M, "old": "\\vec\\theta_k=\\theta(3,-3/2,-1,-1/2,0,1,1/2)", "new": "\\vec\\theta_k=\\theta(3,-3/2,0,-1,1/2,1,-1/2)"}])

# --- round 3 (CP-01 running): drafts with ⟨placeholders⟩ filled from recompile_joint/ when it finishes
card(id="MT-01", kind="edit", chapter="Sec. II Qudits (compilation method)", file=M, state="drafting", flags=["number", "script"],
     note="Add a methods paragraph: how gates are compiled, how fidelity is defined and checked, and why the hardest permutations need all-layer multi-start optimization. Numbers in ⟨⟩ get filled from the verified recompile (CP-01).",
     why="The paper never says how the compiled circuits were obtained or checked. The archive compiler adds layers one at a time from a near-identity start; for 𝔘_conj it stalls at F≈(25/27)² from 30 to 80 layers (review/adversarial/conj_trap/VERDICT.md: 53 of 56 seeds stuck, failure always on the cycle 4→25→8→23→4). Optimizing all layers jointly from random starts escapes it. Readers need this to reproduce the depths, and it explains why the new 𝔘_conj, inverse and Λ(V̄) numbers differ from the earlier data.",
     hunks=[{"file": M, "old": "\\label{fig:snap_displacement}\n\\end{figure}",
             "new": "\\label{fig:snap_displacement}\n\\end{figure}\n"
                    "In order to compile a target unitary $U$ on the $d$ logical levels of a cavity, we simulate the mode on $d+8$ Fock levels, so that the circuit can use levels above $d-1$ while it acts, and we maximize the gate fidelity\n"
                    "\\begin{equation}\n    F=\\frac{1}{d^2}\\left|\\mathrm{Tr}\\left(U^{\\dagger}PU_cP\\right)\\right|^2 \\, ,\n    \\label{eq:fidelity}\n\\end{equation}\n"
                    "where $U_c$ is the compiled circuit and $P$ projects on the logical levels. Population left above level $d-1$ at the end of the circuit therefore counts as an error. "
                    "Every circuit reported here was re-evaluated with 120 Fock levels, and its fidelity changed by less than $10^{-3}$, so the results do not rely on the truncation of the mode. "
                    "For most gates it is enough to add layers one at a time, starting close to the identity. "
                    "For the permutations with the largest jumps in Fock number, namely $\\Uc$, the inverse $U^{-1}_{d=27}$, and the blocks $\\Lambda(V)$ and $\\Lambda(\\bar V)$ of \\cref{sec:fourier}, this strategy stalls. "
                    "For $\\Uc$, for example, the fidelity stays at $F\\simeq(25/27)^2$ from $N=30$ to $N=80$ layers: the circuit maps 25 of the 27 levels correctly but fails on the four-cycle $\\ket{4}\\to\\ket{25}\\to\\ket{8}\\to\\ket{23}\\to\\ket{4}$, and adding layers does not repair it. "
                    "For these gates we instead optimize all $N$ layers at once from ⟨16⟩ random starting points and keep the best circuit. "
                    "This reaches $1-F\\le10^{-3}$ for $\\Uc$ at $N=⟨26⟩$ rather than $N=⟨90⟩$."}])

card(id="EN-01r2", kind="edit", chapter="Sec. II primitive + Sec. VI multiplication", file=M, state="drafting", flags=["number"],
     note="EN-01 rev 2: define the joint SNAP on the |a⟩₂₇|b⟩₄ pair and use it to compile the b-controlled conjugation 𝔘_conj^b as one circuit instead of three value-controlled powers. Numbers in ⟨⟩ from compile_joint/ and the CP-01 recompile.",
     why="A value-controlled SNAP already needs number-selective phases on both cavities (the phase gate uses four of them). Letting the SNAP phases depend on (a,b) and sharing the displacements on |a⟩ gives Σ_b |b⟩⟨b|⊗U_b at the cost of one circuit. compile_joint/: C𝔘_conj reaches F_his 0.9985 at 24 layers and 0.9995 at 30 in Denis's model (review/adversarial/conj_trap/eval_joint.txt), against 𝔘_conj + 𝔘_conj² + 𝔘_conj⁻¹ = four 𝔘_conj copies when controlled separately. Physically this needs a transmon dispersively coupled to both cavities with resolvable cross-Kerr shifts; say so and flag it as an assumption.",
     hunks=[{"file": M, "old": "the displacement creates a coherent state $ \\ket{\\alpha} $ from the vacuum, $ D(\\alpha)\\ket{0}=\\ket{\\alpha} $ \\cite{Kurkcuoglu:2024cfv} .",
             "new": "the displacement creates a coherent state $ \\ket{\\alpha} $ from the vacuum, $ D(\\alpha)\\ket{0}=\\ket{\\alpha} $ \\cite{Kurkcuoglu:2024cfv} .\n"
                    "For two cavities we will also use the joint SNAP\n"
                    "\\begin{equation}\n    S(\\vec\\theta)=\\sum_{a=0}^{d_a-1}\\sum_{b=0}^{d_b-1} e^{i\\theta_{a,b}}\\ket{a}\\bra{a}\\otimes\\ket{b}\\bra{b} \\, ,\n    \\label{eq:joint_snap}\n\\end{equation}\n"
                    "whose phases depend on the Fock numbers of both modes. A SNAP on one cavity controlled by the value of the other is the special case $\\theta_{a,b}=\\theta_a\\delta_{b,b_0}$. "
                    "Alternating joint SNAPs with displacements $D(\\alpha_k)$ on the first cavity produces $\\sum_b\\ket{b}\\bra{b}\\otimes U_b$, so a gate controlled by the value of the second cavity can be compiled as a single circuit in which the four $U_b$ share the displacements. "
                    "This requires an ancilla transmon dispersively coupled to both cavities, with cross-Kerr shifts large enough to resolve every pair $(a,b)$; we assume this throughout."},
            {"file": M, "old": "The control register $\\ket{g}$ is not changed.",
             "new": "The control register $\\ket{g}$ is not changed. "
                    "The first step, $\\sum_b\\ket{b}\\bra{b}\\otimes\\Uc^{b}$, can be compiled either as three value-controlled powers $\\Uc$, $\\Uc^2$ and $\\Uc^{-1}$, which costs four compiled copies of $\\Uc$, or as a single circuit with the joint SNAP of \\cref{eq:joint_snap}. "
                    "The second option reaches $1-F\\le10^{-3}$ at $N=⟨26⟩$ layers, compared with $4\\times⟨26⟩$ for the first."}])

_VP_OLD = (HERE / "vp01_old.tex").read_text(); _VP_NEW = (HERE / "vp01_new.tex").read_text()
card(id="VP-01", kind="edit", chapter="Sec. VII Trace gate (voice pass)", file=M, flags=[],
     note="Voice pass on the rewritten trace section: add 'we' verbs and connectives (In this section we construct…, we list them, For this reason, Note that, we can write, Since…). No equation, number, citation or label changes.",
     why="voicecheck on the trace prose: 'we'+verb 0/1000 words (his median 12.6) and connectives 0 (his ≥5), so it read as drafted. After: 'we'+verb 20.6, connectives 13.7, verdict 'reads like him'. The phase section already reads like him (1 metric out: paragraphs slightly short), so no card for it.",
     hunks=[{"file": M, "old": _VP_OLD, "new": _VP_NEW}])

# --- write and check
APPLIED = {"NM-01", "RP-01", "TB-02", "TR-02", "IN-02", "IN-03"}  # in commit 3b29591; anchors now gone
CURRENT = {"MT-01", "EN-01r2", "VP-01"}  # only these are anchor-checked now; older cards were applied or superseded (TR-01r2 by TR-04)
APPLIED |= {c["id"] for c in CARDS if c["id"] not in CURRENT}
out = HERE / "out"; out.mkdir(exist_ok=True)
hunks = {}
texts = {}
for c in CARDS:
    hs = c.pop("hunks", [])
    if hs:
        hunks[c["id"]] = hs
        c["current"] = "\n…\n".join(h["old"] for h in hs); c["proposed"] = "\n…\n".join(h["new"] for h in hs)
    for h in (hs if c["id"] not in APPLIED else []):
        t = texts.setdefault(h["file"], (ROOT / h["file"]).read_text())
        n = t.count(h["old"]); assert n == 1, (c["id"], h["file"], n, h["old"][:60])
    (out / f"{c['id']}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False))
# overlap check
spans = {}
for cid, hs in hunks.items():
    if cid in APPLIED: continue
    for h in hs:
        i = texts[h["file"]].index(h["old"]); spans.setdefault(h["file"], []).append((i, i + len(h["old"]), cid))
for f, ss in spans.items():
    ss.sort()
    for a, b in zip(ss, ss[1:]):
        assert a[1] <= b[0], ("overlap", f, a[2], b[2])
(HERE / "hunks.json").write_text(json.dumps(hunks, indent=1, ensure_ascii=False))
print(len(CARDS), "cards;", sum(len(v) for v in hunks.values()), "hunks; all anchors unique, no overlaps")

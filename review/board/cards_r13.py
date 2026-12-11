"""Round 13: U_Tr and U_phase counted as one joint-SNAP layer each (Henry, QU-01), new numbers in every card that
quotes them, OL-01 citations, QP-01 value controls.  Rev-2 hunks are copies of the r12 hunks with replacements, stored
under keys TB-04r2, HW-01r2, OL-01r2, QP-01r2 in hunks_r13.json.  Paths relative to s108_qudits/.
Run from s108_qudits:  python3 review/board/cards_r13.py"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = ROOT / "review/board"
P_THR = sys.argv[1:4] if len(sys.argv) > 3 else None     # E<=0.1, 0.01, 1e-3 thresholds as LaTeX mantissa x 10^exp
r12 = json.load(open(B / "hunks_r12.json")); rA = json.load(open(B / "hunks_r12_A.json"))
tex = (ROOT / "paper/main.tex").read_text()


def sub(hunks, reps):
    out = json.loads(json.dumps(hunks))
    for a, b in reps:
        n = sum(h["new"].count(a) for h in out)
        assert n >= 1, f"not found: {a[:60]}"
        for h in out: h["new"] = h["new"].replace(a, b)
    return out


H = {}
# ---------------- TB-04 rev 2
tb = sub(r12["TB-04"], [("costs 1970, 2248 and 2520 layers", "costs 1955, 2233 and 2505 layers"),
                        ("1162 (1332, 1497) layers and one link 164 (193, 219)", "1159 (1329, 1494) layers and one link 161 (190, 216)"),
                        ("costs 1561 (1787, 2006) layers per site", "costs 1552 (1778, 1997) layers per site")])
tb += [
 dict(file="paper/main.tex", old=r"$ \mathfrak{U}_{\rm phase} $ & 4 & 4 & 4 \\", new=r"$ \mathfrak{U}_{\rm phase} $ & 1 & 1 & 1 \\"),
 dict(file="paper/main.tex", old=r"$ \mathfrak{U}_{Tr} $ & 4 & 4 & 4 \\", new=r"$ \mathfrak{U}_{Tr} $ & 1 & 1 & 1 \\"),
 dict(file="paper/main.tex", old=r"$\mathfrak{U}_{\rm phase}$ and $\mathfrak{U}_{Tr}$ consist of SNAP gates only and are exact.",
      new=r"$\mathfrak{U}_{\rm phase}$ and $\mathfrak{U}_{Tr}$ are exact and are each counted as one joint SNAP gate (see text)."),
 dict(file="paper/main.tex", old=r"This gives the results in \cref{tab:data}.",
      new=r"""This gives the results in \cref{tab:data}.

The entries for $\mathfrak{U}_{\rm phase}$ and $\mathfrak{U}_{Tr}$ assume that the joint SNAP of \cref{eq:joint_snap} is available as a native gate. Both gates are diagonal on $\ket{a}_{27}\ket{b}_4$, so the four SNAP gates on $\ket{a}_{27}$ conditioned on the value of $\ket{b}_4$ in \cref{fig:trace,fig:phase} combine into a single joint SNAP with phases $\theta_{a,b}$. We therefore count each of them as one layer, in the same way as the SNAP layers of the joint $C\Uc$ circuit. In a cavity architecture this is one multi-tone pulse on an ancilla transmon dispersively coupled to both cavities, which applies a phase to each of the 108 joint Fock states. This requires that all 108 lines $\chi_a a+\chi_b b$ be resolved (\cref{sec:hardware}). With four times as many tones as a SNAP gate on $\ket{a}_{27}$, the spectrum is more crowded and the drive power is larger, so a joint SNAP may take longer than a single-cavity SNAP, and we do not account for this. If only SNAP gates on one cavity conditioned on a single value of the other are available, each of these gates costs four layers instead, and one Trotter step of a single plaquette with its four links requires 15 more layers. This is below 1\% of the total, so the estimates of this section do not depend on this assumption.
"""),
 dict(file="paper/main.tex", old=r"the same structure as the phase gate of \cref{sec:phase}.",
      new=r"the same structure as the phase gate of \cref{sec:phase}. Since the four SNAP gates are diagonal, they also form a single joint SNAP of \cref{eq:joint_snap}, and this is how we count $\mathfrak{U}_{Tr}$ in \cref{sec:resources}."),
 dict(file="paper/main.tex", old=r"controlled by the value of $\ket{b}_4$ (\cref{fig:phase}).",
      new=r"controlled by the value of $\ket{b}_4$ (\cref{fig:phase}). Together they form a single joint SNAP of \cref{eq:joint_snap}, and this is how we count $\mathfrak{U}_{\rm phase}$ in \cref{sec:resources}."),
]
H["TB-04r2"] = tb
# ---------------- HW-01 rev 2
hw_reps = [("(1970, 2248, and 2520 layers)", "(1955, 2233, and 2505 layers)"),
           ("1.5~$\\mu$s (simulated~\\cite{You:2025efu}) & 3.1 & 3.5 & 3.9", "1.5~$\\mu$s (simulated~\\cite{You:2025efu}) & 3.0 & 3.5 & 3.9"),
           ("2.06~$\\mu$s (measured~\\cite{Landgraf:2023ogf}) & 4.2 & 4.7 & 5.3", "2.06~$\\mu$s (measured~\\cite{Landgraf:2023ogf}) & 4.1 & 4.7 & 5.3"),
           ("& 28 & 32 & 35 \\\\", "& 27 & 31 & 35 \\\\")]
hw_reps.append((r"They need either a joint SNAP on $27\times27$ joint states or another control scheme, and this control is not included in the counts of \cref{tab:data}.",
    r"In \cref{tab:data} we assume, as for the pieces controlled by $\ket{b}_4$, that a controlled piece costs the same number of layers as the uncontrolled one. A piece controlled by the value $v$ of the digit $p$ acts as $\Pi_v\otimes U+(\mathbb{1}-\Pi_v)\otimes\mathbb{1}$, where $\Pi_v$ projects $\ket{a}_{27}$ onto the nine levels with $p=v$. With joint SNAP gates on the two $d=27$ cavities it can be compiled as a single circuit with shared displacements on $\ket{a'}_{27}$, in the same way as $C\Uc$, whose joint circuit is not deeper than the circuit of $\Uc$ alone (22 versus 26 layers at $1-F\le10^{-3}$). This joint SNAP must resolve $27\times35=945$ lines $\chi_a a+\chi_{a'}a'$, counting the eight guard levels of $\ket{a'}_{27}$, for example with $\chi_a=35\chi_{a'}$. The smallest line spacing, and therefore the duration, can then be the same as for a SNAP gate on one cavity, but the pulse has about 27 times as many tones, and the drive power and the spectral width grow accordingly. We have not compiled these joint circuits, and whether such a gate is practical, or whether another scheme, such as mapping the control digit onto the ancilla transmon, is cheaper, is left for future work."))
if P_THR:
    hw_reps.append(("require $p\\le4.5\\times10^{-5}$, $3.8\\times10^{-6}$, and $3.1\\times10^{-7}$",
                    f"require $p\\le{P_THR[0]}$, ${P_THR[1]}$, and ${P_THR[2]}$"))
H["HW-01r2"] = sub(rA["HW-01"], hw_reps)
# ---------------- OL-01 rev 2
BIB = "".join(open(f"/tmp/claude-1000/-home-hlamm-Desktop-QC-discrete-gates-s108-qudits/b5213988-c146-4698-81c5-ad9e3a6d412f/scratchpad/bib/{i}.bib").read().strip() + "\n\n"
              for i in ("1512.01098", "1812.01617", "2001.00024", "2005.12688"))
ol = sub(rA["OL-01"], [
    ("The trace and phase gates are diagonal and consist of four SNAP gates conditioned on $\\ket{b}_4$,",
     "The trace and phase gates are diagonal and each is a single joint SNAP on $\\ket{a}_{27}\\ket{b}_4$,"),
    ("requires 1970, 2248, and 2520 layers", "requires 1955, 2233, and 2505 layers"),
    ("may make these errors incoherent.", "may make these errors incoherent~\\cite{Wallman:2015uzh}."),
    ("which can be used for error detection and mitigation.",
     "which can be used for error detection and mitigation~\\cite{Stryker:2018efp,Halimeh:2019svu,Lamm:2020jwv}."),
    ("also require a two-cavity control scheme, which we have not costed.",
     "rely on a joint SNAP gate on two $d=27$ cavities (\\cref{sec:hardware}), which we have assumed but not compiled."),
    ("Both contain $\\Delta(27)$ as a normal subgroup,",
     "Both contain $\\Delta(27)$ as a normal subgroup~\\cite{Perez:2025cxl,Gustafson:2026bkx},"),
    ("@article{Champion:2024wlh,", BIB + "@article{Champion:2024wlh,")])
H["OL-01r2"] = ol
# ---------------- QP-01 rev 2: captions name the value controls
qp = sub(rA["QP-01"], [
    ("\\caption{FFT over $\\Delta(54)$ on $\\ket{a}_{27}\\ket{b}_4$.",
     "\\caption{FFT over $\\Delta(54)$ on $\\ket{a}_{27}\\ket{b}_4$, with $b=2b_1+b_0$. The twiddle $T_{\\Delta(54)}$ acts on $\\ket{a}_{27}$ when $b_1=1$ (black box)."),
    ("\\caption{FFT over $\\ds$ on $\\ket{a}_{27}\\ket{b}_4$.",
     "\\caption{FFT over $\\ds$ on $\\ket{a}_{27}\\ket{b}_4$. The twiddle pieces $\\Lambda(U)$, $\\Lambda(V)$, and $\\Lambda(\\bar V)$ act on $\\ket{a}_{27}$ when $b_0=1$ (black boxes).")])
H["QP-01r2"] = qp

# checks: every old occurs once in the current file; no overlap within the round
for k, hs in H.items():
    for h in hs:
        src = (ROOT / h["file"]).read_text()
        assert src.count(h["old"]) == 1, (k, h["old"][:80], src.count(h["old"]))
json.dump(H, open(B / "hunks_r13.json", "w"), indent=1, ensure_ascii=False)
print({k: len(v) for k, v in H.items()})

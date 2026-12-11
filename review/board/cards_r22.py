r"""Round 22: AB-01, Henry's annotations on the abstract (main_draft.pdf p.1, saved as review/board/annotated/main_draft_r22.pdf):
highlight 'd=27 and a d=4 qudit' + note 'name them here in greek way too'; strike 'Since ... no unused states.';
highlight 'on bosonic modes' + note 'can we say we take as our gateset snap+d + joint-snap (or whatever entanglers we presume)';
strike 'with its four links', '1941, 2220, and', 'of all pieces add up to'; strike the sentence on the uncompiled joint SNAP;
highlight 'error per layer' + note 'what kind of error? is this with or without noise';
highlight 'takes milliseconds' + note 'placing hardware constraints or benchmark? maybe say how this informs the future hardware'.
Sequential on top of round 21 (main_r21_preview.tex).  Run from s108_qudits: python3 review/board/cards_r22.py"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "review/board/main_r21_preview.tex").read_text()
a0 = tex.index("\\begin{abstract}\n") + len("\\begin{abstract}\n"); a1 = tex.index("\n\\end{abstract}")
OLD = tex[a0:a1]
NEW = (r"We construct the primitive gates for simulations of SU(3) gauge theories with the 108-element discrete subgroup"
       r" $\ds$ on a register of a quheptacosadit ($d=27$) and a ququart ($d=4$). The inversion and multiplication gates"
       r" are built from a conjugation gate controlled by the ququart, the trace and phase gates are single joint SNAP"
       r" gates, and the Fourier transform follows a chain of subgroups of $\ds$. As native gates we take SNAP and"
       r" displacement gates on each bosonic mode and, as the entangling gate, a joint SNAP gate on two modes. We compile"
       r" every piece into layers of these gates, with fidelities evaluated on 120 Fock levels. One Trotter step of a"
       r" single plaquette then requires 2455 layers when the total infidelity of the compiled pieces is at most"
       r" $10^{-3}$. These numbers set targets for hardware. With the fastest measured SNAP gates one Trotter step takes"
       r" milliseconds, and a total error of 1\% per step requires a hardware error per layer, from noise such as photon"
       r" loss and transmon decoherence, of about $4\times10^{-6}$. For photon loss alone this means a cavity lifetime of"
       r" about 5~s at a layer time of $1.5~\mu$s.")
assert tex.count(OLD) == 1
H = {"AB-01": [dict(file="paper/main.tex", old=OLD, new=NEW)]}
tex = tex.replace(OLD, NEW)
json.dump(H, open(ROOT / "review/board/hunks_r22.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r22_preview.tex").write_text(tex)
print("AB-01 1 hunk"); print(OLD); print("---"); print(NEW)

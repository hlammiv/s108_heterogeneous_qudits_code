r"""Round 21: NU-04 (T27 L12 bump fixed by padded LM, results_lm11p: single-plaquette step at eps=1e-3 2461 -> 2455,
per site 1976 -> 1974, 'about 27%' -> 'about 26%' (2455/1941 = 1.265); Table I, wall-clock cells and thresholds unchanged),
JS-01 (joint SNAP on two d=27 cavities compiled for the multiplication piece controlled by p: target CMP = [MP, I],
results_cmp, results_cmp_lm, results_cmp_lm2; controlled block I = 2.4e-2, 1.1e-2, 3.9e-3, 1.0e-3, 3.6e-4, 8.9e-5 at
N = 18..28; MP alone 2.4e-2, 9.7e-3, 2.8e-3, 1.7e-3, 5.9e-4, 1.7e-4; identity block <= 1.1e-4 for N >= 18),
LB-01 (analysis/lindblad_loss.py: p_eff = 0.97-1.00 nbar kappa t_L, nbar = 13.1-13.3, 5 circuits, kappa t_L <= 1e-4).
Sequential on top of round 20 (review/board/main_r20_preview.tex).  Run from s108_qudits:
python3 review/board/cards_r21.py  -> hunks_r21.json, main_r21_preview.tex"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "review/board/main_r20_preview.tex").read_text()
H = {}


def card(key, R):
    global tex
    H[key] = []
    for a, b in R:
        assert tex.count(a) == 1, (key, a[:70], tex.count(a))
        H[key].append(dict(file="paper/main.tex", old=a, new=b)); tex = tex.replace(a, b)


card("NU-04", [
    ("requires 1941, 2220, and 2461 layers when", "requires 1941, 2220, and 2455 layers when"),
    ("one Trotter step costs 1941, 2220 and 2461 layers", "one Trotter step costs 1941, 2220 and 2455 layers"),
    ("a Trotter step costs 1545 (1772, 1976) layers per site", "a Trotter step costs 1545 (1772, 1974) layers per site"),
    (r"adds about 27\% to the single-plaquette step", r"adds about 26\% to the single-plaquette step"),
    ("with its four links (1941, 2220, and 2461 layers)", "with its four links (1941, 2220, and 2455 layers)"),
    ("its four links requires 1941, 2220, and 2461 layers for", "its four links requires 1941, 2220, and 2455 layers for"),
])
card("JS-01", [
    (r"We have not compiled these joint circuits, and whether such a gate is practical,",
     r"We have compiled one of these joint circuits, the multiplication piece controlled by $p$, with shared"
     r" displacements and two sets of SNAP phases, one for the nine control levels with $p=v$ and one for the other 18."
     r" On the controlled block it reaches $\mathcal{I}\le10^{-2}$ at $N=22$ and $\mathcal{I}\le10^{-3}$ at $N=26$,"
     r" compared with $N=20$ and $N=26$ for the uncontrolled piece, and the identity block is reproduced with"
     r" $\mathcal{I}<10^{-4}$ at these depths. A controlled piece therefore costs at most two more layers"
     r" than the uncontrolled one, which supports the assumption of \cref{tab:data}. Whether such a gate is practical,"),
    (r"(\cref{sec:hardware}), which we have assumed but not compiled. We leave both to future work.",
     r"(\cref{sec:hardware}). We have compiled one of them and found the depth of the uncontrolled piece to within two"
     r" layers, but such a gate has not been demonstrated. We leave the compilation of consecutive pieces as one circuit"
     r" to future work."),
])
card("LB-01", [
    (r"$T_1^c$ is the cavity lifetime, and $\bar n=13$.",
     r"$T_1^c$ is the cavity lifetime, and $\bar n=13$. We have checked the cavity term by simulating photon loss on five"
     r" compiled circuits, $\Uc$ at $N=20$ and 24, $U^{-1}_{d=27}$ at $N=30$, and the multiplication piece controlled by"
     r" $p$ at $N=24$ and 44, with the exact amplitude-damping channel acting during each layer of duration $t_L$. For"
     r" $t_L/T_1^c\le10^{-4}$ the infidelity of every circuit is $1-(1-\mathcal{I}_0)e^{-Np}$ with"
     r" $p=\bar n\,t_L/T_1^c$ to within 1\%, where $\mathcal{I}_0$ is the infidelity without loss and $\bar n=13.1$--$13.3$"
     r" is the mean photon number during the circuit. Photon loss alone therefore requires $T_1^c\ge\bar n\,t_L/p$, which"
     r" for $t_L=1.55~\mu$s is 0.46, 5.3, and 60~s for $E\le0.1$, $0.01$, and $10^{-3}$ (top axis of"
     r" \cref{fig:error_budget})."),
])
json.dump(H, open(ROOT / "review/board/hunks_r21.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r21_preview.tex").write_text(tex)
print({k: len(v) for k, v in H.items()}, "hunks")

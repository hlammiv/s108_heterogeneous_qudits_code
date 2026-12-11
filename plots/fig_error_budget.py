"""Total error of one Trotter step of the single-plaquette system (1 plaquette + 4 links): synthesis budget eps plus hardware error per layer (prototype).

Model: E(eps, p) = 1 - (1 - eps) exp(-N(eps) p), N(eps) = layers per step of the single plaquette (plots/data/cost_vs_eps.csv), p = error per
SNAP-displacement layer. Hardware (reports/Cavity qudit gate times verified.md): p measured directly (Kudra 2022), or
p = t_S (1/2T1q + 1/2T2q) [Heeres 2015 estimate] + nbar (t_S + t_D)/T1c with nbar = 13 (mean photon number of a d = 27
register) and t_D = 50 ns. Idle cavities, measurement and two-cavity gates are not included.
(a) E vs eps for fixed p; (b) min over eps of E vs p, with present hardware (shaded).
Output: figures/error_budget.pdf (+ .png), one column.  Run: python3 plots/fig_error_budget.py
"""
import csv, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from scipy.optimize import brentq  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from paper_style import DATA, MARKERS, OI, COL_W, save  # noqa: E402

NBAR, TD, T1C_SRF = 13, 0.05, 20e3   # times in us


def p_est(tS, T1q, T2q, T1c):
    return tS * (1 / (2 * T1q) + 1 / (2 * T2q)) + NBAR * (tS + TD) / T1c


HW = [  # label, p, (t_S, T_q) for panel (c) or None
    ("Kudra 2022 (3D, meas. layer)", 0.035, None),
    ("Landgraf 2024 (3D)", p_est(2.06, 110, 105, 1000), None),
    ("Kim 2025 (SRF, $t_S=2\\pi/\\chi$)", p_est(14.1, 147, 206, 20600), (14.1, 170)),
    ("You 2025 (SRF, Floquet SNAP, sim.)", p_est(1.5, 300, 273, 30000), (1.5, 285)),
]
KW = dict(fontsize=6.5, frameon=False, handletextpad=0.4, labelspacing=0.3)


def main():
    rows = [(float(r["eps"]), int(r["plaq4"])) for r in csv.DictReader(open(DATA / "cost_vs_eps.csv")) if r["plaq4"]]
    eps, N = map(np.array, zip(*rows))
    E = lambda p: 1 - (1 - eps) * np.exp(-N * np.asarray(p)[..., None])
    fig, (a, b) = plt.subplots(2, 1, figsize=(COL_W, 4.6), constrained_layout=True)
    # (a)
    for k, p in enumerate([1e-5, 1e-6, 1e-7, 0.0]):
        lab = r"$p=0$ (synthesis only)" if p == 0 else rf"$p=10^{{{int(np.log10(p))}}}$"
        e = E(p)
        a.plot(eps, e, color=OI[k], lw=1.0, label=lab, ls="--" if p == 0 else "-")
        if p: i = np.argmin(e); a.plot(eps[i], e[i], marker=MARKERS[k], color=OI[k], ms=3.5, mfc="none")
    a.set_xscale("log"); a.set_yscale("log"); a.set_ylim(5e-5, 1)
    a.set_xlabel(r"synthesis budget $\varepsilon$"); a.set_ylabel("error per Trotter step")
    a.legend(loc="upper left", **KW); a.text(0.97, 0.05, "(a)", transform=a.transAxes, ha="right")
    # (b)
    ps = np.logspace(-9, -1, 300); Em = E(ps).min(axis=1)
    # largest p with min_eps E(p) <= lev, solved exactly (round 18: the grid lookup argmax(Em > lev) returned the first
    # failing grid point, one step of 1.06 too high: 3.5e-7 instead of 3.33e-7)
    p_max = lambda lev: brentq(lambda p: E(p).min() - lev, 1e-12, 1e-1)
    b.plot(ps, Em, color=OI[0], lw=1.1, label=r"$\min_\varepsilon E$")
    b.axvspan(min(h[1] for h in HW), max(h[1] for h in HW), color="0.88", lw=0)
    for k, (lab, p, _) in enumerate(HW):
        b.plot(p, 2.5e-5 * 2.2 ** k, ls="none", marker=MARKERS[k + 1], color=OI[k + 1], ms=3.5, mfc="none", label=lab)
    for lev in (1e-2, 1e-3):
        pr = p_max(lev); b.plot([pr, pr, 1e-9], [1e-5, lev, lev], color="0.4", lw=0.6, ls=":")
    b.set_xscale("log"); b.set_yscale("log"); b.set_ylim(1e-5, 2); b.set_xlim(1e-9, 1e-1)
    b.set_xlabel(r"hardware error per SNAP-displacement layer $p$"); b.set_ylabel(r"$\min_\varepsilon$ error per Trotter step")
    b.legend(loc="upper left", **KW); b.text(0.03, 0.05, "(b)", transform=b.transAxes)
    top = b.secondary_xaxis("top", functions=(lambda p: 1 / np.maximum(p, 1e-30), lambda T: 1 / np.maximum(T, 1e-30)))
    top.set_xlabel(r"coherence time needed for a $1\,\mu$s layer, $t_L/p$ ($\mu$s)", fontsize=7)
    save(fig, "error_budget")
    for lab, p, _ in HW: print(f"  p = {p:.2e}  E_min = {E(p).min():.3f}  {lab}")
    for lev in (1e-1, 1e-2, 1e-3): print(f"  E_min <= {lev:g} needs p <= {p_max(lev):.2e}")


if __name__ == "__main__":
    main()

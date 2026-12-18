"""Total error of one Trotter step of the single-plaquette system (1 plaquette + 4 links): synthesis budget eps plus hardware error per layer (prototype).

Model: E(eps, p) = 1 - (1 - eps) exp(-N(eps) p), N(eps) = layers per step of the single plaquette (plots/data/cost_vs_eps.csv), p = error per
SNAP-displacement layer. Hardware (literature values, see the paper, Sec. XI): p measured directly (Kudra 2022), or
p = t_S (1/2T1q + 1/2T2q, T2q = Ramsey, RF-11) [Heeres 2015 estimate] + nbar (t_S + t_D)/T1c with nbar = 13 (mean photon number of a d = 27
register) and t_D = 50 ns. Idle cavities, measurement and two-cavity gates are not included.
Round 19: one panel. min over eps of E vs p (thick), fixed-eps curves (gray), required p for E = 0.1, 0.01, 0.001,
present devices on the curve, top axis = cavity T1 for which photon loss alone gives p (p = nbar t_L/T1c, analysis/lindblad_loss.py).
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
    ("Kudra 2022 (measured)", 0.035, None),
    ("Landgraf 2024", p_est(2.06, 110, 48, 1000), None),
    ("Kim 2025, $t_S=2\\pi/\\chi$", p_est(14.1, 147.4, 47.3, 20600), (14.1, 170)),
    ("You 2025 (simulated)", p_est(1.5, 300, 273, 30000), (1.5, 285)),
]
from paper_style import LEGEND_KW as KW  # noqa: E402


def main():
    rows = [(float(r["eps"]), int(r["plaq4"])) for r in csv.DictReader(open(DATA / "cost_vs_eps.csv")) if r["plaq4"]]
    eps, N = map(np.array, zip(*rows))
    E = lambda p: 1 - (1 - eps) * np.exp(-N * np.asarray(p)[..., None])
    p_max = lambda lev: brentq(lambda p: E(p).min() - lev, 1e-12, 1e-1)   # exact (round 18)
    ps = np.logspace(-9, -1, 400); Em = E(ps).min(axis=1)
    fig, ax = plt.subplots(figsize=(COL_W, 2.9), constrained_layout=True)
    # fixed synthesis budgets: floor at eps for small p, hardware-limited N(eps) p for large p
    for k, e0 in enumerate((1e-1, 1e-2, 1e-3)):
        i = np.argmin(abs(np.log(eps / e0)))
        ax.plot(ps, 1 - (1 - eps[i]) * np.exp(-N[i] * ps), color="0.6", lw=0.7, ls=(0, (1 + k, 1.5)),
)
        ax.text(1.3e-9, eps[i] / 1.15, rf"$\varepsilon=10^{{{int(np.log10(e0))}}}$", fontsize=6, color="0.45", va="top")
    ax.plot(ps, Em, color=OI[0], lw=1.3, label=r"best $\varepsilon$ for each $p_L$")
    # required p for E = 0.1, 0.01, 0.001
    for lev in (1e-1, 1e-2, 1e-3):
        pr = p_max(lev)
        ax.plot(pr, lev, "o", color=OI[0], ms=3.5)
        ax.annotate(rf"$p_L\leq{pr/10**np.floor(np.log10(pr)):.1f}\times10^{{{int(np.floor(np.log10(pr)))}}}$", (pr, lev),
                    xytext=(-5, 3), textcoords="offset points", fontsize=6.5, color=OI[0], ha="right", va="bottom")
    # present devices, placed on the curve
    ax.axvspan(min(h[1] for h in HW), max(h[1] for h in HW), color="0.9", lw=0)
    ax.text(np.sqrt(min(h[1] for h in HW) * max(h[1] for h in HW)), 2.2e-4, "present\ndevices", fontsize=6,
            ha="center", color="0.35")
    for k, (lab, p, _) in enumerate(HW):
        ax.plot(p, E(p).min(), ls="none", marker=MARKERS[k + 1], color=OI[k + 1], ms=3.5, mfc="none", label=lab)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(1e-9, 1e-1); ax.set_ylim(1e-4, 2)
    ax.set_xlabel(r"hardware error per layer $p_L$"); ax.set_ylabel(r"error per Trotter step $E_{\rm step}$")
    ax.legend(loc="lower right", bbox_to_anchor=(0.87, 0.0), **KW)
    # cavity lifetime that photon loss alone allows: p = nbar t_L / T1c (checked by analysis/lindblad_loss.py)
    tL = 1.5 + TD
    top = ax.secondary_xaxis("top", functions=(lambda p: NBAR * tL * 1e-6 / np.maximum(p, 1e-30),
                                               lambda T: NBAR * tL * 1e-6 / np.maximum(T, 1e-30)))
    top.set_xlabel(rf"$T_1^c$ (s) with photon loss as the only error, $t_L={tL:.2f}\,\mu$s", fontsize=7)
    save(fig, "error_budget")
    for lab, p, _ in HW: print(f"  p = {p:.2e}  E_min = {E(p).min():.3f}  {lab}")
    for lev in (1e-1, 1e-2, 1e-3): print(f"  E_min <= {lev:g} needs p <= {p_max(lev):.2e}  (T1c >= {NBAR*tL*1e-6/p_max(lev):.2g} s)")
    # duration of one Trotter step (Sec. XI): one SNAP + one 50 ns displacement per layer, serial; N at the nearest eps of
    # cost_vs_eps.csv (the text uses the exact budgets of Table IV, derive_costs.out: 1936, 2206, 2437)
    Ns = {e0: N[np.argmin(abs(np.log(eps / e0)))] for e0 in (1e-1, 1e-2, 1e-3)}
    for lab, tS in (("Kudra 2022", 0.5), ("Landgraf 2024", 2.06), ("2pi/chi, Kim 2025", 14.1)):
        print(f"  step duration, t_S = {tS} us ({lab}): " + ", ".join(f"eps={e0:g}: {n*(tS+TD)*1e-3:.2f} ms" for e0, n in Ns.items()))


if __name__ == "__main__":
    main()

r"""Round 23: CS-01, control-error sensitivity (analysis/control_sensitivity.py, .csv, .out; 5 circuits: uconj N=20,24,
inv27 N=30, MP N=24,44; 64 levels; 16 draws).  Random SNAP phase errors: dI = (0.96-0.99) N s^2; random relative
displacement amplitude / phase errors: dI = (2.9-7.2) N s^2; tolerance for 3.8e-6 per layer: 2.0 mrad, 0.7-1.1e-3.
Systematic scale of all displacements by 1+delta: dI = (0.7-1.6)e2 delta^2 per circuit (MP: 1.5e-4 at N=24, 1.6e-4 at
N=44 for delta = 1e-3).  Run from s108_qudits: python3 review/board/cards_r23.py -> hunks_r23.json"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text()
A = r"(top axis of \cref{fig:error_budget})."
B = (A + r" We have also checked how sensitive the same five circuits are to control errors. Independent Gaussian errors"
     r" of standard deviation $\sigma$ on every SNAP phase increase the infidelity by $(0.96$--$0.99)\,N\sigma^2$, and"
     r" relative errors of the amplitude or the phase of every displacement increase it by $(3$--$7)\,N\sigma^2$. An"
     r" error per layer of $3.8\times10^{-6}$, as needed for $E\le0.01$, therefore requires SNAP phases accurate to"
     r" about 2~mrad and displacements accurate to about $10^{-3}$. A systematic miscalibration of all displacement"
     r" amplitudes by a factor $1+\delta$ increases the infidelity of a circuit by $(0.7$--$1.6)\times10^{2}\,\delta^2$,"
     r" almost independently of $N$.")
assert tex.count(A) == 1
json.dump({"CS-01": [dict(file="paper/main.tex", old=A, new=B)]}, open(ROOT / "review/board/hunks_r23.json", "w"), indent=1, ensure_ascii=False)
(ROOT / "review/board/main_r23_preview.tex").write_text(tex.replace(A, B)); print("CS-01 1 hunk")

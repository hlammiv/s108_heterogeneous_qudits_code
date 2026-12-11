"""Round 14: NU-01, numbers after the padded-seed LM passes (results_lm2/3/4) and the X4^2 recompile.
derive_costs.py: Table I rows unchanged; single-plaquette step 1955/2231/2466 (was 1955/2233/2505), per site
1552/1777/1979 (was 1552/1778/1997); fig_error_budget.py: E <= 1e-3 needs p <= 3.3e-7 (was 3.1e-7).
Run from s108_qudits:  python3 review/board/cards_r14.py   -> hunks_r14.json (key NU-01)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text()
R = [("one Trotter step costs 1955, 2233 and 2505 layers", "one Trotter step costs 1955, 2231 and 2466 layers"),
     ("a Trotter step costs 1552 (1778, 1997) layers per site", "a Trotter step costs 1552 (1777, 1979) layers per site"),
     (r"adds about 30\% to the single-plaquette step", r"adds about 25\% to the single-plaquette step"),
     ("with its four links (1955, 2233, and 2505 layers)", "with its four links (1955, 2231, and 2466 layers)"),
     (r"1.5~$\mu$s (simulated~\cite{You:2025efu}) & 3.0 & 3.5 & 3.9 \\", r"1.5~$\mu$s (simulated~\cite{You:2025efu}) & 3.0 & 3.5 & 3.8 \\"),
     (r"2.06~$\mu$s (measured~\cite{Landgraf:2023ogf}) & 4.1 & 4.7 & 5.3 \\", r"2.06~$\mu$s (measured~\cite{Landgraf:2023ogf}) & 4.1 & 4.7 & 5.2 \\"),
     (r"and $3.1\times10^{-7}$, respectively", r"and $3.3\times10^{-7}$, respectively"),
     ("requires 1955, 2233, and 2505 layers", "requires 1955, 2231, and 2466 layers")]
H = []
for a, b in R:
    assert tex.count(a) == 1, (a, tex.count(a))
    H.append(dict(file="paper/main.tex", old=a, new=b))
json.dump({"NU-01": H}, open(ROOT / "review/board/hunks_r14.json", "w"), indent=1, ensure_ascii=False)
print(len(H), "hunks")

"""Round 15: NU-02, numbers after the d=4 recompiles (our pipeline, SNAP_D=4) and the two padded-LM cascade passes
(results_lm7p, results_lm8p) and the third pass (results_lm9p, rev 2).  derive_costs.py: U_x 121/151/173 (was 122),
U_F 73/90/103 (was 74/91/104); single-plaquette step 1941/2226/2463 (was 1955/2231/2466); plaquette 1153/1329/1494
(was 1159); link 160/186/214 (was 161/190/216); per site 1545/1774/1978 (was 1552/1777/1979); fig_error_budget.py:
E <= 1e-3 needs p <= 3.5e-7 (was 3.3e-7).  Wall-clock cells unchanged after rounding; 2463/1941 = 1.27 -> 'about 27%'.
Run from s108_qudits:  python3 review/board/cards_r15.py   -> hunks_r15.json (key NU-02)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text()
R = [(r"$ \mathfrak{U}_{\times} $ & 122 & 151 & 173 \\", r"$ \mathfrak{U}_{\times} $ & 121 & 151 & 173 \\"),
     (r"$ \mathfrak{U}_{F} $ & 74 & 91 & 104 \\", r"$ \mathfrak{U}_{F} $ & 73 & 90 & 104 \\"),
     ("one Trotter step costs 1955, 2231 and 2466 layers", "one Trotter step costs 1941, 2226 and 2463 layers"),
     ("costs 1159 (1329, 1494) layers and one link 161 (190, 216) layers", "costs 1153 (1329, 1494) layers and one link 160 (186, 214) layers"),
     ("a Trotter step costs 1552 (1777, 1979) layers per site", "a Trotter step costs 1545 (1774, 1978) layers per site"),
     ("with its four links (1955, 2231, and 2466 layers)", "with its four links (1941, 2226, and 2463 layers)"),
     (r"and $3.3\times10^{-7}$, respectively", r"and $3.5\times10^{-7}$, respectively"),
     (r"adds about 25\% to the single-plaquette step", r"adds about 27\% to the single-plaquette step"),
     ("requires 1955, 2231, and 2466 layers", "requires 1941, 2226, and 2463 layers")]
H = []
for a, b in R:
    assert tex.count(a) == 1, (a, tex.count(a))
    H.append(dict(file="paper/main.tex", old=a, new=b))
json.dump({"NU-02": H}, open(ROOT / "review/board/hunks_r15.json", "w"), indent=1, ensure_ascii=False)
print(len(H), "hunks")

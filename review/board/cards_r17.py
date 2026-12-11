"""Round 17: NU-03, numbers after the fourth padded-LM pass (results_lm10p: MP L16 4.3e-2 -> 3.7e-2, T27 L11 1.0e-3 ->
2.4e-5).  derive_costs.py: single-plaquette step 1941/2220/2461 (was 1941/2226/2463); link 160/186/213 (was 214);
per site 1545/1772/1976 (was 1774/1978); Table I U_F at 1e-3: 104 -> 103 (listed in NU-02 rev 2 but its hunk was not regenerated); rest of Table I, plaquette and error budget unchanged.  Wall clock at 1.5 us,
eps=0.01: 2220 x 1.55 us = 3.44 ms -> 3.4 (was 3.5); other cells unchanged.  2461/1941 = 1.27: 'about 27%' stays.
Run from s108_qudits:  python3 review/board/cards_r17.py   -> hunks_r17.json (key NU-03)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
tex = (ROOT / "paper/main.tex").read_text()
R = [(r"$ \mathfrak{U}_{F} $ & 73 & 90 & 104 \\", r"$ \mathfrak{U}_{F} $ & 73 & 90 & 103 \\"),   # missed by NU-02 rev 2
     ("one Trotter step costs 1941, 2226 and 2463 layers", "one Trotter step costs 1941, 2220 and 2461 layers"),
     ("one link 160 (186, 214) layers", "one link 160 (186, 213) layers"),
     ("a Trotter step costs 1545 (1774, 1978) layers per site", "a Trotter step costs 1545 (1772, 1976) layers per site"),
     ("with its four links (1941, 2226, and 2463 layers)", "with its four links (1941, 2220, and 2461 layers)"),
     ("requires 1941, 2226, and 2463 layers", "requires 1941, 2220, and 2461 layers"),
     (r"1.5~$\mu$s (simulated~\cite{You:2025efu}) & 3.0 & 3.5 & 3.8 \\", r"1.5~$\mu$s (simulated~\cite{You:2025efu}) & 3.0 & 3.4 & 3.8 \\")]
H = []
for a, b in R:
    assert tex.count(a) == 1, (a, tex.count(a))
    H.append(dict(file="paper/main.tex", old=a, new=b))
json.dump({"NU-03": H}, open(ROOT / "review/board/hunks_r17.json", "w"), indent=1, ensure_ascii=False)
print(len(H), "hunks")

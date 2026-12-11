#!/usr/bin/env python3
"""Round-7 card NT-01 (notation). Writes out_r7/NT-01.json and hunks_r7.json; checks anchors unique, no overlaps."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
M = "paper/main.tex"
H = []
def h(f, o, n): H.append({"file": f, "old": o, "new": n})
h(M, r"PSwap_{1,2}\ket{\beta_0,\beta_1,\beta_2}", r"P_{\rm SWAP(1,2)}\ket{\beta_0,\beta_1,\beta_2}")
h(M, "Let us define the following gates\n\\begin{equation}\n    D_{n_0,n_1,n_2}\\ket{\\beta}=\\ket{n_0\\beta_0+n_1\\beta_1 \\theta+n_2\\beta_2 \\theta^2 }\n\\end{equation}\nwhere $n_i=0$ means that $\\beta_i$ is left unchanged.",
  "Let us define the digit-multiplication gates\n\\begin{equation}\n    M_{(n_0,n_1,n_2)}\\ket{\\beta_0,\\beta_1,\\beta_2}=\\ket{\\tilde n_0\\beta_0,\\tilde n_1\\beta_1,\\tilde n_2\\beta_2}\\,,\n\\end{equation}\nwith $\\tilde n_i=n_i$ for $n_i\\neq0$ and $\\tilde n_i=1$ for $n_i=0$, so that the digits with $n_i=0$ are left unchanged.")
h(M, r"    D_{(0,2,0)}\ket{\beta_0,\beta_1,\beta_2}", r"    M_{(0,2,0)}\ket{\beta_0,\beta_1,\beta_2}")
h(M, r"acting first with the gate $ D_{(0,2,0)} $", r"acting first with the gate $ M_{(0,2,0)} $")
h(M, "After that it will be sufficient to define our gate acting like this\n\\begin{equation}\n    PT\\ket{\\beta}=\\ket{\\beta_0+\\beta_1\\beta_2, \\beta_1, \\beta_2}\n\\end{equation}",
  "After that it will be sufficient to define the gate $PT$, which adds the product of the last two digits to the first one,\n\\begin{equation}\n    PT\\ket{\\beta}=\\ket{\\beta_0+\\beta_1\\beta_2, \\beta_1, \\beta_2}\\,.\n    \\label{eq:pt}\n\\end{equation}")
h(M, r"built from $\mathrm{SUM}$ and the partial-trace gate $PT$.}", r"built from $\mathrm{SUM}$ and a two-register version of $PT$ (\cref{eq:pt}) that adds $rq'$ to $p'$.}")
h(M, "\\begin{equation}\n\\ket{a_0,a_1,a_2}\\ket{b_0,b_1} \\rightarrow \\ket{a_0,a_1,C^{a_0^0,b_1}SWAP_{(1,2)}(a_2)}\\ket{b_0,b_1} \\,.\n\\end{equation}",
  "\\begin{align}\n\\ket{a_0,a_1,a_2}\\ket{b_0,b_1} \\rightarrow{}& \\ket{a_0,a_1,C^{a_0^0,b_1}SWAP_{(1,2)}(a_2)}\\nonumber\\\\\n&\\otimes\\ket{b_0,b_1} \\,.\n\\end{align}")
for c in ("circuits/circ_uconj.tex", "circuits/circ_uconj_inv.tex"):
    h(c, r"\gate{D_{(0,2,0)}}", r"\gate{M_{(0,2,0)}}")
c = "circuits/circ_uinv_d27.tex"
h(c, r"\gate{D_{(2,0,0)}}", r"\gate{M_{(2,0,0)}}")
h(c, r"\gate{D_{(0,2,0)}}", r"\gate{M_{(0,2,0)}}")
h(c, r"\gate{D_{(0,0,2)}}", r"\gate{M_{(0,0,2)}}")
texts = {}
for x in H:
    t = texts.setdefault(x["file"], (ROOT / x["file"]).read_text()); assert t.count(x["old"]) == 1, (x["file"], x["old"][:70])
spans = {}
for x in H:
    i = texts[x["file"]].index(x["old"]); spans.setdefault(x["file"], []).append((i, i + len(x["old"])))
for f, ss in spans.items():
    ss.sort(); assert all(a[1] <= b[0] for a, b in zip(ss, ss[1:])), f
card = {"id": "NT-01", "kind": "edit", "chapter": "Sec. V C swap-gate circuits; Fig. mult_d27; Sec. VIII", "file": M, "flags": ["figure"], "rev": 1, "state": "needs", "answer": "", "order": 50,
  "note": "Notation: rename the digit gate D₍n₀,n₁,n₂₎ (clashes with the displacement D(α)), define PT properly, unify the partial-swap symbol, fix one overfull equation.",
  "why": "Problems:\n- D₍n₎ uses the letter of the displacement D(α), and its definition |n₀β₀+…⟩ zeroes the digits with nᵢ = 0.\n- PT is never named in the text; the mult_d27 caption calls it a \"partial-trace gate\", which it is not.\n- The text writes PSwap₁,₂ and the figures P_SWAP(1,2).\n- The T_Δ54 r-swap equation is 8.8 pt too wide.\n\nChanges:\n- D₍n₀,n₁,n₂₎ → M₍n₀,n₁,n₂₎ (digit multiplication), with a definition that leaves nᵢ = 0 digits unchanged; same rename in circ_uconj, circ_uconj_inv, circ_uinv_d27.\n- PT gets one sentence and a label (eq:pt); the mult_d27 caption says it uses a two-register PT that adds rq′ to p′.\n- PSwap₁,₂ → P_SWAP(1,2) as in the figures.\n- The wide equation is split over two lines.\n\nNo equation content changes.",
  "current": "\n…\n".join(x["old"] for x in H if x["file"] == M), "proposed": "\n…\n".join(x["new"] for x in H if x["file"] == M)}
(HERE / "out_r7").mkdir(exist_ok=True); (HERE / "out_r7" / "NT-01.json").write_text(json.dumps(card, indent=1, ensure_ascii=False))
(HERE / "hunks_r7.json").write_text(json.dumps({"NT-01": H}, indent=1, ensure_ascii=False))
print(len(H), "hunks ok")

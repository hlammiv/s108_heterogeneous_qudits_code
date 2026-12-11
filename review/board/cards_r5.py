#!/usr/bin/env python3
"""Round-5 cards (FP-xx): the three FFT infidelity figures rebuilt from verified circuits of the corrected stage targets.
Writes out_r5/<id>.json (board docs) and hunks_r5.json. Hunk files are relative to the s108_qudits root.
Checks each old text occurs exactly once in main.tex, that FP hunks don't overlap each other, and that they don't
overlap the pending cards' spans (any hunks.json / hunks_r4.json hunk whose old text is still in main.tex).
Data: plots/data/build_fft_csvs.py (its printout is the evidence quoted in the cards)."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
M = "paper/main.tex"
CARDS = []

def card(**k):
    k.setdefault("rev", 1); k.setdefault("state", "needs"); k.setdefault("flags", []); k.setdefault("answer", "")
    k["order"] = len(CARDS) + 1; CARDS.append(k)

def h(old, new, file=M):
    return {"file": file, "old": old, "new": new}

# ---------------------------------------------------------------- FP-01 the three FFT figures (no text hunks)
card(id="FP-01", kind="edit", chapter="Sec. Resource cost: Figs. infid_fft_delta27/54/sigma108", file=M, flags=["figure", "script"],
     note="The three FFT infidelity figures now plot verified circuits of the corrected stage targets (best of recompile_fft, recompile_joint and the archive per depth); captions unchanged.",
     why="Finding:\n"
         "- Six of Denis's archive series were compiled for wrong targets. F(his stored target, correct target): T_Δ27 0.000, DFT_Δ27 0.012, T_Δ54 0.309, Λ(U) 0.549, Λ(V) 0.556, Λ(V̄) 0.556 (build_fft_csvs.py §1; analysis/uf_assembly_check.py; review/adversarial/fft/VERDICT.md C2).\n"
         "- His circuits for those six score at most 0.002 / 0.037 / 0.309 / 0.549 / 0.556 / 0.556 against the correct target (§3).\n"
         "- FFT_Z3, H on b_hi, H on b_lo: his stored targets equal the correct ones (F = 1), so his data stays.\n"
         "- Λ(V), Λ(V̄): his target differs only by the diagonal i on a = 9..17 (18..26). His circuits plus that phase in the last SNAP are valid at the same depth; they win at L = 15 (Λ(V)) and L = 1, 10 (Λ(V̄)).\n"
         "- Three of his FFT_Z3 points (L = 25, 35, 40) fail the 120-level check (F35 − F120 = 1.5e-3, 1.4e-3, 3.2e-3) and are dropped.\n"
         "What changes:\n"
         "- plots/data/fft_*.csv are now written by plots/data/build_fft_csvs.py: every circuit rebuilt with sd_compiler.circuit_matrix, F at N+8 and at 120 levels, best F per depth, source column.\n"
         "- First depth with 1−F ≤ 0.1/0.01/0.001, old → new: T_Δ27 110/110/110 → 15/15/15; DFT_Δ27 60/70/70 → 58/58/58 (only L ≥ 58 compiled); FFT_Z3 25/35/40 → 30/50/50 (failing points dropped).\n"
         "- T_Δ54 6/8/15 → 6/8/12; Λ(U) 5/10/15 → 4/7/10; Λ(V) 12/12/15 → 4/7/11; Λ(V̄) 5/10/10 → 5/8/10; DFT_Δ54 4/4/4 and DFT_Σ 2/3/4 unchanged.\n"
         "- Σ(36×3) legend: Λ(U), Λ(V) block iV, Λ(V̄) block iV̄ (was T: U, V, V⁻¹), matching the circuit figure and the text.\n"
         "- Captions checked: they say 'compiled stages' only, still true. No caption hunk.\n"
         "Still open:\n"
         "- recompile_joint FFT_Z3, DFT27 (L = 2..60) and T27 (L = 2..30) are running on lenore. Rerun build_fft_csvs.py and the three fig scripts when they export; DFT_Δ27 below L = 58 and FFT_Z3 will likely move.\n"
         "- Table I / derive_costs.py are not touched here.",
     hunks=[])

# ---------------------------------------------------------------- FP-02 'T_Delta27 most costly' no longer true
card(id="FP-02", kind="edit", chapter="Sec. Gate-matrices (Δ(27) FFT paragraph)", file=M, flags=["number"],
     note="'T_Δ(27) will be the most costly gate' is false for the corrected target: it reaches 1−F ≤ 10⁻³ at 15 layers, FFT_Z3 needs 50.",
     why="Finding:\n"
         "- The claim came from Denis's T_Δ27 series (1−F ≤ 10⁻³ first at L = 110), which was a bare digit shift, not q → q+pr (VERDICT.md C2).\n"
         "- Corrected T_Δ27 (recompile_fft, his compiler): 1−F = 1.2e-4 at L = 15, the shallowest depth compiled.\n"
         "- FFT_Z3 reaches 10⁻³ at L = 50; DFT_Δ27 is only compiled from L = 58 so far.\n"
         "What changes:\n"
         "- Drop the cost claim; keep the definition of T_Δ(27).\n"
         "- Which stage is most costly is settled once the lenore run (FFT_Z3 and DFT27 at L = 2..60, T27 at L = 2..30) lands; a sentence can be added then.",
     hunks=[h("of the levels of $\\ket{a}_{27}$, and it will be the most costly gate in terms of its decomposition in SNAP and displacement gates compared to the others.",
              "of the levels of $\\ket{a}_{27}$.")])

# ---------------------------------------------------------------- write and check
out = HERE / "out_r5"; out.mkdir(exist_ok=True)
text = (ROOT / M).read_text()
hunks, spans = {}, []
for c in CARDS:
    hs = c.pop("hunks", [])
    if hs:
        hunks[c["id"]] = hs
        c["current"] = "\n…\n".join(x["old"] for x in hs); c["proposed"] = "\n…\n".join(x["new"] for x in hs)
    for x in hs:
        assert x["file"] == M
        n = text.count(x["old"]); assert n == 1, (c["id"], n, x["old"][:70])
        i = text.index(x["old"]); spans.append((i, i + len(x["old"]), c["id"]))
    (out / f"{c['id']}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False))
# pending (not yet applied) hunks of earlier rounds: those whose old text is still in main.tex
pend_ids = []
for f in ("hunks.json", "hunks_r4.json"):
    for pid, hs in json.loads((HERE / f).read_text()).items():
        if all(text.count(x["old"]) == 1 for x in hs if x["file"] == M) and any(x["file"] == M for x in hs):
            pend_ids.append(pid)
            for x in hs:
                i = text.index(x["old"]); spans.append((i, i + len(x["old"]), pid))
spans.sort()
for a, b in zip(spans, spans[1:]):
    assert a[1] <= b[0], ("overlap", a[2], b[2], text[b[0]:b[0] + 60])
(HERE / "hunks_r5.json").write_text(json.dumps(hunks, indent=1, ensure_ascii=False))
print(len(CARDS), "cards;", sum(len(v) for v in hunks.values()), f"hunks; all anchors unique, no overlaps (incl. pending {pend_ids})")

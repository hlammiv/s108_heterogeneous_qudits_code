#!/usr/bin/env python3
"""Round-8 cards: PL-01 (inverse and multiplication plots; CJ-01 rev 4 + IN-01 rev 3 combined) and FP-01 rev 2 (FFT plots
after the CP-01b export). Writes out_r8/<id>.json (board docs) and hunks_r8.json. Hunk files are relative to s108_qudits.
Checks each old text occurs exactly once in main.tex, that the round-8 hunks don't overlap each other, and that they don't
overlap the pending cards' hunks: MT-01, EN-01r2 (hunks.json), FP-02 (hunks_r5.json), VP-02..05 (hunks_r6.json),
NT-01 (hunks_r7.json); each of those must still apply (old text found exactly once).
Data: plots/data/build_inv_mult_csvs.py and plots/data/build_fft_csvs.py (their printouts are the evidence quoted below)."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
M = "paper/main.tex"
CARDS = []


def card(**k):
    k.setdefault("rev", 1); k.setdefault("state", "needs"); k.setdefault("flags", []); k.setdefault("answer", "")
    CARDS.append(k)


def h(old, new, file=M):
    return {"file": file, "old": old, "new": new}


# ---------------------------------------------------------------- PL-01 inverse and multiplication figures (CJ-01 rev 4, IN-01 rev 3)
card(id="PL-01", rev=1, order=61, kind="edit", chapter="Sec. Resource cost: Figs. infid_inverse, infid_multiplication", file=M,
     flags=["figure", "script"], replaces=["CJ-01 (rev 4)", "IN-01 (rev 3)"],
     note="Inverse and multiplication plots rebuilt from verified circuits of the paper's targets (𝔘_conj = VhV⁻¹, true h → h⁻¹), with a new joint b-controlled 𝔘_conj series; one caption hunk.",
     why="Finding:\n"
         "- CJ-01: the archive 'Calcolo coniugata' target is V⁻¹hV and 'inversa della coniugata' is VhV⁻¹ (F = 1 each, build_inv_mult_csvs.py §1). The old plot labels 𝔘_conj and 𝔘_conj⁻¹ were swapped.\n"
         "- IN-01: the archive 'Calcolo inversa' target is (p,q,r) → (p+1,r,q). Its circuits reach at most F = 0.012 against the true h → h⁻¹ (§3), so they are dropped.\n"
         "- 120-level check (F35 − F120 ≤ 10⁻³) drops archive points: 𝔘_× by p at L = 15–60 (e.g. L = 30: 0.989 → 0.595), by q at L = 5 and 10, by r at L = 20, X₄² at L = 5 (0.948 → 0.094).\n"
         "- It also drops Denis's compiler on the true h⁻¹ (recompile/inv_a) at L = 10, 20, 25, 40 and 70.\n"
         "What changes:\n"
         "- New plots/data/build_inv_mult_csvs.py writes both CSVs. Every F is recomputed from the circuit JSON (sd_compiler.circuit_matrix) at N+8 and at 120 levels, with targets from analysis/s108.py. Best F per depth, plus a source column.\n"
         "- First depth with 1−F ≤ 0.1/0.01/0.001, old → new:\n"
         "- 𝔘_conj: 70/70/90 → 12/18/26 (recompile_joint; archive and recompile points only at L = 2, 5, 7 and 70–100).\n"
         "- 𝔘_conj⁻¹ (multiplication figure): the same circuits inverted, same F (recomputed against V⁻¹hV): 70/70/90 → 12/18/26.\n"
         "- U⁻¹_{d=27}: 25/30/50 (wrong target) → 12/20/28 (recompile_joint). Denis's compiler on the true target only reaches 30/30/–.\n"
         "- New series 'C𝔘_conj' (Σ_b |b⟩⟨b| ⊗ 𝔘_conj^b): one circuit with b-dependent SNAPs, F over all 108 states, 12/18/24 (recompile_joint/cuconj). It replaces the three value-controlled powers 𝔘_conj, 𝔘_conj², 𝔘_conj⁻¹ in both primitives (EN-01r2); its inverse gives the 𝔘_conj^{−b} of the inverse gate at the same F.\n"
         "- 𝔘_× by p: 30/40/60 → 14/22/30. By q: 10/15/20 → 9/12/16. By r: 20/40/80 → 13/22/30. All from recompile_joint; the archive survives only at r, L = 70–100.\n"
         "- U⁻¹_{d=4} 3/4/5, X₄² 4/6/6 and X₄ 4/5/5 are unchanged (archive and compile_powers, recomputed at the depths plotted before).\n"
         "- The inverse figure legend moves above the axes (four series), as in the multiplication figure.\n"
         "- Captions: the inverse caption gets the new series (hunk). The multiplication caption is still true, so no hunk.\n"
         "Not touched:\n"
         "- Table I and derive_costs.py. Figures sit in figures/ and are not synced to paper/ yet (./sync_figs.sh on accept).",
     hunks=[h(r"pieces of the generalized inverse gate: $\Uc$ and $U^{-1}_{d=27}$ on $\ket{a}_{27}$, and $U^{-1}_{d=4}$ on $\ket{b}_4$.}",
              r"pieces of the generalized inverse gate: $\Uc$ and $U^{-1}_{d=27}$ on $\ket{a}_{27}$, $U^{-1}_{d=4}$ on $\ket{b}_4$, and $\sum_b\ket{b}\bra{b}\otimes\Uc^{b}$ compiled as a single circuit whose SNAP phases depend on $b$ (fidelity over all 108 states).}")])

# ---------------------------------------------------------------- FP-01 rev 2: FFT figures after the CP-01b export
card(id="FP-01", rev=2, order=1, kind="edit", chapter="Sec. Resource cost: Figs. infid_fft_delta27/54/sigma108", file=M, flags=["figure", "script"],
     note="The three FFT infidelity figures plot verified circuits of the corrected stage targets (best of recompile_fft, recompile_joint and the archive per depth), now including the finished CP-01b run; captions unchanged.",
     why="Finding:\n"
         "- Six of Denis's archive series were compiled for wrong targets. F(his stored target, correct target): T_Δ27 0.000, DFT_Δ27 0.012, T_Δ54 0.309, Λ(U) 0.549, Λ(V) 0.556, Λ(V̄) 0.556 (build_fft_csvs.py §1; review/adversarial/fft/VERDICT.md C2).\n"
         "- FFT_Z3, H on b_hi, H on b_lo: his targets are correct. His circuits stay where they win; FFT_Z3 L = 25, 35, 40 fail the 120-level check.\n"
         "- Λ(V), Λ(V̄): his circuits with the diagonal phase put into the last SNAP are valid. They still win at L = 15 (Λ(V)) and L = 1, 10 (Λ(V̄)).\n"
         "- New since rev 1: recompile_joint FFT_Z3, DFT27, T27 (L = 2–60), and Denis's compiler on DFT27 at L = 3, 5, 7, 10 (F = 0.92290, 0.99485, 0.99980, 0.99992, the same at 120 levels).\n"
         "- recompile_joint FFT_Z3 L = 24, 28 fail the 120-level check and are dropped.\n"
         "What changes:\n"
         "- plots/data/fft_*.csv rebuilt by plots/data/build_fft_csvs.py. First depth with 1−F ≤ 0.1/0.01/0.001, archive → now:\n"
         "- T_Δ27 110/110/110 → 6/10/12 (recompile_joint at L ≤ 14 and 16–24; recompile_fft at 15, 20, ≥ 30). Rev 1 had 15/15/15.\n"
         "- DFT_Δ27 60/70/70 → 3/5/7 (recompile_joint; Denis's compiler at L = 5, 10, ≥ 58; his compiler alone gives the same 3/5/7). Rev 1 had 58/58/58.\n"
         "- FFT_Z3 25/35/40 → 20/26/32 (recompile_joint only). Rev 1 had 30/50/50.\n"
         "- T_Δ54 6/8/15 → 6/8/12; Λ(U) 5/10/15 → 4/7/10; Λ(V) 12/12/15 → 4/7/11; Λ(V̄) 5/10/10 → 5/8/10 (same as rev 1).\n"
         "- DFT_Δ54 4/4/4 and DFT_Σ 2/3/4 unchanged (archive).\n"
         "- Σ(36×3) legend: Λ(U), Λ(V) block iV, Λ(V̄) block iV̄ (was T: U, V, V⁻¹).\n"
         "- Captions checked: they say 'compiled stages' only, still true. No caption hunk.\n"
         "Related:\n"
         "- FP-02's evidence is out of date (FFT_Z3 at 50, DFT_Δ27 from 58). FFT_Z3 (32) is now the costliest Δ(27) stage at 10⁻³ (T_Δ27 12, DFT_Δ27 7). FP-02's hunk itself still stands.\n"
         "- Table I and derive_costs.py are not touched here.",
     hunks=[])

# ---------------------------------------------------------------- write and check
out = HERE / "out_r8"; out.mkdir(exist_ok=True)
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
# pending cards (not yet applied): every hunk must still apply, and must not overlap ours
PENDING = {"hunks.json": ["MT-01", "EN-01r2"], "hunks_r5.json": ["FP-02"], "hunks_r6.json": ["VP-02", "VP-03", "VP-04", "VP-05"],
           "hunks_r7.json": ["NT-01"]}
npend = 0
for f, ids in PENDING.items():
    d = json.loads((HERE / f).read_text())
    for pid in ids:
        for x in d[pid]:
            if x["file"] != M: continue
            n = text.count(x["old"]); assert n == 1, (pid, n, x["old"][:60])
            i = text.index(x["old"]); spans.append((i, i + len(x["old"]), pid)); npend += 1
spans.sort()
for a, b in zip(spans, spans[1:]):
    assert a[1] <= b[0], ("overlap", a[2], b[2], text[b[0]:b[0] + 60])
(HERE / "hunks_r8.json").write_text(json.dumps(hunks, indent=1, ensure_ascii=False))
print(len(CARDS), "cards;", sum(len(v) for v in hunks.values()), f"hunks; anchors unique, no overlaps with each other or with {npend} pending main.tex hunks "
      f"({', '.join(i for ids in PENDING.values() for i in ids)})")

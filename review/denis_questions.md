Hi Denis,

Thanks for the "Data and codes" archive. We rebuilt every circuit in it from the stored gates and redid the checks ourselves, so most of my earlier questions are settled. Only a few things need you.

Need from you:
- Acknowledgments: you added "Ministerial Decree no. 118/20239)". We changed it to 118/2023 (and "aknowledges" to "acknowledges"). Is 118/2023 right?
- Data availability: where should the circuit files, scripts and plot data go (your group's repository, or ours on GitHub)? The paper has a \todo for the URL.
- Swap-gate cycle lists (Sec. "Other gates"): the printed U_conj list was r <-> 2r and the inverse list followed the wrong formula w^{-p-qr}. We replaced both with lists checked against h -> V h V^-1 and h -> h^-1. Did your swap-gate counts use the old lists? The b-controlled swap count (60 + 1) is unchanged.

FYI, changed in the paper (details on our review board; happy to walk through any of them):
- Inverse on |a>_27: the archive target was (p,q,r) -> (p+1, r, q), not h -> h^-1. We recompiled the true inverse.
- U_conj: your "coniugata" circuits compile V^-1 h V = U_conj^-1. We kept the text's definition and replaced the plotted data with circuits for V h V^-1.
- FFT stages: T_Delta27, DFT_Delta27, T_Delta54, Lambda(S), Lambda(U), and the phases of Lambda(V), Lambda(Vbar) were changed so that U_F block-diagonalizes the group. Two of these (Lambda(U), the V blocks) come from 2408.00075 itself, not from your compiles.
- Phase gate: four b-controlled SNAPs (the irreps sit on all four b levels).
- Trace gate: four b-controlled SNAPs, exact, no ancilla. The X_7 ancilla scheme and its Table I row are gone.
- Compiler: your layer-by-layer compiler gets stuck for U_conj (F = (25/27)^2 from 30 to 80 layers), Lambda(Vbar) and DFT_Delta27 (F = 1/3, the identity, below 58 layers). A multi-start compile of all layers at once reaches 1-F <= 1e-3 at 26 layers for U_conj. Table I and the per-step total are being recomputed from verified circuits, so 15063 will change.

Thanks!
Henry

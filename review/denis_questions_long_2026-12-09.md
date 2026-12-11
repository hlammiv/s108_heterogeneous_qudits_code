Hi Denis,

Thanks for the "Data and codes" archive. We rebuilt every circuit in it from the stored gates. All 207 current circuits reproduce their stored fidelities, and 119 of the 133 plotted points match a circuit exactly. A few things need your input before we can finalize the figures and Table I.

1. Inverse on |a>_27 (folder Calcolo_inversa/Calcolo inversa)
   The stored target is the permutation (p,q,r) -> (p+1, r, q). That moves the identity, so it is not h -> h^{-1}, which is (p,q,r) -> (2p+qr, 2q, 2r) as in our 2405.05973.
   Is this target one stage of the U^{-1}_{d=27} circuit (the q<->r swap plus a shift of p)? If so, which stages make up the full inverse, and were the others compiled? If it was meant to be the full inverse, we are recompiling h -> h^{-1} with your settings now.

2. Trace row of Table I (145, 217, 289)
   These equal 36*L + 1 with L = 4, 6, 8 layers per X_7. The text describes 72 controlled X_7 to write the class, one SNAP, and 72 to uncompute. Where does the 36 come from?
   For reference, we found that 32 controlled X_7 suffice: start the ancilla in the Re Tr = -1/2 level, use 2 gates controlled by b alone, then 30 (a,b)-controlled corrections. We can switch the text to that if you agree.

3. Trace-class map (trace_gate/Trace_gate.ipynb)
   Your v0 formula is missing the third line of Eq. (vmap) in 2405.05973: "+ pbar1 tbar (q0 + qbar1)(r0 + rbar1)" (mod 2). Without it, a = 0 and a = 9 at b = 0 and b = 2 get swapped classes, and the identity is assigned -3/2. With it, the map matches the true Re Tr on all 108 elements, but only if p is read as p = 2 p0 + p1. With p = p0 + 2 p1, which is the encoding stated in 2405.05973 and used in your notebook, it matches 76/108. Which bit order did you intend? The class counts are unaffected. Can you confirm and fix it in the notebook?

4. U_conj convention
   The paper defines U_conj(h) = V h V^{-1}. Your target "coniugata" (plotted as U_conj) is V^{-1} h V, and "inversa della coniugata" (plotted as U_conj^{-1}) is V h V^{-1}. Which convention do you intend? We will either swap the plot labels or change the definition in the text.

5. U_conj^{-1} data in the multiplication plot
   The plotted values (multiplication.csv, and the a19/b19f arrays in minimizzazione.ipynb) appear only as typed numbers. No circuit in the archive or in the separate notebook produces them. The circuits in "calcolo inversa della coniugata" plateau near F = 0.856 from 25 to 100 layers, and there are no circuits at 7, 70, 90, 120 or 130 layers. The folders "10" and "20" both hold an 8-layer circuit. The separate snap_displacement_calcol_inversa_coniugata.ipynb holds the U_conj series (the same values as the inverse plot), not U_conj^{-1}. Were these runs done somewhere else, and can you send those circuit files? Also, the 20- and 40-layer values are identical (0.98551), which looks like a copy-paste.

6. Other plotted points without a matching circuit
   - U_conj at 50 layers (0.85663): no circuit in the archive.
   - Inverse on a at 30 layers: plotted 0.99259, but the circuit gives 0.85632.
   - twiddle_108_v_inverse_gate/48: the stored fidelity is 0.99994, but it recomputes to 0.232 against the folder's target. Was the target replaced after that run?

7. Table I and the 15063 total (minimizzazione.ipynb)
   We reran your notebook's selection. The printed depth choice for a budget of 0.1 reproduces its weighted infidelity exactly (0.09998785), and gives sum w_i n_i = 14583 gates. The paper says 15063, a difference of 480. Where does the extra 480 come from? Also, can you confirm that the weights (24, 6, 6, 12, 12, 12, 2 x 9, 1, 24, 24, 72) are the per-Trotter-step copy counts? For reference, the true minimum-gate choice under the same budget is 14548.

8. FFT stage targets and the output encoding of U_F
   We assembled U_F from your stage targets (analysis/uf_assembly_check.py). As stored they do not block-diagonalize the group. With the following changes it works exactly (blocks 1x4, 3x24, 4x8; H_E diagonal). Can you check each?
   - T_Delta27: the target is a shift of every digit by -1 with no control. We expected q -> q + p r.
   - DFT_Delta27: the target acts on p. We expected H_3 on r (the E digit).
   - Phi_Delta27: there is no target. It works only if the H_3 in H_3 chi^2 H_3^dag is the conjugate DFT.
   - T_Delta54: the r swap is controlled on p = 2. The text says p = 0, and only p = 0 works.
   - Lambda(S): it needs the phase on b = 3 for all a with p != 0 as well as a = 0, i.e. diag(1,1,1,i) on |b> alone. Controlling on a = 0 only (as in the text and figure) fails.
   - Lambda(U): your target cycles levels 1..8. It is exactly the inverse of the literal U circuit in 2408.00075, so you followed the reference. But it equals multiplication by -i in F_9 only if the levels are ordered by discrete log, not by a = 3q + r as in the other stages.
   - Lambda(V), Lambda(Vbar): your blocks are exactly V = -iH_3 and Vbar, as in the formula of 2408.00075. Once controlled, their phase matters, and the FFT only works with iV = H_3 and iVbar = -Hbar_3. So the reference formula is the problem, not your compile.
   With this U_F the irrep label is not b = k. The 1-d irreps sit at k = (0, 2, 1, 3) on b = 0..3, and the 3-d irreps at k = (1, 3, 2, 0). So the phase gate needs controlled SNAPs on all four b levels, not on b = 0, 2. Does this match the U_F you compiled?

Thanks!
Henry

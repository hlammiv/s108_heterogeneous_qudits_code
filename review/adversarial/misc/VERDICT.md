# Adversarial review of claims M1-M9

I wrote all the code here from scratch. It reads Denis's JSON and notebooks as data only (`python -I`) and does not import anything from analysis/ or review/board/.
- Group model: `grp.py`. It uses g = w^p C^q E^r V^s with C = diag(1,w,w^2), E = the shift printed in the paper, V = DFT3/i, and a = 9p+3q+r, b = s. It checks EC = wCE, VC = EV, VE = C^2 V and V^4 = 1.
- Circuit evaluator: `circ.py`. gates[0] acts first, S = diag(e^{i theta}), D(xi) = expm(xi a^dag - xi^* a) on N_phys, and F = (|Tr(T^dag U[:N,:N])|/N)^2. It reproduces stored fidelities to about 1e-15.
- arXiv:2405.05973: the source was downloaded to the session scratchpad. Its generators and conventions match the paper's.

## M1: trace-class map in trace_gate/Trace_gate.ipynb
- **"Drops the third line of Eq. (vmap)": CONFIRMED.** The v0 in cell 0 has only the p̄0[...] and p̄1[...] terms. The term ⊕ p̄1 t̄ (q0⊕q̄1)(r0⊕r̄1) is missing. My dropped-line evaluation reproduces Denis's printed table exactly (rows 0, 5, 9, 18). In that table the identity (a=0, b=0) gets code 1, which means Re Tr = −3/2, and a=9 gets Re Tr = 3. Script: `m1_vmap.py`.
- **"Restored, it matches Re Tr g on all 108": CONVENTION-DEPENDENT.**
  - With the encoding that 2405.05973 states and Denis's notebook uses (p = p0 + 2p1, |1>=|01>, |2>=|10>, b = 2s+t), the restored map matches only **76/108** (72/108 without the line).
  - It gives 108/108 only with the opposite qutrit-to-bit assignment (1 -> (p0,p1)=(0,1), 2 -> (1,0), that is p = 2p0 + p1), applied to p, q and r.
  - Other variants (s' = s+2t, s' = −(2s+t)) fail.
  - So the third line is needed, but Eq. (vmap) is only correct together with the bit order opposite to the one the arXiv paper states.

## M2: Table II, H′ order, X7 counts (`m2_classes.py`, `m2_trace.py`)
- **Table II grouping is right: CONFIRMED.**
  - Computed class sizes and orders match the Grimus / 2405.05973 ordering.
  - The rows hold 1, 2, 24, 9, 18, 18 and 36 elements.
  - Their Re Tr values are 3, −3/2, 0, −1, 1/2, 1 and −1/2.
- **Printed Re Tr / H′ / θ order (3,−3/2,−1,−1/2,0,1,1/2) is wrong; the correct order is (3,−3/2,0,−1,1/2,1,−1/2): CONFIRMED.**
  - No convention rescues the printed order. Re Tr is fixed by eigenvalues: an order-2 element of SU(3) has trace −1, and the non-central order-3 classes have trace 0.
  - The printed order is just the column order of the arXiv bit-table. That order labels (v0,v1,v2) codes, not Table II rows.
- **72 value-controlled X7 gates from |6>: CONFIRMED, if each controlled X7^k counts as one gate.** That gives 108 − 36 = 72.
  - If X7^k is counted as k single X7 shifts, the count is 311.
  - From any other start state the count is larger (107, 106, 84, 99, 90, 90).
- **Cheaper 32-gate scheme: CONFIRMED, and 30 is also possible.**
  - The 32-gate scheme uses b-only controls X7^3 on b=0 and X7^5 on b=2, plus 30 (a,b)-controlled corrections.
  - If a-only value controls are also allowed, a brute-force search finds 30.

## M3: h^{-1} and C (`m3_hinv.py`)
- **Original h^{-1} = w^{p+qr}C^qE^r = w^{2p+qr}C^{2r}E^{2q} was wrong: CONFIRMED.** The first equality holds for 1/27 elements and the second for 9/27, under every convention I tried (E^T, C^*, E^rC^q ordering).
  - The second form is right only if h is relabelled as w^p C^r E^q, which the paper itself does in the U_conj^{-1} section. Read literally, it is wrong.
- **New h^{-1} = w^{2p+qr}C^{2q}E^{2r} is right: CONFIRMED** (27/27 with the paper's matrices and EC = wCE).
- **Original caption w^{2p+2qr}: wrong in the paper's convention, so CONFIRMED, with a caveat.** It holds 27/27 if E -> E^T or C -> C^*, i.e. if EC = w^2 CE.
  - The text equation w^{−p−qr}C^{−q}E^{−r} = w^{2p+2qr}… (still printed near the U^{-1} circuit) has the same problem: 15/27 in the paper's convention. **It is still in the current main.tex in two places.**
- **Printed C was a Fourier matrix; C = diag is correct: CONFIRMED.** With C = F, the relations EC = wCE and VC = EV both fail.

## M4: "Calcolo inversa" target (`m45_targets.py`)
**CONFIRMED.**
- All 15 stored targets are the same matrix: −1 times the permutation (p,q,r) -> (p+1,r,q).
- This permutation has order 6. h -> h^{-1} is an involution, and relabelling digits, flipping trit signs, or transposing (U vs U^T) preserves cycle type. So no convention can make this target the inverse.

## M5: conjugation targets (`m45_targets.py`, `m5_paper_formulas.py`)
**CONFIRMED in the operator convention T|a> = |pi(a)>, which is the convention the compiler's fidelity uses.**
- The "Calcolo coniugata" target is V^{-1} h V, i.e. (p,q,r) -> (p+2qr, r, 2q).
- The "inversa della coniugata" target is V h V^{-1}, which is the paper's U_conj.
- The two targets are exact daggers of each other.
- The roles swap only if one reads the matrices as transposed (row action).
- The paper's printed V h V^{-1} and V^{-1} h V formulas are both correct (27/27).

## M6: U_conj^{-1} data (`circ.py`, `m6_uconj.py`, `m8_unmatched.py`)
- **Inversion by reversing gate order and negating every SNAP phase and every displacement amplitude is exact: CONFIRMED.**
  - Error against U^dag on the full N_phys = 35 space is 2.8e-15, because S(θ)^{-1} = S(−θ) and D(ξ)^{-1} = expm(−G) = D(−ξ), even when truncated.
  - Because (U^dag)[:N,:N] = (U[:N,:N])^dag, F against T^dag equals the forward F against T.
  - The wrong variants are not inverses: keeping ξ gives error 2.0, and conjugating ξ gives 1.5.
- **Inverted coniugata circuits against the "inversa della coniugata" target give F = 0.991494 (70 layers) and 0.999637 (90 layers): CONFIRMED.** Also 0.998744 (80) and 0.999772 (100).
- **The "calcolo inversa della coniugata" circuits plateau: CONFIRMED.** F = 0.8549–0.8572 for 25–100 layers, all reproduced exactly.
- **The plotted inv_conj values (a19/b19f) cannot come from any archive circuit: CONFIRMED.**
  - None of the 11 inv_conj points (10 distinct values) is reproduced by any of the 208 N = 27 circuits, run forward or reversed, against either conjugation target. The closest is |dF| = 1.7e-4 and most are 1e-3 to 1e-1.
  - These values appear only in minimizzazione.ipynb (and its checkpoint) and in plots/data/multiplication.csv.

## M7: swap inverse (`m7_swaps.py`)
**CONFIRMED.**
- b -> −b mod 4 regardless of a, which is the single swap X_{1,3} on |b>.
- The per-b permutations on |a> need 27 − #cycles transpositions: 13, 19, 9 and 19, for 60 in total. That is minimal for swaps with a single control value.
- The counts are the same under E^T and under V -> V^{-1}.

## M8: archive recomputation (reduced scope per instruction; `m8_index.py`, `m8_checks.py`, `m8_unmatched.py`)
- **207 reproduce: UNABLE TO CHECK (I did not recompute everything, per instruction).**
  - The metadata index finds 256 circuit files, which is consistent with 256 − 48 − 1 = 207.
  - Every circuit I did recompute reproduced its stored F to about 1e-15.
- **twiddle_108_v_inverse_gate/48: CONFIRMED.**
  - Stored F is 0.9999387. Against its folder target (the same V^{-1} target as v_inverse/1–20) it recomputes to **0.231919**.
  - It reproduces 0.9999387 against the twiddle_108_**u**_gate target. So it is a misfiled U-gate circuit.
- **48 stale circuits: CONFIRMED.**
  - By metadata, 48 circuits have circuit N different from target N.
  - In the 5 I checked (trace_gate/7, FFT_108 dft/5, shift_ba_dc/4, inversa h ququart/5, FFT_54 dft/4), the stale file is an older circuit_su27.json left over from another gate. It reproduces against Inversa_60 or u_gate targets, or has stored F = 0.
  - The folder's correct-dimension circuit (su4 or su7) reproduces its stored F.
- **119/133 plotted points match a circuit: CONFIRMED.** The 14 that do not match are the 11 inv_conj points, conj_a at 30 and 50, and inv_a at 30.
  - For conj_a 30 and 50 the nearest recomputed values are 6.6e-4 and 1.6e-4 away; for inv_a 30 it is 5.4e-3 away.

## M9: minimizzazione.ipynb (`m9_minim.py`)
- **Printed indices give weighted infidelity 0.09998785 and Σ w n = 14583, not the paper's 15063: CONFIRMED.**
  - The printed indices are the exact maximiser below 0.1; a meet-in-the-middle search checks this.
  - I cannot reproduce 15063 from this cell.
- **Trace X7 weighted 1 per Trotter step: CONFIRMED.**
  - Cell 28 uses `+v[15][k1]` with no factor.
  - This conflicts with the paper's own cost of at least 36 X7 per trace gate (U_Tr = 36·4+1 = 145) and the 72 in the text.
  - It does affect the printed result: with weight 72, the printed choice has weighted infidelity 0.196 and breaks the 0.1 budget.
- **v[14] summed twice where v[15] was meant: CONFIRMED, but it has no effect on the printed result.**
  - Cell 31 has `+v[14][0][j1]+v[14][0][k1]`.
  - That cell uses a different objective (n·infidelity) and indexes `np.zeros((10,6))` 16 levels deep, so it cannot have run. It has no outputs.
- **U_conj^{-1} weighted 6 in one cell and 72 in another: CONFIRMED, but it has no effect on the printed result.**
  - Cell 33 uses `6*v[18][n1]` and cell 28 uses `72*v[18][n1]`.
  - Cell 33 is unfinished: k1, l1, m1 and n1 are not looped, there is no comparison, and there is no output. The printed result comes from cell 28 with weight 72.
  - With weight 6 the printed choice would give 0.065.

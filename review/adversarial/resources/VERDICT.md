# Adversarial verdict on claims R1–R7

All scripts are in this directory and were written from scratch. Saved outputs are in `*.out`.
`grp.py` builds Σ(36×3) from 3×3 matrices. It supports two encodings of |a=9p+3q+r⟩|b=s⟩:
`ht`: g = ω^p C^q E^r V^s (the paper's stated encoding) and
`th`: g = V^s ω^p C^q E^r (the paper's `g = t h` derivation).
The paper's relations VC=EV, VE=C²V, EC=ωCE and V⁴=1 all hold for the paper's V.
The single-register circuits U_conj, U_conj^{-1} and U^{-1}_{d=27} (PSWAP, D, PT as defined in the text)
reproduce V h V^{-1}, V^{-1} h V and h^{-1} exactly (`check_circuits.py`).
`analysis/resources/` was not read: the permission system denied access, so the comparison below is only against the claims as stated.

| Claim | Verdict |
|---|---|
| R1 | CONFIRMED |
| R2 | CONFIRMED (with the paper's stated encoding); it is an encoding/labeling inconsistency, not an arbitrary error |
| R3 | CONFIRMED (control register corrupted); copy counts and the M_r-before-M_q order CONFIRMED (counting convention stated) |
| R4 | CONFIRMED: the equation is mislabeled, the circuit is fine |
| R5 | CONFIRMED |
| R6 | 311 and the class sizes CONFIRMED. 182 CONVENTION-DEPENDENT: it needs the ancilla to start on level 3, not on |6⟩ |
| R7 | Search rule CONFIRMED. U_-1 copy count 4 CONFIRMED but NOT "wrong". Per-U_× counts CONVENTION-DEPENDENT (only the ratios are fixed); they are wrong under any reading |

## R1: CONFIRMED
The source is the arXiv source of 1903.08807 (gaugePRD.tex, Table `tab:cost`, Fig. 1).
Per Trotter step it gives U_F = 2L, U_phase = L, U_-1 = 6N_P, U_× = 6N_P and U_Tr = N_P.
- Fig. 1 shows U_-1 twice on each of U13, U24 and U34 (compute and uncompute, 6 in total). It shows U_× three times before U_Tr and three times after (6 in total).
- The kinetic circuit is U_F^† · U_phase · U_F on every link. The 2L in the table therefore counts U_F and U_F^† separately, one pair per link per step.
- For one plaquette with 4 links this gives 6, 6, 1, 8, 4. A periodic 2+1D lattice has N_P = sites and L = 2·sites, so per site it gives 6, 6, 1, 4, 2.
- Inverses and uncomputation are counted the same way: the uncompute U_-1 and U_× are included in the 6.

## R2: CONFIRMED (stated encoding); correct under t-first
`check_circuits.py` simulates the figure: U^{-1}_{27} on a, then U_conj^{k} on a, then b → −b.
- `ht` encoding with k = +b_old (the figure: the control column comes before U^{-1}_{d=4}): wrong on 48/108 states (all b = 1, 3).
- k = −b_old, or k = +b_new (read b after U^{-1}_{d=4}): 0/108 wrong.
- `th` encoding with k = +b_old: 0/108 wrong. The figure is therefore exactly right for g = V^s h, which is the `g = t h` convention the paper uses in its derivation. It is inconsistent with the stated g = ω^pC^qE^rV^s.
- Copies: U_conj^{-b} needs U_conj^{-1} for b=1, U_conj^{2} (= 2 copies) for b=2 and U_conj for b=3. That is 4 copies controlled per b value, or 3 with bit controls (U_conj^{-1} on b0, U_conj^{±2} on b1). CONFIRMED.
- The paper's general line g^{-1} = t^{-1} U_conj,t(h) is also missing an inverse: it should be U_conj,t(h^{-1}).

## R3: CONFIRMED
In `mult_full`, the literal columns are U_c^{-1} (uncontrolled), U_c^{-1}|b'=2, U_c^{-2}|b'=3 and U_c|b'=0. Their net effect is U_conj^{-b'} on a. Then U_×^{(27)}(a→a') and SUM(b→b') follow. Results over all 11664 input pairs:

| circuit | enc | target = gg' | control unchanged | full ⟨g⟩⟨gg'⟩ |
|---|---|---|---|---|
| mult_full | th | 11664 | 3888 | 3888 |
| mult_full | ht | 1512 | 3888 | 1296 |
| mult_decomp | th | 6480 | 9072 | 3888 |
| mult_decomp | ht | 3096 | 9072 | 3024 |
| fix: U_conj^{b} on **a'** controlled by b, then U×27, SUM | ht | 11664 | 11664 | **11664** |

- No reading works: |g⟩|g'g⟩ fails, and the swapped roles (first register = product, g' unchanged) give 1/11664.
- `mult_full` computes the correct target only in the t-first encoding. Even then it leaves a = V^{-b'} h V^{b'} in the control register and never restores it.
- `mult_decomp` (control only on b'=1) is wrong in both encodings.
- `r3_restore.py` checks a variant that undoes the conjugation (U_conj^{+b'} on a before SUM, while b' still holds its original value). In t-first encoding it is correct on 11664/11664 (`r3_restore.out`).
- **M_r before M_q**: the target update is h h' = ω^{p+p'+rq'} C^{q+q'} E^{r+r'}. M_r writes p' += r·q' and so reads the target's q'. All orders with r before q (prq, rpq, rqp) pass and all others fail. Denis's compiled `controlled by r` target matches this: p' += q', r' += 1. CONFIRMED.
- **Copy counts**: U_conj 3 (U_c on b0 plus U_c² = 2·U_c on b1). M_p, M_q and M_r 2 each (M on "value ≥1" plus M on "value = 2", or M once for value 1 and twice for value 2 = 3 with pure value controls). X_4 1 (on b0) and X_4² 1 (on b1). These are the bit-/level-set-control minimum. Pure per-value control costs more. CONFIRMED with that convention.

## R4: CONFIRMED (the equation is mislabeled, the circuit is fine)
- ω^pC^qE^r·ω^{p'}C^{q'}E^{r'} = ω^{p+p'+r q'}C^{q+q'}E^{r+r'} holds for all 729 pairs. The paper's r'q version fails.
- The caption map (target a=(p,q,r), control a') equals h'·h for every pair: it is left multiplication of the target by the control, the same sense as Lamm's U_×.
- The four-gate sequence with a two-register PT meaning p += q·r' reproduces the caption exactly. The paper never defines the two-register PT; with p += q'·r it would give h·h' instead.
- Conclusion: "h·h' = …r'q" is wrong as written (it is h'h). The circuit and caption are a consistent left multiplication. One more inconsistency: Fig. mult_d27 has a as the target, while Fig. mult_full has a' as the target.

## R5: CONFIRMED
`r5_sum4.py` parses `denis_data/.../multiplication_ququart_shift_*/*/target_su27.json`.
- Every ba_dc target is the permutation [1,0,3,2], which is XOR 1, not +1 mod 4 = [1,2,3,0].
- Every cd_ab target is [2,3,0,1] = +2 mod 4 = XOR 2.
- Controlled on b0 and b1, these two pieces give b' ⊕ b. That differs from b + b' mod 4 on 4 of 16 pairs: (1,1), (1,3), (3,1), (3,3).
- Z4 needs X_4 = +1, and no such piece is compiled. The paper's text defines SUM over "β ∈ F_4", and F_4 addition *is* XOR. So the root error is in the text: the quotient is Z_4, not (F_4,+). The figure's ket label |b+b'⟩ is fine if + is read mod 4.

## R6: 311 and class sizes CONFIRMED; 182 CONVENTION-DEPENDENT
`trace_check.py` counts Re Tr: 3:1, −3/2:2, −1:9, −1/2:36, 0:24, 1:18, 1/2:18.
- In H' order (3,−3/2,−1,−1/2,0,1,1/2) the sizes are 1,2,9,36,24,18,18 (CONFIRMED).
- The planned order (3,−3/2,0,−1,1/2,1,−1/2) gives 1,2,24,9,18,18,36, exactly Table II.
- Table II labels with the ancilla starting at |6⟩: 72 controlled ops and Σ n_c·((c−6) mod 7) = 311 single X_7 shifts (CONFIRMED).
- In H' order, 182 holds only if the ancilla starts on level 3, the 36-element class (72 ops, 182 shifts).
- With the paper's literal start at |6⟩ in H' order, the counts are 90 ops and 404 shifts. If X_7^† is allowed, Table II gives 158.

## R7: partly CONFIRMED, partly REFUTED
`dump_nb.py` dumps the notebook JSON. `nb_search.py` re-implements cell 28 from the parsed arrays; the notebook itself was never executed.
- **Objective**: the notebook keeps the combination with the *largest* weighted infidelity below c. This reproduces the notebook's saved c=0.1 indices exactly, with I=0.099988 and 14583 weighted layers. The true minimum-layer combination under the same budget is 14548 layers (I=0.09939). So the rule is not layer minimization (CONFIRMED).
- At c=0.01 nothing is feasible: the minimum achievable weighted infidelity is 0.079. The notebook prints 0 and all-zero indices.
- **Weights** are conj 24, inv27 6, inv4 6, M_p/M_q/M_r 12 each, cd_ab 24, ba_dc 24, U_conj^{-1} 72, FFT pieces 2, X_7 1.
  - Per U_-1 (6 per plaquette): U_conj 24/6 = 4 (CONFIRMED). This is not "wrong per R2": the corrected U_conj^{-b} needs the same 4 per-value copies (or 3 with bit controls) as the paper's U_conj^{b}.
  - Per U_×: the claim's "U_conj^{-1} 6, p/q/r 1 each" assumes 12 U_× per weight unit. With Lamm's 6 U_× (the same normalization that gives 4 U_conj per U_-1), it is U_conj^{-1} 12, M 2 each and X_4 pieces 4 each. Only the ratios conj : M : X4-piece = 6 : 1 : 2 are fixed by the notebook.
  - Either way the ratios contradict a correct U_×, which has 3 : 2 : 1 (U_conj : each M : each X_4 piece). So "wrong" stands for U_× (CONFIRMED) but not for U_-1.
- The X_7 weight of 1 ignores the 144 controlled X_7 per trace gate.

## Files
grp.py, check_circuits.py(.out), r3_restore.py(.out), trace_check.py(.out), r5_sum4.py(.out), read_targets.py, dump_nb.py, nb_dump.txt, nb_search.py(.out)

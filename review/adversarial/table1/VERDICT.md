# Adversarial check: new Table I and Trotter-step numbers (derive_costs.out §1, 3, 4, 5, 9, 10)

All code here is new. It imports nothing from `derive_costs.py`, `recompile_joint/*.py` or `analysis/s108.py`.
Run from `s108_qudits/` in this order: `fid_scan.py` (~20 s), `decomp_check.py`, `budget_dp.py`, `extra_checks.py`, `conv_check.py`. Saved outputs are in `*.out` and `fid_scan.csv`.
- `grp_t1.py` builds Σ(36×3) from ω, C, E and V = DFT₃/i. It checks that the 108 elements are distinct and closed. It builds every piece target itself: 𝔘_conj = VhV⁻¹, h⁻¹, MP/MQ/MR, X4, X4², the FFT stages and CUCONJ.
- `fid_scan.py` rebuilds all 478 stored circuits for the Table I pieces. Sources are recompile_joint, recompile_fft (+ seeds), the archive folders and `compiled/X4p1`. SNAPs are diagonal phases and D(α) = exp(αa†−α*a); the fast path is checked against scipy `expm` on every circuit. F = (|Tr T†V[:N,:N]|/N)² is computed at the stored dimension (35, or 12 for the ququart pieces) and at 120 levels with phases on levels ≥ 35 set to zero. Joint circuits use Σ_b|b⟩⟨b|⊗V_b in the 4a+b basis.
- `budget_dp.py` solves the budget problem exactly. It runs a DP over the integer total layer count, best[n] = min Σ(1−F), so the infidelity is not discretized.

## Verdicts

| Claim | Verdict |
|---|---|
| §1 per-depth F of every piece | **CONFIRMED**: 0 discrepancies > 6e-6 against all printed depths/F, recomputed against our own targets. |
| `target_cuconj.json` basis | **CONFIRMED**: Σ_b\|b⟩⟨b\|⊗𝔘_conj^b in the 4a+b basis (not b·27+a); gates_b order b = 0..3. |
| U₋₁ decomposition (INV27, CUCONJ⁻¹, INV4; 0 exact) | **CONFIRMED**: 108/108. Using CUCONJ instead of CUCONJ⁻¹ gives 60/108, so the test can fail. |
| U× decomposition and copies (CUCONJ 1, MP/MQ/MR 2 each, X4 1, X4SQ 1) | **CONFIRMED**: 11664/11664 for the order r→q→p (and p→r→q). Orders with q before r give 6480/11664. "2 copies" holds because M³ = 1, so value 2 needs M² = M⁻¹, which is the inverted circuit (same depth and F). |
| U_F stages (9 copies, 4 stage SNAPs) | **CONFIRMED**: U L_g U† and U R_g U† split into 4×1, 24×3, 8×4 for all 108 g. U H_E U† is diagonal with multiplicities {0:1, 12:18, 18:70, 24:18, 36:1}. Breaking T27 (q−pr) breaks the block structure. |
| U_Tr, U_phase = 4 exact layers | **CONFIRMED** (U_Tr checked directly; U_phase not rechecked beyond the count). |
| Exact phase-fix layers (U× 2, U_F 2 of its 6) | **PARTLY**: the counts are right if each fix is a separate SNAP. A fix can be absorbed into the last (conditioned) SNAP of the controlled piece, or commuted into Λ(S). That gives U× 127/169/251, U_F 75/97/125, step 2225/3333. This is a convention choice. |
| Table I at the stated metric (F_his at 35 levels) | **CONFIRMED**: U₋₁ 32/46/62, U× 129/171/253, U_F 77/99/127, U_phase and U_Tr 4/4/4. The chosen depths are the same as in derive_costs. |
| Plaquette step 2254 / 3362 | **PARTLY**: the exact optimum is **2253 / 3361** (Σ(1−F) = 0.099986, 0.0099985). derive_costs rounds each copy's infidelity up, so its value is a feasible bound one layer high. 2+1D per site: 1759 / **2485** (claimed 2486). |
| Step infeasible at 0.001 | **CONFIRMED**: floor Σ min(1−F) = 6.91e-3. |
| Per link 168/220/307 | **CONFIRMED** |
| 6 U₋₁ + 6 U× + 1 U_Tr per plaquette, 2 U_F + U_phase per link | **CONFIRMED against Lamm:2019bik**. From the arXiv source (gaugePRD.tex): Fig. 1 has U₋₁ on U13, U34 → 3 U× → U_Tr → U₋₁ on U13, U24, U34 → 3 U× → U₋₁ on U24, and Table `tab:cost` gives U_F 2L, U_phase L, U₋₁ 6N_P, U× 6N_P, U_Tr N_P. Denis's {6, 12, 2, 1} is wrong: it has 12 U× (Fig. 1 has 6) and 2 U_F for a 4-link plaquette (needs 8). With his counts the cost would be 2710. |
| Robustness of the ε = 0.01 / 0.001 entries to the truncation (F at 120 levels) | **REFUTED as physical numbers** (see below). |

## Numbers that differ

- **The ε = 0.001 (and some 0.01) entries depend on the 35-level model.** We rebuilt the same circuits at 120 levels and checked that 120 is converged (F120 = F200 to 1e-6, `conv_check.out`). Every chosen circuit loses 1e-5 to 9e-4 of fidelity (largest: FFT_Z3@32 8.9e-4, MR@16 8.5e-4, CUCONJ@12 7.5e-4, INV27@30 4.2e-4, MP@45 2.8e-4). None crosses the 1e-3 truncation rule, but together they matter at ε = 0.001.

  | | F at 35 (claimed) | F at 120 |
  |---|---|---|
  | U₋₁ | 32/46/62 | 32/46/**66** |
  | U× | 129/171/253 | 129/**173/infeasible** (floor 1.85e-3) |
  | U_F | 77/99/127 | 77/**100/138** |
  | plaquette step | 2254/3362/– | **2288/infeasible**/– (floor 1.72e-2) |
  | per link | 168/220/307 | 168/**224/infeasible** (floor 1.11e-3) |

  The best F120 for MP, MR and FFT_Z3 (1−F ≈ 3.5e-4, 3.3e-4, 3.9e-4) is 3–4× worse than at 35 levels.

- **Cheaper valid plaquette circuit.** U×† is U× with every piece inverted in reverse order (same depth and F). Using it for the uncompute needs only 4 U₋₁: U₋₁(13), U₋₁(34), 3 U×, U_Tr, 3 U×†, U₋₁(13), U₋₁(34). The step then costs **2132 / 3144** instead of 2253 / 3361. Following Lamm's Fig. 1 literally (6 U₋₁) is defensible, but it is not the minimum.

## Selection bias / model notes

- Truncation rule: we applied it to every source (archive and local too) and also dropped it entirely. Neither changes Table I. Gap circuits are excluded (MP rj L7–19, FFT_Z3 rj L24/L28, archive FFT_Z3 25/35/40, MP archive 20–60, X4SQ archive L5 with 0.948→0.094), and none is a chosen depth. Without the rule, U_F would be 75/98 and per link 165 (lower), so the rule is conservative.
- Merging all sources (recompile_fft V/Vbar/seeds, etc.) changes nothing at F35.
- Non-monotone depths (e.g. MR L14 0.71 < L13 0.92; FFT_Z3 L17, L22) are handled by the DP and are not used.
- The main bias is that restarts are selected and polished on F35, and that same metric is reported. F120 is the out-of-sample check, and it is systematically lower.
- Archive INV27 (Calcolo inversa) and archive LV/LVB score 0.01 and 0.48–0.56 against the true targets: their stored targets are not h⁻¹ and iV. derive_costs correctly does not use them.
- Model inconsistency (not quantified):
  - CUCONJ is a joint circuit with shared displacements and b-dependent SNAPs.
  - The value-controlled MP/MQ/MR/X4/X4SQ copies are costed at the F of the *uncontrolled* piece, with conditioning free. In the shared-displacement model, a controlled piece would need its identity branch compiled too, e.g. one joint (I, M, M⁻¹) circuit per digit.
  - The paper should state which control model it assumes.

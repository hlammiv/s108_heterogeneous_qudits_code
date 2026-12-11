# Independent check of derive_costs.out at 120 levels (2026-12-09)

Run from `s108_qudits/`: `fid_scan.py` (→ `fid_scan.csv`, `fid_scan.out`), then `budget_dp.py --f120` (→ `budget_dp_120.out`).
`VERDICT.md` and `budget_dp.out` are kept as the record of the earlier 35-level check.

## Setup
- The circuits are the re-exported `recompile_joint/circuits/` set: selected by max F_his@120 over all candidates, including the N = 48 runs `results_p48`, `p48b`, `g48`, `g48b`, `s48`. Plus recompile_fft, the archive, and `compiled/X4p1`.
- `fid_scan.py` was used unchanged, since its globs already pick up the new depths. It rebuilt 532 circuits with its own builder (eigendecomposed D(α), checked against expm) and its own targets (`grp_t1.py`). F is computed at 120 levels with phases 0 above the stored dimension. 0 skipped, 0 failed.
- `budget_dp.py --f120` (new mode):
  - metric F120 and the derive_costs source rule, with no truncation-gap rule;
  - an exact DP over integer total layers;
  - every number is compared with the one parsed from `analysis/resources/derive_costs.out`.

## Verdicts
- **Per-depth F120 (derive_costs §1): CONFIRMED.** 0 discrepancies > 6e-6. No depth is missing on either side.
- **Table I: CONFIRMED exactly.** The chosen depths are also the same.

  | | 0.1 | 0.01 | 0.001 |
  |---|---|---|---|
  | U₋₁ | 32 | 44 | 56 |
  | U× | 125 | 163 | 239 |
  | U_F | 74 | 98 | 128 |
  | U_phase, U_Tr | 4 | 4 | 4 |
- **Plaquette step (6 U₋₁ + 6 U× + U_Tr + 8 U_F + 4 U_phase): CONFIRMED.** 2188 / 3297 / infeasible.
  - The floor Σ min(1−F) is 3.328e-3 in both.
  - The exact DP now agrees with derive_costs: the one-layer-high rounding from VERDICT.md is fixed.
- **Per link (2 U_F + U_phase): CONFIRMED.** 165 / 219 / 320.
- **2+1D per site: CONFIRMED.** 1697 / 2455 / infeasible.
- **All sources merged (adds the recompile_fft seeds etc.): no change.**

## Notes
- The cheaper plaquette ordering (uncompute with U×†, 4 U₋₁) gives 2073 / 3096 / infeasible.
- Per link at 0.001 is now feasible (320). The 35-level-selected circuits scored at 120 were infeasible here. It is still above the old 35-level claim of 307.
- The largest terms in the step floor are 12 MP (5.6e-5), 8 LV (5.6e-5), 8 T54 (4.1e-5), 12 CUCONJ (2.6e-5), 8 FFT_Z3 (3.7e-5) and 12 MR (2.4e-5).
  - LV, LVB, T54, LU and T27 have had no 48-level runs.
- Some grown circuits are not monotone in depth (e.g. inv27 L44 has 1−F = 3.1e-4, worse than L42 at 5.8e-5). The DP handles this; the plots show it as scatter.

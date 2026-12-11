# Corrected FFT stages, recompiled with Denis's compiler and settings

Settings: GuardLevelCompiler, n_guard=8, lam_leak=2.0, lam_amp=0.02, iters_per_layer=150, final_adam_iters=2000, lbfgs_iters=3000, seed 0 (his scripts never pass a seed; the 42 in his metadata is a label). Targets from make_targets.py (the corrected stages of analysis/uf_assembly_check.py). Every circuit was rebuilt from its gate list by verify.py (46/46 ok); results.csv also lists Denis's plotted F at the same depth and his own circuit scored against the corrected target.

Not recompiled (his targets were right or the stage is exact): FFT_Z3, H on b, Phi_D54; Phi_D27 is one exact SNAP (phases 2pi(2pqr mod 3)/3).


| series | first depth 1-F<=0.1 | <=0.01 | <=0.001 | best 1-F (depth) |
|---|---|---|---|---|
| fft_delta27/dft | 58 | 58 | 58 | 2.1e-06 (65) |
| fft_delta27/twiddle | 15 | 15 | 15 | 3.1e-06 (120) |
| fft_delta54/twiddle | 6 | 8 | 15 | 2.8e-04 (20) |
| fft_sigma108/twiddle_U | 4 | 10 | 10 | 1.9e-04 (15) |
| fft_sigma108/twiddle_V | 12 | 12 | 15 | 1.3e-04 (15) |
| fft_sigma108/twiddle_Vinv | 5 | - | - | 8.4e-02 (5) |

Thresholds are over the depths compiled only (Denis's plotted depths); the shallowest compiled depth may already be past a threshold.

Optimizer traps: Lambda(V) at L=1-10 and Lambda(Vbar) at L=1,2,4,6,10 return F=0.738082 with ~0 leakage, i.e. the near-identity starting point (F of the identity against the target). One seed is not enough for these; Denis's own run escaped at Lambda(Vbar) L=6 and 10, ours did not. Non-monotone F vs depth here is an optimizer effect, not a depth limit.
- 2026-12-09: dft27 at L=3,5,7,10 added (Denis's compiler and settings, seed 0, corrected target): F=0.92290, 0.99485, 0.99980, 0.99992; same at 120 levels.

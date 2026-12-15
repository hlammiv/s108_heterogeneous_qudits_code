# Corrected FFT stages with the original compiler

`make_targets.py` builds the corrected stage targets (the stage list checked by `analysis/uf_assembly_check.py`) in the
original target format, `targets/*.json`. `run_one.py TARGET L` compiles one target at depth L with the original
GuardLevelCompiler settings (`sd_compiler.py`; n_guard = 8, lam_leak = 2.0, lam_amp = 0.02, iters_per_layer = 150,
final_adam_iters = 2000, lbfgs_iters = 3000, seed 0) and writes `circuits/TARGET/L{L}.json`. `run_seed.py` is the same
with another seed (`circuits_seeds/`). Run with `JAX_ENABLE_X64=1`.

`verify.py` rebuilds every stored circuit from its gate list, recomputes F and the leakage against the target, and writes
`results.csv`. Stages that are exact or whose original target was already right (FFT_Z3, H on |b⟩₄, Φ) are not here.

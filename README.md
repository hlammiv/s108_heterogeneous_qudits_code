# Primitive gates for Σ(36×3) on a heterogeneous qudit architecture: code and data

Code and data behind the paper "Primitive Gates for Σ(36×3) on a Heterogeneous Qudit Architecture".
A group element g = ω^p C^q E^r V^s is stored as |a⟩₂₇|b⟩₄ with a = 9p + 3q + r and b = s. Every gate is compiled
into SNAP and displacement layers on a bosonic mode.

Requirements: python3 with numpy, scipy, matplotlib (all analysis and plots; tested with numpy 2.2.6, scipy 1.16.3, matplotlib 3.10.7). The compilers (`recompile*/`) also
need jax. The circuit figures need pdflatex with quantikz.

## Layout
| folder | contents |
|---|---|
| `analysis/` | group construction (`s108.py`) and the checks quoted in the paper (see below) |
| `analysis/resources/` | `derive_costs.py`: layer counts of every primitive and of one Trotter step (Tables III and IV) |
| `recompile_joint/` | multi-restart SNAP–displacement compiler, including the joint SNAP; the circuits used in the paper |
| `recompile_fft/` | corrected FFT stage targets, compiled with the original compiler and settings |
| `recompile/` | permutation gates on \|a⟩₂₇ (h → h⁻¹, conjugation), compiled with the original compiler and settings |
| `denis_data/` | the files of the original compilation archive (circuits and targets) that the scripts read |
| `plots/` | figure scripts; `plots/data/build_*.py` build the CSVs from the stored circuits |
| `circuits/` | quantikz sources of the circuit figures |
| `figures/` | the built figures |

Circuits are stored as JSON gate lists (`metadata` + `gates`). Every fidelity in the paper is recomputed from these
gate lists at 120 Fock levels, F = (|Tr(T† V)|/N)², with SNAP phases zero above the stored dimension.

## Reproducing the paper
Run everything from this folder.
```
python3 -I plots/data/build_fft_csvs.py          # plots/data/fft_*.csv            (seconds)
OMP_NUM_THREADS=1 python3 -I plots/data/build_inv_mult_csvs.py   # inverse_generalized.csv, multiplication.csv
python3 -I analysis/resources/derive_costs.py    # Tables III, IV -> analysis/resources/derive_costs.out (~10 s); lists the source of every circuit
python3 -I plots/data/build_cost_vs_eps.py       # plots/data/cost_vs_eps.csv (~20 s)
make plots circuits                              # every figure in figures/
```

| figure | script | data |
|---|---|---|
| `infid_inverse` | `plots/fig_inverse_generalized.py` | `plots/data/inverse_generalized.csv` |
| `infid_multiplication` | `plots/fig_multiplication.py` | `plots/data/multiplication.csv` |
| `infid_fft_delta` | `plots/fig_fft_delta.py` | `plots/data/fft_delta27.csv`, `fft_delta54.csv` |
| `infid_fft_sigma108` | `plots/fig_fft_sigma108.py` | `plots/data/fft_sigma108.csv` |
| `cost_vs_eps` | `plots/fig_cost_vs_eps.py` | `plots/data/cost_vs_eps.csv` |
| `error_budget` | `plots/fig_error_budget.py` | `plots/data/cost_vs_eps.csv` (hardware numbers in the script; prints p_L per device, the required p_L and T_1^c, and the step durations of Sec. XI) |
| `circ_*` | `circuits/circ_*.tex` (`circuits/build.sh`) | |

Checks quoted in the text (each runs in seconds to minutes and prints its result):

| script | checks |
|---|---|
| `analysis/check_inverse_mult_circuits.py` | the inverse and multiplication circuits on every input |
| `analysis/inverse_swap_count.py` | the swap count of the direct permutation construction of the inverse |
| `analysis/uf_assembly_check.py` | the Fourier transform assembled from its stages block-diagonalizes Σ(36×3); the phase gate; which copies of each irrep share matrices (Sec. VIII) |
| `analysis/phase_gate_check.py`, `analysis/phase_spectrum_independent.py` | the spectrum f(ρ) of the kinetic term |
| `analysis/trace_gate_check.py` | Re Tr g on every state and the trace classes |
| `analysis/lindblad_loss.py` | photon loss during the compiled circuits (slow) |
| `analysis/kudra_pl.py` | p_L of Ref. Kudra 2022: median (1-F)/N_S of its Table I |
| `recompile_joint/check_cmp.py` | the controlled L_omega compiled as one joint circuit (Sec. VI): infidelity of the controlled and identity blocks |
| `analysis/control_sensitivity.py` | sensitivity of the compiled circuits to control errors |
| `analysis/verify_denis_circuits.py` | recomputes the archive circuits; writes `analysis/denis_circuits.csv` (needs the full archive) |
| `recompile_fft/verify.py` | rebuilds every circuit in `recompile_fft/circuits` against its target |

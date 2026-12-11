| piece | compiler / metric | 1-F<=0.1 | <=0.01 | <=0.001 | best 1-F (L) | depths compiled |
|---|---|---|---|---|---|---|
| uconj | **ours, F_his@120** | 12 | 18 | 26 | 4.3e-05 (45) | 4-60 |
| uconj | ours, F_his@35 (Denis's model, same circuits) | 12 | 18 | 26 | 1.2e-05 (60) | 4-60 |
| uconj | Denis (F@35): archive (his runs, V^-1hV inverted), analysis/conj_inverse_from_circuits.csv | 70 | 70 | 90 | 2.3e-04 (100) | 2-100 |
| uconj | Denis (F@35): his compiler re-run, seed 0, recompile/results.csv conj_a | 90 | 90 | 90 | 2.2e-04 (90) | 30-90 |
| cuconj | **ours, F_his@120** | 12 | 18 | 24 | 2.6e-05 (61) | 4-61 |
| cuconj | ours, F_his@35 (Denis's model, same circuits) | 12 | 18 | 24 | 2.1e-04 (46) | 4-61 |
| cuconj | Denis: not compiled (joint piece) | - | - | - | - | - |
| inv27 | **ours, F_his@120** | 12 | 18 | 26 | 4.8e-05 (54) | 4-60 |
| inv27 | ours, F_his@35 (Denis's model, same circuits) | 12 | 18 | 26 | 8.9e-05 (50) | 4-60 |
| inv27 | Denis (F@35): his compiler re-run, seed 0, correct target, recompile/results.csv inv_a | 30 | 30 | - | 2.2e-03 (70) | 10-70 |
| LV | **ours, F_his@120** | 4 | 7 | 11 | 5.6e-05 (16) | 2-30 |
| LV | ours, F_his@35 (Denis's model, same circuits) | 4 | 7 | 11 | 5.1e-05 (24) | 2-30 |
| LV | Denis (F@35): his compiler, seed 0, recompile_fft/results.csv | 12 | 12 | 15 | 1.3e-04 (15) | 1-15 |
| LV | Denis (F@35): his compiler, best of seeds 0 and 1 (recompile_fft/circuits_seeds/) | 12 | 12 | 15 | 1.3e-04 (15) | 1-15 |
| LVB | **ours, F_his@120** | 5 | 8 | 10 | 3.2e-05 (20) | 2-30 |
| LVB | ours, F_his@35 (Denis's model, same circuits) | 5 | 8 | 10 | 2.7e-05 (20) | 2-30 |
| LVB | Denis (F@35): his compiler, seed 0, recompile_fft/results.csv | 5 | - | - | 8.4e-02 (5) | 1-10 |
| LVB | Denis (F@35): his compiler, best of seeds 0 and 1 (recompile_fft/circuits_seeds/) | 5 | 10 | 12 | 4.9e-05 (15) | 1-15 |
| tw54 | **ours, F_his@120** | 6 | 8 | 12 | 4.1e-05 (24) | 2-30 |
| tw54 | ours, F_his@35 (Denis's model, same circuits) | 6 | 8 | 12 | 3.3e-05 (24) | 2-30 |
| tw54 | Denis (F@35): his compiler, seed 0, recompile_fft/results.csv | 6 | 8 | 15 | 2.8e-04 (20) | 3-20 |
| LU | **ours, F_his@120** | 4 | 7 | 10 | 2.5e-05 (20) | 2-30 |
| LU | ours, F_his@35 (Denis's model, same circuits) | 4 | 7 | 10 | 2.2e-05 (20) | 2-30 |
| LU | Denis (F@35): his compiler, seed 0, recompile_fft/results.csv | 4 | 10 | 10 | 1.9e-04 (15) | 1-15 |
| MP | **ours, F_his@120** | 14 | 22 | 30 | 5.6e-05 (76) | 2-76 |
| MP | ours, F_his@35 (Denis's model, same circuits) | 14 | 22 | - | 1.3e-03 (66) | 2-76 |
| MP | Denis (F@35): archive, analysis/denis_circuits.csv (controlled by p) | 30 | 40 | 60 | 4.1e-04 (60) | 15-60 |
| MQ | **ours, F_his@120** | 9 | 12 | 14 | 1.1e-05 (48) | 2-56 |
| MQ | ours, F_his@35 (Denis's model, same circuits) | 9 | 12 | 14 | 5.1e-05 (28) | 2-56 |
| MQ | Denis (F@35): archive, analysis/denis_circuits.csv (controlle by q) | 10 | 15 | 20 | 3.7e-04 (20) | 5-20 |
| MR | **ours, F_his@120** | 13 | 19 | 28 | 2.4e-05 (74) | 2-86 |
| MR | ours, F_his@35 (Denis's model, same circuits) | 13 | 22 | 36 | 7.9e-04 (36) | 2-86 |
| MR | Denis (F@35): archive, analysis/denis_circuits.csv (controlled by r) | 20 | 40 | 80 | 8.0e-04 (90) | 10-100 |
| FFT_Z3 | **ours, F_his@120** | 18 | 24 | 34 | 3.7e-05 (82) | 2-82 |
| FFT_Z3 | ours, F_his@35 (Denis's model, same circuits) | 19 | 26 | 36 | 1.4e-04 (50) | 2-82 |
| FFT_Z3 | Denis (F@35): archive, analysis/denis_circuits.csv (Calcolo_FFT_27/FFT_Z3) | 25 | 35 | 40 | 1.5e-04 (50) | 10-50 |
| T27 | **ours, F_his@120** | 6 | 10 | 12 | 8.7e-05 (30) | 2-30 |
| T27 | ours, F_his@35 (Denis's model, same circuits) | 6 | 10 | 12 | 5.2e-05 (30) | 2-30 |
| T27 | Denis (F@35): his compiler, corrected target, recompile_fft/results.csv | 15 | 15 | 15 | 3.1e-06 (120) | 15-120 |
| DFT27 | **ours, F_his@120** | 3 | 5 | 7 | 1.8e-05 (13) | 2-60 |
| DFT27 | ours, F_his@35 (Denis's model, same circuits) | 3 | 5 | 7 | 1.8e-05 (13) | 2-60 |
| DFT27 | Denis (F@35): his compiler, corrected target, recompile_fft/results.csv | 58 | 58 | 58 | 2.1e-06 (65) | 58-80 |
| DFT27 | Denis (F@35): his compiler, corrected target, all recompile_fft/circuits/dft27/L*.json (incl. later L3-10 runs) | 3 | 5 | 7 | 2.1e-06 (65) | 3-80 |

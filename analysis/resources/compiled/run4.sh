#!/bin/bash
# round 13g: d=4 pieces past the archive depths (INV4, X4, X4^2, H on b_hi, H on b_lo); 25 idle cores 3-27
cd ~/s108_recompile_joint && source ~/s108_joint_snap/venv/bin/activate
cat analysis/resources/compiled/jobs4.txt | xargs -P 25 -L 1 sh -c 'c=$(( ($$ % 25) + 3 )); OMP_NUM_THREADS=1 XLA_FLAGS=--xla_cpu_multi_thread_eigen=false taskset -c 3-27 nice -n 19 chrt --idle 0 python3 analysis/resources/compile_powers.py "$0" "$1" "$2" "$3"' > analysis/resources/compiled/compile4.log 2>&1
echo ALL_DONE >> analysis/resources/compiled/compile4.log

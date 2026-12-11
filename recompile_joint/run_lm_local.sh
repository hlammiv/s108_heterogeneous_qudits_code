#!/bin/bash
# round 12, local share (DFT27, tw54, LVB, LU): 14 single-thread workers; results copied to lenore results_lm afterwards
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
xargs -P 14 -L 1 sh -c 'nice -n 10 python3 "$0" "$@" > logs_lm_local/$1_L$2.log 2>&1; tail -1 logs_lm_local/$1_L$2.log' < jobs_lm_local.txt > lm_local.log
echo ALL_DONE >> lm_local.log

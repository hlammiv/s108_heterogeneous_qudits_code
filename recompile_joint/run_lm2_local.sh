#!/bin/bash
# round 13, local share of the padded-seed LM jobs: 14 single-thread workers; results copied to lenore results_lm2 afterwards
cd "$(dirname "$0")"; mkdir -p logs_lm2_local
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
xargs -P 14 -L 1 sh -c 'nice -n 10 python3 "$0" "$@" > logs_lm2_local/$1_L$2.log 2>&1; tail -1 logs_lm2_local/$1_L$2.log' < jobs_lm2_local.txt > lm2_local.log
echo ALL_DONE >> lm2_local.log

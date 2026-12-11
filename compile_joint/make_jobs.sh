#!/bin/bash
# Writes jobs.txt: one run_one.py argument line per job (one random restart each).
# Jobs are ordered by seed so that every (target, L) gets restarts early.
R="--restarts 1 --batch 1 --polish 1 --adam 1500 --lbfgs 3000"
PHYS="10 --k_wall 4 --lam_wall 1"     # N_a = 37: 6 free guard levels + 4 penalised buffer
TRUNC="0 --k_wall 0 --lam_wall 0"     # N_a = 27 hard truncation (coauthor-style model)
LS="90 80 70 60 50 45 40 36 34 32 30 28 26 24 20"
NSEED=${1:-16}
{
for s in $(seq 0 $((NSEED-1))); do
for L in $LS; do echo "cuconj $L $PHYS $R --seed $s"; done
for L in $LS; do echo "crand $L $PHYS $R --seed $s"; done
for L in $LS; do echo "cuconj $L $TRUNC $R --seed $s"; done
for L in $LS; do echo "uconj $L $PHYS $R --seed $s"; done
for L in $LS; do echo "uconj_rand $L $PHYS $R --seed $s"; done
for L in $LS; do echo "uconj $L $TRUNC $R --seed $s"; done
done
} > jobs.txt
wc -l jobs.txt

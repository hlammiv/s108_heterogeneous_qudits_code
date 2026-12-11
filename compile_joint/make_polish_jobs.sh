#!/bin/bash
# One polish job per physical (target, L); polishes the top-2 stage-1 seeds.
{
for t in cuconj crand uconj uconj_rand; do
for L in 90 80 70 60 50 45 40 36 34 32 30 28 26 24 20 18 16 14 12 10 8 6 4; do
  echo "$t $L --g2 20 --k2 4 --lam2 0.01 --lbfgs 4000 --top 2"
done; done
} > jobs_polish.txt
wc -l jobs_polish.txt

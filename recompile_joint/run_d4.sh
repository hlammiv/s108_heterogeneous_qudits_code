#!/bin/bash
# round 13g: |b>_4 pieces (INV4, X4, X4SQ, Hbhi, Hblo) with our pipeline: stage 1 (4 seeds) + 3-min LM; idle cores 3-27
cd ~/s108_recompile_joint/recompile_joint && source ~/s108_joint_snap/venv/bin/activate
export SNAP_D=4 OMP_NUM_THREADS=1
R="taskset -c 3-27 nice -n 19 chrt --idle 0"
xargs -P 25 -L 1 sh -c "$R python3 run_one.py \"\$0\" \"\$1\" \"\$2\" --dims 12,32 --outdir results_d4" < jobs_d4.txt > d4.log 2>&1
python3 pick_d4.py > jobs_d4lm.txt
xargs -P 25 -L 1 sh -c "$R python3 lm_polish.py \"\$0\" \"\$1\" --N 32 --src \"\$2\" --minutes 3 --outdir results_d4lm" < jobs_d4lm.txt >> d4.log 2>&1
python3 export_d4.py > export_d4.log 2>&1
echo ALL_DONE >> d4.log

#!/bin/bash
# round 13f: 60-min LM on uconj L28-36 (time-limited plateau); nice 19 + SCHED_IDLE, cores 3-7
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
LAUNCH_NICE=19 LAUNCH_IDLE=1 python3 launcher.py 5 jobs_lm8.txt 3 > lm8.log 2>&1
echo ALL_DONE >> lm8.log

#!/bin/bash
# round 13i: padded LM (30 min) on the 9 cascade points after lm9; nice 19 + SCHED_IDLE, cores 3-11
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
LAUNCH_NICE=19 LAUNCH_IDLE=1 python3 launcher.py 9 jobs_lm10.txt 3 > lm10.log 2>&1
echo ALL_DONE >> lm10.log

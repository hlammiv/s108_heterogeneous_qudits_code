#!/bin/bash
# round 13h: padded LM (30 min) on the 16 remaining non-monotone points; nice 19 + SCHED_IDLE, cores 3-18
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
LAUNCH_NICE=19 LAUNCH_IDLE=1 python3 launcher.py 16 jobs_lm9.txt 3 > lm9.log 2>&1
echo ALL_DONE >> lm9.log

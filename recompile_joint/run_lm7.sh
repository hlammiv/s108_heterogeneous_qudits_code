#!/bin/bash
# round 13e: long LM (60 / 90 min) on the plateau depths below the extrapolated 1e-9 depth; nice 19 + SCHED_IDLE
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
LAUNCH_NICE=19 LAUNCH_IDLE=1 python3 launcher.py 27 jobs_lm7.txt 3 > lm7.log 2>&1
echo ALL_DONE >> lm7.log

#!/bin/bash
# round 13k: padded LM (30 min) on the 2 cascade bumps after lm11; nice 19 + SCHED_IDLE, cores 3-4
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
LAUNCH_NICE=19 LAUNCH_IDLE=1 python3 launcher.py 2 jobs_lm12.txt 3 > lm12.log 2>&1
echo ALL_DONE >> lm12.log

#!/bin/bash
# round 13j: padded LM (30 min) on the 4 remaining cascade bumps after lm10; nice 19 + SCHED_IDLE, cores 3-6
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
LAUNCH_NICE=19 LAUNCH_IDLE=1 python3 launcher.py 4 jobs_lm11.txt 3 > lm11.log 2>&1
echo ALL_DONE >> lm11.log

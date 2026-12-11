#!/bin/bash
# round 13, second share of the padded-seed LM jobs (moved off the desktop): 14 slots on cores 2-15
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
python3 launcher.py 14 jobs_lm2_local.txt 2 > lm2b.log 2>&1
echo ALL_DONE >> lm2b.log

#!/bin/bash
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
python3 launcher.py 6 jobs_lm_rev.txt 2 > lm_rev.log 2>&1
echo ALL_DONE >> lm_rev.log

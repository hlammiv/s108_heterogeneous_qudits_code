#!/bin/bash
# round 13c: third padded-seed pass (12 residual depths)
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
python3 launcher.py 12 jobs_lm4.txt 16 > lm4.log 2>&1
echo ALL_DONE >> lm4.log

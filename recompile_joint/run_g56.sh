#!/bin/bash
# round 11 restarted: loss at N = 56 (48 misses up to half of 1-F at 1e-5), 20000 L-BFGS steps
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
python3 launcher.py 16 jobs_g56.txt 16 > g56.log 2>&1
echo ALL_DONE >> g56.log

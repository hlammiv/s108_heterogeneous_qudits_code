#!/bin/bash
# round 13d: uconj was not in round 12; standard LM (best stored source) at every depth <= 36
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
python3 launcher.py 16 jobs_lm5.txt 16 > lm5.log 2>&1
echo ALL_DONE >> lm5.log

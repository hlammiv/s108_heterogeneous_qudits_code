#!/bin/bash
# round 13b: second padded-seed pass (depths that became non-monotone after round 13 improved their shallower neighbours)
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
python3 launcher.py 14 jobs_lm3.txt 2 > lm3_lo.log 2>&1 &
python3 launcher.py 16 jobs_lm3.txt 16 > lm3_hi.log 2>&1
wait
echo ALL_DONE >> lm3_hi.log

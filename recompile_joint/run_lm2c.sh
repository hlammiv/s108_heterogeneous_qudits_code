#!/bin/bash
# round 13, rerun of the padded-seed jobs skipped by the first pass (old launcher matched round-12 log names)
# usage: run_lm2c.sh NP OFF TAG
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
python3 launcher.py $1 jobs_lm2c.txt $2 > lm2c_$3.log 2>&1
echo ALL_DONE >> lm2c_$3.log

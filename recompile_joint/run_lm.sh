#!/bin/bash
# round 12: Levenberg-Marquardt polish of every compiled single piece at every stored depth (no fusions)
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
python3 launcher.py 16 jobs_lm.txt 16 > lm.log 2>&1
echo ALL_DONE >> lm.log

#!/bin/bash
# round 13: padded-seed LM (lm_polish.py --pad) for the 117 depths worse than a shallower circuit; 16 slots (cores 16-31)
cd ~/s108_recompile_joint/recompile_joint
source ~/s108_joint_snap/venv/bin/activate
python3 launcher.py 16 jobs_lm2.txt 16 > lm2.log 2>&1
wait
echo ALL_DONE >> lm2.log

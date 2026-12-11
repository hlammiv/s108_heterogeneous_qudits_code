#!/bin/bash
# CP-01b remote driver: stage 1 (16 restarts) then stage 2 (polish top 2) for MR MP MQ DFT27 FFT_Z3 T27.
# usage (on lenore, in ~/s108_recompile_joint/recompile_joint):  nohup bash run_cp01b.sh > cp01b.log 2>&1 &
PY=~/s108_joint_snap/venv/bin/python
python3 launcher.py 31 jobs_stage1_cp01b.txt > stage1_cp01b.log 2>&1
python3 launcher.py 31 jobs_polish_cp01b.txt > polish_cp01b.log 2>&1
echo CP01B_ALL_DONE

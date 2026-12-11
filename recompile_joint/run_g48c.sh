#!/bin/bash
# round 11: depth growth (20000 L-BFGS steps) of the floor pieces MP, MR, cuconj, inv27, FFT_Z3, MQ
cd ~/s108_recompile_joint/recompile_joint
python3 launcher.py 16 jobs_g48c.txt 16 > g48c.log 2>&1
echo ALL_DONE >> g48c.log

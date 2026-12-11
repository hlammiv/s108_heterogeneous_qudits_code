#!/bin/bash
# round 10: 48-level polish then depth growth for the Sigma(36x3) FFT stages
cd ~/s108_recompile_joint/recompile_joint
python3 launcher.py 16 jobs_fft_p48.txt 16 > fft_p48.log 2>&1
python3 launcher.py 16 jobs_fft_g48.txt 16 > fft_g48.log 2>&1
echo ALL_DONE >> fft_g48.log

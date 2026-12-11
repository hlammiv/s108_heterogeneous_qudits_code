#!/bin/bash
# CP-01b local finisher: wait for the lenore driver (run_cp01b.sh) to finish, pull results, then
# export -> verify -> thresholds -> derive_costs.   usage (from anywhere): nohup bash recompile_joint/finish_cp01b.sh > recompile_joint/finish_cp01b.log 2>&1 &
set -u
cd /home/hlamm/Desktop/QC/discrete_gates/s108_qudits
R=lenore_remote:s108_recompile_joint/recompile_joint
until ssh -o ConnectTimeout=20 lenore_remote 'grep -q CP01B_ALL_DONE ~/s108_recompile_joint/recompile_joint/cp01b.log'; do
  echo "$(date) waiting"; sleep 300
done
echo "$(date) remote done; pulling"
for d in results results_polish logs; do rsync -a "$R/$d/" "recompile_joint/$d/"; done
rsync -a "$R/stage1_cp01b.log" "$R/polish_cp01b.log" "$R/cp01b.log" recompile_joint/
NPROC=16 python3 -I recompile_joint/export.py > recompile_joint/export.log 2>&1 && echo "$(date) export ok"
python3 -I recompile_joint/verify.py > recompile_joint/verify.log 2>&1 && echo "$(date) verify ok"; tail -1 recompile_joint/verify.txt
python3 -I recompile_joint/thresholds.py > /dev/null 2>&1 && echo "$(date) thresholds ok"
python3 -I analysis/resources/derive_costs.py > analysis/resources/derive_costs.log 2>&1 && echo "$(date) derive_costs ok"
echo FINISHER_DONE

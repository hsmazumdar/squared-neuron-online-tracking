#!/bin/bash
# shared_sep (ALGO_ID 4) verification at WD=24 + re-verification of sq/dual/fq with the unchanged core (30 Dec 2026 IST)
export TZ=Asia/Kolkata
cd /workspace/papilio_squared_nlms
for s in rotate_fast eigdrift; do
  tb/run_core.sh sim/${s}_shared_wd24 > logs/core_${s}_shared_wd24.log 2>&1 &
  tb/run_top.sh sim/${s}_shared_wd24 > logs/top_${s}_shared_wd24.log 2>&1 &
done
wait
for s in rotate_fast eigdrift; do for a in sq dual fq; do tb/run_core.sh sim/${s}_${a}_wd24 > logs/recheck_core_${s}_${a}_wd24.log 2>&1 & done; wait; done
echo ALLDONE $(date) > logs/run_shared_wd24.done

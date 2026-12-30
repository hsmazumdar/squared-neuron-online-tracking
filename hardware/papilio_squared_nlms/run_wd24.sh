#!/bin/bash
# full verification at the chosen word length WD=24 (F=16)
cd /workspace/papilio_squared_nlms
python3 model/gen_vectors.py 24 2048 rotate_fast > logs/gen_rotate_fast_wd24.log 2>&1 &
python3 model/gen_vectors.py 24 2048 eigdrift 200 > logs/gen_eigdrift_wd24.log 2>&1
wait
for s in rotate_fast eigdrift; do
  tb/run_core.sh sim/${s}_sq_wd24 > logs/core_${s}_sq_wd24.log 2>&1 &
  tb/run_core.sh sim/${s}_dual_wd24 > logs/core_${s}_dual_wd24.log 2>&1
  wait
  tb/run_core.sh sim/${s}_fq_wd24 > logs/core_${s}_fq_wd24.log 2>&1 &
  [ $s = rotate_fast ] && for a in sq dual fq; do tb/run_top.sh sim/${s}_${a}_wd24 > logs/top_${s}_${a}_wd24.log 2>&1; done
  wait
done
echo ALLDONE > logs/run_wd24.done

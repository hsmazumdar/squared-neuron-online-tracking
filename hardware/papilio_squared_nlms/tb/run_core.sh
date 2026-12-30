#!/bin/bash
# usage: tb/run_core.sh sim/<scen>_<algo>_wd<WD>
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd); D=$ROOT/$1
cd "$D"
iverilog -g2005 -I. -o tb_core.vvp $ROOT/tb/tb_core.v $ROOT/rtl/sqnlms_core.v
nice -n 5 vvp -n tb_core.vvp | tee sim_core.log

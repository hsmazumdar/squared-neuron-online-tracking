#!/bin/bash
# usage: tb/run_top.sh sim/<scen>_<algo>_wd<WD>
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd); D=$ROOT/$1
cd "$D"
iverilog -g2005 -I. -o tb_top.vvp $ROOT/tb/tb_top.v $ROOT/rtl/papilio_sqnlms_top.v $ROOT/rtl/sqnlms_core.v $ROOT/rtl/uart_rx.v $ROOT/rtl/uart_tx.v
nice -n 5 vvp -n tb_top.vvp | tee sim_top.log

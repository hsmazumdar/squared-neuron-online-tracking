# build_ise.tcl - Papilio Pro shared squared/quadratic NLMS core, WD=24
# Run from this directory in an ISE 14.7 command prompt:   xtclsh build_ise.tcl
# (structure follows SENA sena2026/fpga_papilio_logic_learn/ise/build_ise.tcl)
if {[file exists papilio_shared_top.xise]} { file delete -force papilio_shared_top.xise }
foreach f [glob -nocomplain *.ngc *.ngd *.ncd *.pcf *.bit *.bgn *.drc *.pad *.par *.unroutes *.xpi *.map *.mrp *.psr *.syr *.twr *.twx *.xrpt *_summary.html *_usage.xml] {
    catch {file delete -force $f}
}
file copy -force ../../rtl/mem/prog_shared_wd24.mem prog_shared_wd24.mem
project new papilio_shared_top.xise
project set family "Spartan6"
project set device "xc6slx9"
project set package "tqg144"
project set speed "-2"
xfile add ../../rtl/uart_rx.v
xfile add ../../rtl/uart_tx.v
xfile add ../../rtl/sqnlms_core.v
xfile add ../../rtl/papilio_sqnlms_top.v
xfile add ../../rtl/papilio_shared_top.v
xfile add papilio_pro.ucf
project set top "papilio_shared_top"
project set "Generate Detailed MAP Report" true -process "Map"
project set "Report Type" "Verbose Report" -process "Generate Post-Place & Route Static Timing"
process run "Generate Programming File"
set status [process get "Generate Programming File" status]
puts "Generate Programming File: $status"
if {![file exists papilio_shared_top.bit]} {
    puts "ERROR: bitstream missing - see papilio_shared_top.syr / _map.mrp / .par / .twr"
    project close
    exit 1
}
project close

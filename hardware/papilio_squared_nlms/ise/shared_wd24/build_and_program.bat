@echo off
rem Run from an ISE 14.7 command prompt (settings64.bat) in this folder.
xtclsh build_ise.tcl || exit /b 1
rem Program the FPGA (SRAM, lost at power-off). papilio-prog ships with Papilio Loader.
papilio-prog -v -f papilio_shared_top.bit

#!/bin/bash
set -e
cd "$(dirname "$0")"
source /tools/Xilinx/Vivado/2024.2/settings64.sh
xvlog --sv rf_integer8_rtl.sv rf_axi.v tb_axi.sv > xvlog.log 2>&1
xelab tb_axi -s signfix_behavioral > xelab.log 2>&1
xsim signfix_behavioral -runall > xsim.log 2>&1
grep -q '^TEST_PASS 5 inputs, 55 outputs' xsim.log
! grep -q 'Fatal:' xsim.log
vivado -mode batch -source signfix_synth.tcl -log synth.log -journal synth.jou > synth_console.log 2>&1
grep -q '^SIGNFIX_SYNTH_PASS' synth_console.log

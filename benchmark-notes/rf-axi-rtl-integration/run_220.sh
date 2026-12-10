#!/bin/bash
set -e
cd "$(dirname "$0")"
python3 prepare_220.py
cd axi_regression_220
source /tools/Xilinx/Vivado/2024.2/settings64.sh
rm -f xsim_pass_utc.txt
date -u +%FT%TZ > xsim_start_utc.txt
xvlog --sv rf_integer8_rtl.sv rf_axi.v tb_axi.sv > xvlog.log 2>&1
xelab tb_axi -s rf_axi_220_tb > xelab.log 2>&1
/usr/bin/time -p xsim rf_axi_220_tb -runall > xsim.log 2>&1
grep -q '^TEST_PASS 220 inputs, 2420 outputs' xsim.log
! grep -q 'Fatal:' xsim.log
date -u +%FT%TZ > xsim_pass_utc.txt

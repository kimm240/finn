#!/bin/bash
cd /home/user/ai-toolchain-benchmark-20261208/rf/zynq7_rf_axi_rtl_20261210 || exit 1
source /tools/Xilinx/Vivado/2024.2/settings64.sh
rm -f xsim_pass_utc.txt
date -u +%FT%TZ > xsim_start_utc.txt
xvlog --sv rf_integer8_rtl.sv rf_axi.sv tb_axi.sv > xvlog.log 2>&1 || exit 1
xelab tb_axi -s rf_axi_tb > xelab.log 2>&1 || exit 1
/usr/bin/time -p xsim rf_axi_tb -runall > xsim.log 2>&1
rc=$?
echo "EXIT=$rc" >> xsim.log
if [ "$rc" -eq 0 ] && grep -q '^TEST_PASS' xsim.log && ! grep -q 'Fatal:' xsim.log; then
 date -u +%FT%TZ > xsim_pass_utc.txt
 exit 0
fi
exit 1

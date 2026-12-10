#!/bin/bash
set -e
cd "$(dirname "$0")"
source /tools/Xilinx/Vivado/2024.2/settings64.sh
xvlog --sv finn_axi_bridge.v tb_bridge.sv > xvlog.log 2>&1
xelab tb_bridge -s finn_bridge_mock > xelab.log 2>&1
xsim finn_bridge_mock -runall > xsim.log 2>&1
grep -q '^TEST_PASS' xsim.log
! grep -q 'Fatal:' xsim.log

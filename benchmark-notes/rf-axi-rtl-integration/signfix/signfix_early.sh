#!/bin/bash
set -e
cd "$(dirname "$0")"
mkdir -p early
cd early
source /tools/Xilinx/Vivado/2024.2/settings64.sh
cp ../fixtures.txt .
sed 's/dut\.inst\.core\./dut.core./g' ../../zynq7_rf_axi_rtl_20261210/postsynth_diagnosis/tb_early_postsynth.sv > tb_early.sv
xvlog --sv ../signfix_post_synth.v tb_early.sv "$XILINX_VIVADO/data/verilog/src/glbl.v" > xvlog.log 2>&1
xelab -L unisims_ver -L unimacro_ver -L secureip tb_axi glbl -s signfix_early > xelab.log 2>&1
xsim signfix_early -runall > xsim.log 2>&1
grep -q '^EARLY_TRACE_DONE' xsim.log
! grep -q 'Fatal:' xsim.log
grep '^EARLY state' xsim.log > early_gate.txt
diff -u ../../zynq7_rf_axi_rtl_20261210/postsynth_diagnosis/early_beh.txt early_gate.txt > early_diff.txt
echo EARLY_TRACE_MATCH

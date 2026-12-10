#!/bin/bash
set -e
cd "$(dirname "$0")"
source /tools/Xilinx/Vivado/2024.2/settings64.sh
python3 prepare_early_trace.py
for mode in behavioral postsynth; do
 mkdir -p "postsynth_diagnosis/trace_$mode"
 cp fixtures.txt "postsynth_diagnosis/trace_$mode/fixtures.txt"
 cp ./*.mem "postsynth_diagnosis/trace_$mode/"
 cd "postsynth_diagnosis/trace_$mode"
 if [ "$mode" = behavioral ]; then
  xvlog --sv ../../rf_integer8_rtl.sv ../../rf_axi.v ../tb_early_behavioral.sv > xvlog.log 2>&1
  xelab tb_axi -s early_snapshot > xelab.log 2>&1
 else
  xvlog --sv ../accel_post_synth.v ../tb_early_postsynth.sv "$XILINX_VIVADO/data/verilog/src/glbl.v" > xvlog.log 2>&1
  xelab -L unisims_ver -L unimacro_ver -L secureip tb_axi glbl -s early_snapshot > xelab.log 2>&1
 fi
 xsim early_snapshot -runall > xsim.log 2>&1
 grep -q '^EARLY_TRACE_DONE' xsim.log
 ! grep -q 'Fatal:' xsim.log
 cd ../..
done

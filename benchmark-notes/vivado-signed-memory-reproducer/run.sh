#!/bin/bash
source /tools/Xilinx/Vivado/2024.2/settings64.sh
for mode in original fixed; do
 mkdir -p "$mode"
 python3 prepare_variant.py "$mode" "$mode/probe.sv" || exit 1
 cp tb.sv synth.tcl "$mode/"
 cd "$mode" || exit 1
 xvlog --sv probe.sv tb.sv > rtl_xvlog.log 2>&1 || exit 1
 xelab tb -s rtl_sim > rtl_xelab.log 2>&1 || exit 1
 xsim rtl_sim -runall > rtl_xsim.log 2>&1 || exit 1
 grep -q '^TEST_PASS' rtl_xsim.log || exit 1
 vivado -mode batch -source synth.tcl -log synth.log -journal synth.jou > synth_console.log 2>&1 || exit 1
 grep -q '^PROBE_SYNTH_PASS' synth_console.log || exit 1
 xvlog --sv probe_post.v tb.sv "$XILINX_VIVADO/data/verilog/src/glbl.v" > gate_xvlog.log 2>&1 || exit 1
 xelab -L unisims_ver -L unimacro_ver -L secureip tb glbl -s gate_sim > gate_xelab.log 2>&1 || exit 1
 xsim gate_sim -runall > gate_xsim.log 2>&1
 if grep -q '^TEST_PASS' gate_xsim.log && ! grep -q 'Fatal:' gate_xsim.log; then
  echo "$mode post-synth PASS"
 else
  echo "$mode post-synth FAIL"
  if [ "$mode" = fixed ]; then exit 1; fi
 fi
 cd .. || exit 1
done

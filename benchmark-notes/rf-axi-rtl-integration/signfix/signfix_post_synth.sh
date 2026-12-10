#!/bin/bash
set -e
cd "$(dirname "$0")"
mkdir -p post_synth
cd post_synth
source /tools/Xilinx/Vivado/2024.2/settings64.sh
cp ../fixtures.txt .
python3 -c 'from pathlib import Path; s=Path("../tb_axi.sv").read_text(); pairs=[("sample<5;","sample<1;"),("repeat(4) @(negedge clk); resetn=1;","repeat(20) @(negedge clk); resetn=1;"),("TEST_PASS 5 inputs, 55 outputs","TEST_PASS 1 inputs, 11 outputs")];
for a,b in pairs:
 if s.count(a)!=1: raise SystemExit("unexpected testbench: "+a)
 s=s.replace(a,b)
Path("tb_post.sv").write_text(s)'
xvlog --sv ../signfix_post_synth.v tb_post.sv "$XILINX_VIVADO/data/verilog/src/glbl.v" > xvlog.log 2>&1
xelab -L unisims_ver -L unimacro_ver -L secureip tb_axi glbl -s signfix_post_tb > xelab.log 2>&1
xsim signfix_post_tb -runall > xsim.log 2>&1
grep -q '^TEST_PASS 1 inputs, 11 outputs' xsim.log
! grep -q 'Fatal:' xsim.log

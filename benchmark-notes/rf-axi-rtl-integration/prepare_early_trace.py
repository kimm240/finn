#!/usr/bin/env python3
"""Create short behavioral and post-synth traces for first RF MAC operations."""
from pathlib import Path
root=Path(__file__).resolve().parent
tb=(root/'tb_axi.sv').read_text()
tb=tb.replace('repeat(4) @(negedge clk); resetn=1;', 'repeat(20) @(negedge clk); resetn=1;')
needle='   axi_write(0,1,0,0);'
if tb.count(needle)!=1: raise SystemExit('testbench layout changed')
gateacc=','.join('dut.inst.core.\\acc_reg_n_0_['+str(i)+'] ' for i in range(31,-1,-1))
gate='{' + gateacc + '}'
for mode,expr,state in [('behavioral','dut.core.acc','dut.core.state'),
                        ('postsynth',gate,'dut.inst.core.state_reg')]:
    trace=needle+'\n   repeat(35) begin @(negedge clk); $display("EARLY state=%0d acc=%0d", '+state+', $signed('+expr+')); end\n   $display("EARLY_TRACE_DONE"); $finish;'
    (root/'postsynth_diagnosis'/('tb_early_'+mode+'.sv')).write_text(tb.replace(needle,trace))

set_param general.maxThreads 2
read_verilog -sv rf_integer8_rtl.sv
read_verilog rf_axi.v
synth_design -mode out_of_context -top rf_axi -part xc7z020clg400-1
report_utilization -file utilization_synth.rpt
write_verilog -mode funcsim -force signfix_post_synth.v
puts "SIGNFIX_SYNTH_PASS"

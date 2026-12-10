set_param general.maxThreads 2
read_verilog -sv probe.sv
synth_design -top signext_probe -part xc7z020clg400-1 -mode out_of_context
write_verilog -mode funcsim -force probe_post.v
puts "PROBE_SYNTH_PASS"

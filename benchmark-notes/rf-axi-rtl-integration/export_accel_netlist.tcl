open_checkpoint ../vivado/rf_board.runs/system_accel_0_synth_1/system_accel_0.dcp
puts "TOP_DESIGN [current_design]"
write_verilog -mode funcsim -force -rename_top rf_axi accel_post_synth.v
puts "NETLIST_EXPORT_PASS"

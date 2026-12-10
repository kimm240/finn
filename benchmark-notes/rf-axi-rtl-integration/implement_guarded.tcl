set_param general.maxThreads 2
open_project ./vivado/rf_board.xpr
set synth_start [clock milliseconds]
puts "SYNTH_START_UTC [clock format [clock seconds] -gmt 1 -format {%Y-%m-%dT%H:%M:%SZ}]"
launch_runs synth_1 -jobs 1
wait_on_run synth_1
set synth_status [get_property STATUS [get_runs synth_1]]
puts "SYNTH_STATUS $synth_status"
puts "SYNTH_WALL_SECONDS [expr {([clock milliseconds]-$synth_start)/1000.0}]"
if {![string match {*Complete*} $synth_status]} {error "SYNTH_FAILED: $synth_status"}
set impl_start [clock milliseconds]
puts "IMPL_START_UTC [clock format [clock seconds] -gmt 1 -format {%Y-%m-%dT%H:%M:%SZ}]"
launch_runs impl_1 -to_step write_bitstream -jobs 1
wait_on_run impl_1
set impl_status [get_property STATUS [get_runs impl_1]]
puts "IMPL_STATUS $impl_status"
puts "IMPL_WALL_SECONDS [expr {([clock milliseconds]-$impl_start)/1000.0}]"
if {![string match {*Complete*} $impl_status]} {error "IMPL_FAILED: $impl_status"}
open_run impl_1
report_timing_summary -file timing_guarded.rpt
report_utilization -file utilization_guarded.rpt
write_hw_platform -fixed -include_bit -force board_guarded.xsa
puts "BOARD_IMPLEMENTATION_PASS"

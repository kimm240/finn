if {$argc != 6} { error "expected bitstream ps7_init elf input output count" }
lassign $argv bitfile psfile elf input output n
if {![string is integer -strict $n] || $n < 1 || $n > 128} {error "count must be 1..128"}
if {[file size $input] != $n * 256} {error "input byte count mismatch"}
set symbols [exec /tools/Xilinx/Vitis/2024.2/gnu/aarch32/lin/gcc-arm-none-eabi/bin/arm-none-eabi-nm -n $elf]
if {![regexp -line {^([0-9a-f]+) T _start$} $symbols -> entry]} {error "entry missing"}
scan $entry %x startaddr
connect
targets -set -filter {name =~ "*Cortex-A9*#0"}
rst -system
after 1000
targets -set -filter {name =~ "*Cortex-A9*#0"}
catch {stop}
targets -set -filter {name =~ "*Cortex-A9*#1"}
catch {stop}
targets -set -filter {name =~ "xc7z020"}
fpga -file $bitfile
targets -set -filter {name =~ "*Cortex-A9*#0"}
source $psfile
set sil [ps_version]
if {$sil == $PCW_SILICON_VER_1_0 || $sil == $PCW_SILICON_VER_2_0} {error "unsupported silicon"}
ps7_mio_init_data_3_0
ps7_pll_init_data_3_0
ps7_clock_init_data_3_0
ps7_ddr_init_data_3_0
ps7_peripherals_init_data_3_0
ps7_post_config
dow -clear $elf
dow -data $input 0x18000
mwr 0x23000 0
mwr 0x23004 $n
mwr 0x23014 0
mwr 0x23018 0
mwr 0x2301c 0
rwr cpsr 0x000001d3
rwr pc $startaddr
con
# This is a watchdog wait, not an inference timing measurement.
after 10000
stop
set magic [lindex [mrd -value 0x23000 1] 0]
if {[expr {wide($magic)&0xffffffff}] != 0x5246444e} {error "runner failed or timed out: [mrd 0x23000 3]"}
puts "RUNNER_CONTROL_REGISTERS [mrd -value 0x2300c 2]"
puts "RUNNER_CACHE_EVENTS [mrd -value 0x23014 3]"
mrd -bin -file $output 0x20000 [expr {$n * 15}]
if {[file size $output] != $n * 60} {error "output size mismatch"}
puts "BOARD_TRANSFER_OK $n"
exit

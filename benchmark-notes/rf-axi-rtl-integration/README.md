# RF AXI-Lite RTL integration

Behavioral XSim 2024.2 passed on 2026-12-10: five independent existing QONNX fixtures, 55/55 output values, both AXI write-channel orderings, response backpressure, invalid accesses and an input write during computation. The wrapper counted 198,658 clock cycles on each sample; this is the wrapper's count, not an end-to-end CPU/FPGA measurement. Subsequent AXI regression passed all 220 inputs and 2,420 outputs; see RUNTIME.md and xsim_220.log.

Register map: 0x000 control (write bit 0 to start; read bit 0 completed, bit 1 busy), 0x004 wrapper cycle count, 0x400 + 4*i signed 8-bit input (i=0..255), 0x800 + 4*i signed 32-bit output (i=0..10). Writes while busy return SLVERR. Writes with low byte strobe clear do not update data or start.

Run from this directory with Vivado 2024.2 installed at the path in run_xsim.sh. The script compiles, elaborates, and requires both exit success and the TEST_PASS marker. Fixture and six memories are included. The RTL has not been synthesized with this wrapper, attached to a Zynq processing system, timed, or run on the board. The 220-input regression is not exhaustive AXI protocol compliance. The testbench simulation clock is 100 MHz; it is not a hardware timing result.

The active agent used a previously developed core and fixtures, so wrapper development is integration work and must not be reported as an independent agent's full-model design time. Start of this integration attempt was 2026-12-10T05:28:47Z; simulation passed at 05:31:31Z, approximately 164 seconds wall time, including compile and simulation, excluding earlier core development and excluding physical implementation.

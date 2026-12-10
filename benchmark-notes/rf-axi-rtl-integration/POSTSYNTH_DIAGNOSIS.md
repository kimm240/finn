# First synthesis divergence

A functional XSim simulation of the exported synthesis checkpoint and AXI testbench reproduced the board's first incorrect output exactly: 157449 versus reference 5360, in 198658 wrapper cycles. This establishes that this divergence occurs at or before the synthesized accelerator netlist; it does not establish its root cause. The stage ran for 142.73 s wall on the shared host and returned a failing validation status.

A shorter aligned behavioral-versus-post-synthesis trace shows the first convolution accumulator diverging. For the first input at the point shown, behavioral accumulator is -2037 and synthesized accumulator is -21237. Their difference of 19200 equals 256 * 75; the next negative input yields a corresponding 256 * 62 difference. These observations are consistent with a negative signed byte being interpreted as unsigned, but are a hypothesis pending a verified fix and re-simulation.

The isolated candidate stores the input bytes as signed 8-bit values and explicitly sign-extends them on read. Behavioral simulation passes five inputs; candidate synthesis and post-synthesis verification are still in progress. No fix or valid FPGA inference is claimed until gate-level and board outputs pass. Paths for the trace scripts and raw logs are included.

# Same-board RF CPU and FPGA phase timing on 64 inputs

The full quantized RF model was run on Cortex-A9 with separate input copy,
computation and output copy counters, and compared with saved FINN, direct
HLS and direct RTL physical FPGA measurements on the same first 64 frames.
All 704 outputs matched in each path. Times are nominal milliseconds using
the configured 650 MHz ARM clock.

| Path | Input phase median | Compute and wait median | Output phase median | Per-frame total median |
|---|---:|---:|---:|---:|
| ARM CPU | 0.021342 | 20.899839 | 0.000983 | 20.922164 |
| FINN FPGA | 0.153651 | 1.445926 | 0.005829 | 1.605406 |
| Direct HLS FPGA | 0.048743 | 0.838694 | 0.005820 | 0.893257 |
| Direct RTL FPGA | 0.153655 | 7.947042 | 0.005829 | 8.106526 |

CPU input means OCM to stack copy; FPGA input means OCM to AXI register
writes. The FPGA compute phase includes polling. CPU output means stack to
OCM copy; FPGA output includes AXI register reads. Both include relevant
barriers and PMU reads. Per-frame total median is not necessarily the sum of
separate phase medians. JTAG, preprocessing and postprocessing are excluded.
Bare-metal ARM caches/MMU are disabled; configured clock and PMU are not
independently calibrated. Different binaries and program layouts mean the
CPU compute figure should not be added to the independently measured
4,400-frame model-only median. This is not an optimized Linux benchmark.

The [runner](runner.cpp) and [board Tcl](run_board.tcl) use the linker script,
startup assembly and integer model source in the parent directory, plus local
weights, input data, FPGA bitstream and PS initialization files documented
there. The files and model are not standalone. The board command took
15.25 s wall including JTAG and fixed watchdog; that is not inference latency.

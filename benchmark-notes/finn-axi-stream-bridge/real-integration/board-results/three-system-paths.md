# Same-board RF ResNet: complete system build and execution

These are physical Arty Z7-20 systems using the same quantized RF ResNet weights and the same 220 input frames. Each matched all 2,420 integer outputs against the reference. The resource numbers are **whole routed systems**, including the processing-system/AXI integration and each accelerator. Implementation timing goes through bitstream creation.

| Path | LUT | FF | DSP | BRAM tile | Vivado synthesis wall | Implementation + bitstream wall | CPU→AXI→FPGA→CPU median |
|---|---:|---:|---:|---:|---:|---:|---:|
| FINN | 18,117 | 6,343 | 1 | 9.5 | 212.103 s | 146.431 s | 1.6054 ms |
| Direct HLS | 3,733 | 3,958 | 72 | 46.5 | 266.722 s | 113.448 s | 0.8933 ms |
| Direct RTL | 8,550 | 930 | 4 | 0 | 277.574 s | 120.051 s | 8.1065 ms |

The implementations have different buffering and interfaces. Direct HLS packs four input bytes per AXI word, the other two write one; these are not area- or interface-normalized comparisons. FINN generated the accelerator separately before system synthesis; direct HLS also required HLS-to-RTL synthesis; the table intentionally omits those earlier stages instead of pretending the Vivado times are total development or total build cost. Agent implementation/debug time was not independently measured and is unknown for all three. The runs used different host loads, so wall times are not controlled compiler-speed measurements.

All recorded WNS values at a 40 ns constraint were positive: FINN +22.981 ns, HLS +19.629 ns, RTL +14.639 ns, for the implemented system and reported constraints. The bare-metal CPU runs with caches and MMU disabled. Times assume configured CPU 650 MHz and FPGA 25 MHz; clocks and PMU were not independently calibrated. Per-input execution includes CPU copies through AXI, start/poll and output reads; it excludes JTAG, input quantization, preprocessing and postprocessing. DDR preset warnings remain; test runner used on-chip memory.

A later 4,400-input FINN board run is complete, with the same-input HLS/RTL runs ongoing; those must not be inferred from the 220-input table. hls4ml, ScaleHLS and Vitis AI have no matched completed full-system board result in this table. See `three-system-paths.json` and `summarize-three-system-paths.py` for source-derived values.

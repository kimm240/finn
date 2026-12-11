# RF board: 4,400-frame latency and build-time scope

`rf/arm_cpu_fresh4400_20261211/comparison_final.json` records the same 4,400 quantized inputs, 48,400/48,400 scores matched for each of the three FPGA paths versus ARM, and the following median nominal ARM-cycle-derived times. These match the earlier 220-frame medians, but are also independently reported for the full 4,400-frame run.

| Path | Median nominal ms, 4,400 frames | System Vivado synthesis seconds | Implementation through bitstream seconds | Routed WNS ns |
|---|---:|---:|---:|---:|
| FINN | 1.605406 | 212.103 | 146.431 | 22.981 |
| Direct HLS | 0.893257 | 266.722 | 113.448 | 19.629 |
| Direct RTL | 8.106526 | 277.574 | 120.051 | 14.639 |
| Cortex-A9 CPU | 20.685392 | n/a | n/a | n/a |

FPGA measurements include CPU AXI writes, polling and reads. The CPU timing is model-only, excluding copies; its caches and MMU were disabled. Both exclude preprocessing and JTAG; clocks and PMU were not independently calibrated. Thus this is not a controlled CPU-versus-FPGA speedup. The design interfaces and buffering differ, and WNS is for the individual routed systems at the requested FPGA clock, not a universal maximum frequency.

Build intervals come from `rf/same_board_three_path_system_summary_20261211.json`: separate Vivado commands under different host load, excluding model creation and prior RTL generation. Implementation includes bitstream generation. They are not independent agent development time. Source records and raw reports are required for full reproduction and are not included in this note.

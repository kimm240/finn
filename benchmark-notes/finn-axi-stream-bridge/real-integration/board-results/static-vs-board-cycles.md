# FINN static estimate versus board cycle count

The exact RF ResNet stitched IP from `output_integer8_zynq25_20261210` was integrated into an Arty Z7-20 system. The board project references that build's IP repository. Across 220 RF inputs, all 2,420 integer output values matched the reference.

| Quantity | Cycles | Nominal time at configured 25 MHz |
|---|---:|---:|
| FINN `critical_path_cycles` estimate | 139,353 | 5.57412 ms |
| Board FPGA wrapper counter, command to final output | 36,129 | 1.44516 ms |

The estimate is 3.86× the measured counter (103,224 cycles greater) for this case. The measurements have related but nonidentical boundaries: the wrapper includes start/stream/final-output behavior and excludes CPU AXI input/output copies; FINN statically sums each node's estimated processing cycles along a longest graph path and its documented method assumes no overlap. Dataflow streaming can overlap nodes, so that estimate is explicitly pessimistic, not a cycle-accurate prediction or evidence that every model will have this factor. The independent RTL simulation previously showed 36,131 cycles under its own transaction accounting.

For context the CPU-to-FPGA-to-CPU median was 1.6054 ms on the same board, based on a 650 MHz configured CPU counter and excluding JTAG, preprocessing and postprocessing. Both clock rates and the PMU were not independently calibrated, caches/MMU were disabled, and this is not a standard optimized CPU baseline. The FINN report's 24,576-cycle slowest node and 1,017.25 FPS are analytic steady-state throughput estimates, **not** measured batch throughput and not interchangeable with single-frame latency.

Recompute using `compare-static-to-board-cycles.py`; it validates the board output count, the shared build/IP path and source report. The comparison itself took 0.035 s and does not measure agent development time. See `static-vs-board-cycles.json` for provenance and precise values.

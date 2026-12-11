# RF quantized CPU baseline on the same 4,400 frames

2026-12-11 UTC. The full quantized RF ResNet native C++ implementation was run
single-threaded on the shared remote x86 host. All 1,126,400 input bytes
matched the FINN physical board's input batches. All 48,400 integer output
scores matched the FINN board's 4,400 recorded outputs; earlier cross-board
comparison established equality to the direct HLS and RTL board outputs.

| Measurement | Value |
|---|---:|
| Sample count | 4,400 |
| Warm-up calls | 20 |
| Median per-call wall time | 0.185018 ms |
| 95th percentile, nearest rank | 0.205082 ms |
| Mean | 0.183868 ms |
| Measured loop wall time | 0.817210 s |
| Matched scores | 48,400 / 48,400 |

The time surrounds a Python ctypes call to the C++ function and includes
call overhead, but excludes preprocessing and transfer. CPU affinity was
set to CPU 15; other synthesis jobs were active. This is an x86 host,
not the Zynq ARM. The physical FPGA measurements include bare-metal ARM
AXI writes, polling and reads, at nominal 650 MHz ARM/25 MHz FPGA clocks,
with caches/MMU disabled and no independent clock/PMU calibration. These
different boundaries and machines prevent a like-for-like speedup claim.

The harness is [benchmark_rf_same_integer_cpu_fresh4400.py](benchmark_rf_same_integer_cpu_fresh4400.py).
It expects the existing local experiment inputs, native library and board
binary outputs under `/home/user/ai-toolchain-benchmark-20261208/rf`;
the harness alone does not contain the model, dataset or board output files.
Input text SHA-256: `5529bd7aef5bf7154636b662076cf30ea030aa8d319ade201723e8c331634452`.
Concatenated board input bytes SHA-256:
`6925539e96f27ef498ab8a43811e24be0ed5b057487e7ce4518424f2acc03fb4`.
Native library SHA-256:
`ed3687c187edc8a7b4c9834e409e28bca0f03f0e5bba89c88ba48dc8267005f7`.

This execution time is not agent development time, which was not
independently captured for the original design.

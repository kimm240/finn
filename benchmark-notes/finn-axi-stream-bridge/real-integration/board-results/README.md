# FINN RF model: physical board validation

On the same Arty Z7-20 (xc7z020clg400-1), same quantized RF model and weights, and same 220 input vectors as the direct RTL and direct HLS baselines, the FINN system matched all **2,420/2,420** reference integers. Validation used 128+92 input batches, the PS ARM Cortex-A9, AXI-Lite bridge, and FINN accelerator. FPGA clock was configured at 25 MHz and ARM at 650 MHz; these clocks and PMU were not independently calibrated.

| Path | Median ARM input-to-result time | Routed whole-system LUT | FF | DSP | BRAM tiles |
| --- | ---: | ---: | ---: | ---: | ---: |
| ARM CPU only | 51.866 ms | — | — | — | — |
| ARM + direct RTL | 8.107 ms | 8,550 | 930 | 4 | 0 |
| ARM + direct HLS | 0.893 ms | 3,733 | 3,958 | 72 | 46.5 |
| ARM + FINN | 1.605 ms | 18,117 | 6,343 | 1 | 9.5 |

ARM I-cache, D-cache, and MMU were disabled in all timed runs; this is not an optimized Linux CPU baseline. Timings exclude JTAG, FPGA programming, model preprocessing and postprocessing. They include CPU writes to the FPGA, start/poll, and output reads. HLS packs four input bytes per AXI word while the FINN and direct RTL bridges write one byte per 32-bit register, and the accelerator architectures differ, so the table does not isolate a compiler-only difference.

FINN wrapper counter reported 36,129 FPGA cycles per inference (1.44516 ms at nominal 25 MHz), excluding input writes and result reads. Its whole-system implementation reports setup WNS +22.981 ns, hold WHS +0.023 ns, synthesis 212.103 s, and implementation through bitstream 146.431 s. The guarded build including setup and report generation took 387.480 s. Hardware test batches took 15.251 and 15.574 s host wall time including fixed 10-second JTAG watchdog waits; these are not inference times. The bitstream SHA-256 is `9a250b5788a761f636cd5f71fe4bc20da2ffac289c117ac61a223561d05bd939`.

Two board-preset DDR DQS-to-clock warnings occurred during block design generation; this experiment uses the existing OCM-based runner and does not establish DDR correctness. An independent fresh-agent development duration was not recorded. Full dataset accuracy, other AI models, hls4ml hardware results, and Vitis AI DPU board latency remain outside this result.

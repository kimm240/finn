# Three physical FPGA implementations: 4,400 paired RF frames

FINN, direct HLS and direct RTL were run sequentially on the same Arty Z7-20, using the same 4,400 held-out RadioML2016.10a signals and common quantized RF ResNet weights. The runs completed successfully. For every input batch the input hashes match across all three. Their board output files were directly compared: **all 48,400 integer scores are identical across the three physical FPGA designs**. The same expected scores were also checked against QONNX on all 4,400 inputs.

Each FPGA path predicted 1,260/4,400 labels correctly (28.64%); FP32 CPU predicted 1,304/4,400 (29.64%). Integer FPGA and FP32 classifications agree on 3,686/4,400 (83.77%). The 4,400 frames were excluded from the model's original training/validation selection but are from the same corpus. This verifies these designs for these inputs; it is not a claim about arbitrary inputs or other models.

| Physical FPGA path | CPU↔FPGA median, nominal | FPGA-side counter |
|---|---:|---:|
| FINN | 1.6054 ms | 36,129 cycles |
| Direct HLS | 0.8933 ms | unavailable |
| Direct RTL | 8.1065 ms | 198,658 cycles |

The execution interval covers CPU input writes, start/poll and output reads, excluding preprocessing, postprocessing and JTAG. The ARM PMU and configured CPU 650 MHz / FPGA 25 MHz clocks were not independently calibrated; caches and MMU were disabled. The designs use different AXI packing, buffering and compute architectures. FINN/RTL write 256 input bytes via 256 AXI words; HLS packs into 64 words. These are whole-system results, not isolated accelerator comparisons.

Batch-run wall time was FINN 554.675 s, HLS 555.524 s, RTL 548.907 s, including 35 JTAG/reprogramming sessions and fixed waits per path. It is not FPGA inference latency or agent development time. The FPGA flow generator and authored-code development durations were not independently measured; do not substitute build or batch-test time. Same-board routed resource and Vivado build-stage measurements for the earlier 220-input design are in the adjacent board-results notes. hls4ml, ScaleHLS and Vitis AI have not completed equivalent full-model board runs.

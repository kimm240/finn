# RF ResNet full-model path snapshot

Generated UTC: 2026-12-11T02:59:10.658068+00:00

Same quantized RF model/weights and Zynq-7 part for FINN/direct HLS/direct RTL/hls4ml/ScaleHLS unless explicitly stated. Vitis AI uses an equivalent Conv2D float model and different quantization. A running process is not a result.

| Path | Highest verified scope | Physical board outputs | Routed system LUT/FF/DSP/BRAM | CPU-AXI median |
|---|---|---|---|---|
| FINN | 220/220 historical board inputs; 2,420 exact scores | fresh 4,400: completed, 4400 inputs / 48400 scores | 18117/6343/1/9.5 | 1.6054 ms on earlier 220 |
| direct HLS | 220/220 historical board inputs; 2,420 exact scores | fresh 4,400: completed, 4400 inputs / 48400 scores | 3733/3958/72/46.5 | 0.8933 ms on earlier 220 |
| direct RTL | 220/220 historical board inputs; 2,420 exact scores | fresh 4,400: running, 2688 inputs / 29568 scores | 8550/930/4/0.0 | 8.1065 ms on earlier 220 |
| hls4ml experimental | compiler-generated static-transpose C simulation 2420/2420 scores; no full-model RTL | no board result | not measured | not measured |
| ScaleHLS experimental | generated native C++ 2,420/2,420 on 220 inputs and 352/352 synthetic scores; HLS C simulation 55/55 | no board result | not measured | not measured |
| Vitis AI 1.3 DPU B512 | equivalent Conv2D model compiled; 2 DPU partitions plus CPU pool/output; max-range host fake quant 1,177/4,400 labels | no DPU execution | no valid DPU synth | not measured |

Processes: hls4ml RF with original transpose HLS running; manually specialized static-transpose RF HLS running; ScaleHLS RF HLS running. The compiler-generated static version is queued separately. HLS C simulation is not RTL cosimulation or physical inference.

FINN and direct HLS have completed 4,400 physical inputs; their 48,400 output integers were directly compared equal. Full QONNX reference also matched the same 48,400 scores. Direct RTL is shown at its current run state, not assumed complete. FP32 model accuracy on this set is 1,304/4,400; matching integer board designs score 1,260/4,400.

Resource values are whole routed systems including AXI infrastructure and non-identical buffering. CPU/AXI time excludes JTAG/preprocessing/postprocessing; caches/MMU disabled; configured CPU 650MHz and FPGA 25MHz and PMU not independently calibrated. Vitis AI quantizer is host simulation and uses a different quantization; no DPU timing/resource claims. The 4,400 RadioML inputs are outside the original train/validation selection but from the same corpus.

Agent development times were not independently recorded. Build/queue/simulation times are not a substitute. See same_board_three_path_system_summary_20261211.json, finn_hls_board_fresh4400_comparison_20261211.json, finn_board_vai_host_same4400_20261211.json, and each path directory for supporting evidence.

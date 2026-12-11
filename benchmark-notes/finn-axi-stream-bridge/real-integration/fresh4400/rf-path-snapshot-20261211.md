# RF ResNet full-model path snapshot

Generated UTC: 2026-12-11T04:46:56.058428+00:00

Same quantized RF model/weights and Zynq-7 part for FINN/direct HLS/direct RTL/hls4ml/ScaleHLS unless explicitly stated. Vitis AI uses an equivalent Conv2D float model and different quantization. A running process is not a result.

| Path | Highest verified scope | Physical board outputs | Routed system LUT/FF/DSP/BRAM | CPU-AXI median |
|---|---|---|---|---|
| FINN | 4,400 inputs; 48,400 scores matched across all three boards and QONNX | fresh 4,400: completed, 4400 inputs / 48400 scores | 18117/6343/1/9.5 | 1.6054 ms on earlier 220 |
| direct HLS | 4,400 inputs; 48,400 scores matched across all three boards and QONNX | fresh 4,400: completed, 4400 inputs / 48400 scores | 3733/3958/72/46.5 | 0.8933 ms on earlier 220 |
| direct RTL | 4,400 inputs; 48,400 scores matched across all three boards and QONNX | fresh 4,400: completed, 4400 inputs / 48400 scores | 8550/930/4/0.0 | 8.1065 ms on earlier 220 |
| Zynq Cortex-A9 bare-metal CPU | 48,400/48,400 scores match each FPGA implementation on 4,400 inputs | same board CPU, no FPGA inference | N/A | 20.6854 ms model only, nominal 650 MHz |
| x86 CPU native integer | 48400/48400 scores match FINN board; 4,400 identical inputs | N/A | N/A | 0.1850 ms kernel call, different x86 CPU and timing scope |
| hls4ml experimental | narrowed-accumulator static-transpose C simulation 48,400/48,400 scores match each of three physical board outputs on 4,400 inputs; no full-model RTL | no hls4ml board result | not measured | not measured |
| ScaleHLS experimental | generated native C++ 2,420/2,420 on 220 inputs and 352/352 synthetic scores; HLS C simulation 55/55 | no board result | not measured | not measured |
| Vitis AI 1.3 DPU B512 | equivalent Conv2D model compiled; 2 DPU partitions plus CPU pool/output; max-range host fake quant 1,177/4,400 labels | no DPU execution | no valid DPU synth | not measured |

Processes: hls4ml RF with original transpose HLS running; manually specialized static-transpose RF HLS paused; ScaleHLS RF HLS running. The compiler-generated static and INT8-input versions are queued separately. Process checks are a point-in-time observation; inspect timing records and tool reports for completion. HLS C simulation is not RTL cosimulation or physical inference.

All three physical designs completed 4,400 inputs and their 48,400 scores were directly compared equal; full QONNX reference also matched. FP32 accuracy is 1,304/4,400; matching integer boards score 1,260/4,400.

The Cortex-A9 CPU number is a 4,400-frame bare-metal measurement with caches/MMU disabled; it excludes copies while FPGA rows include AXI. Clock and PMU calibration are unverified.

The x86 CPU run uses one pinned thread on a loaded host, includes ctypes call overhead, and excludes transfers and preprocessing. It is not the Zynq ARM CPU and is not an apples-to-apples CPU/FPGA speedup.

Resource values are whole routed systems including AXI infrastructure and non-identical buffering. CPU/AXI time excludes JTAG/preprocessing/postprocessing; caches/MMU disabled; configured CPU 650MHz and FPGA 25MHz and PMU not independently calibrated. Vitis AI quantizer is host simulation and uses a different quantization; no DPU timing/resource claims. The 4,400 RadioML inputs are outside the original train/validation selection but from the same corpus.

The original hls4ml RF compiler reports 14,430.8 seconds elapsed for its optimization/transform stage; this is not total synthesis time and includes resource contention and pauses. The guard pause counter is unreliable after manual recovery; consult timing/memory_recovery_summary_20261211.md for interventions.
Agent development times were not independently recorded. Build/queue/simulation times are not a substitute. See same_board_three_path_system_summary_20261211.json, finn_hls_board_fresh4400_comparison_20261211.json, finn_board_vai_host_same4400_20261211.json, and each path directory for supporting evidence.

# Benchmark comparison update

## 2026-12-11 update: matched RF ResNet on Arty Z7-20

The same quantized model and weights were tested on the physical Zynq-7020
board for three FPGA paths and the Cortex-A9 CPU. The three FPGA paths and
the full QONNX reference produced the same 48,400 integer scores for 4,400
RadioML2016a frames; the Cortex-A9 produced the same scores. The frames are
outside the earlier selected training/validation subset but from the same
dataset. The integer implementations classified 1,260/4,400 correctly;
the FP32 CPU reference classified 1,304/4,400. These results do not measure
unrelated datasets or prove statistical generalization.

| Path | Verified execution | Whole routed system LUT / FF / DSP / BRAM tiles | ARM timing scope |
|---|---|---|---|
| FINN | physical FPGA, 4,400 frames and 48,400 scores | 18,117 / 6,343 / 1 / 9.5 | 1.6054 ms median AXI/poll/read, earlier 220-frame run |
| Direct Vitis HLS | physical FPGA, 4,400 frames and 48,400 scores | 3,733 / 3,958 / 72 / 46.5 | 0.8933 ms median AXI/poll/read, earlier 220-frame run |
| Direct RTL | physical FPGA, 4,400 frames and 48,400 scores | 8,550 / 930 / 4 / 0 | 8.1065 ms median AXI/poll/read, earlier 220-frame run |
| Zynq Cortex-A9 CPU | same board CPU, 4,400 frames and 48,400 scores | N/A | 20.6854 ms median model only, 4,400 frames |
| hls4ml experimental | host HLS C simulation, 48,400 scores match all three board files | not measured | not measured |
| ScaleHLS experimental | native generated code 2,420 scores on 220 inputs; HLS C simulation 55 scores | not measured | not measured |
| Vitis AI 1.3 DPU B512 | equivalent Conv2D model compiled with CPU partitions and different quantization; no DPU execution | not measured | not measured |

FPGA times include CPU AXI input/output and polling; the CPU model-only time
excludes input copies. They are separate runs with different boundaries and
must not be treated as a controlled speedup. The nominal CPU clock is
650 MHz and FPGA clock 25 MHz; CPU PMU and frequency are not independently
calibrated. Bare-metal caches and MMU were disabled for this full 4,400-frame
CPU measurement. FPGA resources are complete routed systems, but buffering
and interfaces differ. Independent agent development time was not measured.

For current detailed status, including active processes and timing caveats,
see [RF full-model snapshot](https://github.com/kimm240/finn/blob/bench/finn-axi-stream-bridge/benchmark-notes/finn-axi-stream-bridge/real-integration/fresh4400/rf-path-snapshot-20261211.md) and
[board/CPU experiment](https://github.com/kimm240/finn/blob/bench/finn-axi-stream-bridge/benchmark-notes/finn-axi-stream-bridge/real-integration/fresh4400/arm-cpu/final-4400-results.md).

## 2026-12-11 update: YOLOv5n conversion

The same YOLOv5n weights were evaluated on 96 COCO128 training-subset images;
baseline FP32 CPU mAP50 0.5587 and mAP50-95 0.3620. This is not held-out
accuracy. The extracted ONNX raw heads matched original intermediate outputs
bitwise on one real image (2,142,000 values); CPU decode/NMS is excluded from
the raw-head graph. hls4ml parser fixes were tested separately. An earlier
QONNX channels-last graph could not execute due to an incorrect fork rewrite;
the fixed full raw-head QONNX graph matched 2,142,000 output values within
rtol=atol=1e-4 on one real image, with maximum absolute error 1.62125e-5.
hls4ml parsed 377 layer configurations, built a 356-layer HLS graph and
wrote HLS C++ source. The auto-inferred precision variant compiled on the
host in 78.695 s; a separate maximum fixed<32,16> variant compiled in 15.062 s.
With an experimental padded MaxPool fix, cap32 HLS C simulation on one image
completed, but all three heads failed comparison to FP32: maximum absolute
errors 5.3844, 5.5053 and 8.5859. A wider max fixed<48,24> variant on the
same image reduced maximum errors to 0.50888, 0.43022 and 0.52102, still
failing rtol=atol=1e-3. A further max fixed<64,32> variant reduced maximum
errors to 0.25796, 0.26724 and 0.28176, still failing that tolerance. With
sigmoid tables increased from 1,024 to 8,192 entries and precision widened,
the same max fixed<64,32> test produced maximum errors 0.03399, 0.03291
and 0.03893. On that one image, CPU decode/NMS produced one same-class
matched detection in each result (box IoU 0.99974); no dataset accuracy is
implied. A same-96-image comparison is running. A cap32 ZCU104 synthesis
attempt waits for memory; FPGA synthesis results, resources and latency
are not yet shown.
[Detailed verification](https://github.com/kimm240/hls4ml/blob/bench/yolo-verified-graph-pipeline/benchmark-notes/yolo-verified-graph-pipeline/forkfixed-summary-20261211.md).



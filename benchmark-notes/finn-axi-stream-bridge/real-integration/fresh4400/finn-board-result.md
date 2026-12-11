# Completed 4,400-frame physical FINN RF run

On 2026-12-11 the Arty Z7-20 FINN RF ResNet run completed all 35 JTAG batches: **4,400/4,400 frames, 48,400/48,400 integer scores match** the native quantized reference. This reference was independently checked against QONNX for 220 earlier frames and 12 selected frames from this set; QONNX was not run on all 4,400. The 4,400 inputs were excluded from the original 100 train/validation positions per stratum, but are drawn from the same RadioML2016.10a corpus.

Against the 11-class labels, actual FINN board outputs were correct on 1,260/4,400 (28.64%); original FP32 CPU predictions were correct on 1,304/4,400 (29.64%). The predicted class agreed on 3,686/4,400 (83.77%). The low accuracies apply to this specific small trained model and signal/SNR mix and do not characterize FINN generally. The dataset split, preprocessing and quantization are detailed in the adjacent README and reference scripts; FINN and FP32 use different numerical precision. Per-SNR counts are in `finn-board-metrics.json`.

The FPGA wrapper cycle count was 36,129 for every frame (nominal 1.44516 ms at configured 25 MHz), excluding CPU input/output and preprocessing. The CPU PMU median input / start-and-poll / output phases were 99,873 / 939,852 / 3,789 cycles, respectively. CPU 650 MHz / FPGA 25 MHz and the PMU were not independently calibrated, caches and MMU were disabled. The 554.725 s board-command wall time includes repeated FPGA programming, JTAG transfer, and fixed ten-second waits; it is neither inference latency nor agent development time.

The direct HLS run began after FINN success; the direct RTL run is queued behind HLS. No 4,400-frame HLS or RTL completion is claimed until each run is verified.

**Later update:** QONNX was subsequently run on all 4,400 fresh inputs and matched all 48,400 native-reference scores; see `qonnx-all4400-result.md`. The earlier statement that only 12 fresh inputs had been directly checked describes the state at the time of the board result.

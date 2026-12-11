# 4,400-sample physical FINN RF run

On 2026-12-11 the existing Arty Z7-20 / xc7z020 FINN RF ResNet design was confirmed visible through JTAG and a physical-board run was started. It uses 4,400 new RadioML2016.10a input frames, 20 per modulation/SNR stratum, selected outside the 100 samples per stratum used by the original training and validation code. The selected row hashes were checked against the original 22,000 rows and had zero exact overlaps. This is a new split of the same corpus, not an independently acquired dataset.

At 02:36 UTC the first 768 inputs had completed and 8,448/8,448 integer scores matched the native integer reference. **The full run was still in progress**. The reference C++ model had previously matched QONNX for 220 other inputs; on this new set we also directly checked 12 spread-out inputs (132/132 outputs match). That is not equivalent to independently executing QONNX on all 4,400.

The FPGA receives 128-sample batches through the existing bare-metal AXI bridge. Each batch records a separate JTAG command wall time (including a fixed 10-second watchdog wait), checks all 11 outputs per input, and stops on any error or mismatch. A separate watcher waits for successful completion before computing hardware prediction agreement, accuracy by SNR, and cycle statistics. No 4,400-sample board accuracy or timing result is claimed until its result file reports completion and is inspected. FPGA is configured at 25 MHz, CPU at 650 MHz; the clock/PMU are not independently calibrated, CPU caches/MMU are disabled, and preprocessing/JTAG are excluded from the per-sample counters.

The benchmark scripts assume the existing workspace, reference model, fixed bitstream, ARM binary and data; they do not republish the dataset. The FPGA bitstream SHA-256 at run start is `9a250b5788a761f636cd5f71fe4bc20da2ffac289c117ac61a223561d05bd939`. Elapsed batch process time is not agent development time or FPGA inference latency.

**Later update:** all 4,400 FINN frames completed and all 48,400 integer outputs matched the native reference. See `finn-board-result.md` for board accuracy, QONNX coverage and timing scope. Direct HLS then started; direct RTL remains conditional.

**Later update:** the direct RTL board run also completed all 4,400 frames. All three physical designs' 48,400 integer outputs were directly compared equal; see `all-three-board-results.md`. Earlier pending statements describe the state at their observation time.

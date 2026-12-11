# ARM / AXI / FPGA phase timing on the same RF workload

All three paths ran the same 220 integer RF ResNet inputs on Arty Z7-20. Input file SHA-256 hashes were checked across the two batches and all three implementations, and all 2,420 output integers matched their reference per path. Medians below use the ARM PMU and convert at its configured 650 MHz; they are not independently clock-calibrated.

| Phase, median per input | FINN | Direct HLS | Direct RTL |
|---|---:|---:|---:|
| CPU input packing + AXI writes | 0.153651 ms | 0.048743 ms | 0.153655 ms |
| Start + poll + accelerator execution | 1.445926 ms | 0.838694 ms | 7.947042 ms |
| Output register reads | 0.005829 ms | 0.005820 ms | 0.005829 ms |
| Median of per-input totals | 1.605406 ms | 0.893257 ms | 8.106526 ms |

These are not matched interface designs. FINN and RTL write one byte per AXI word (256 writes); HLS packs four bytes per word (64 writes), and its input time includes packing. The FINN/RTL output phase also reads a hardware cycle counter; HLS lacks that counter. The start/poll phase includes software polling overhead, not pure FPGA cycles. Individual phase medians need not sum exactly to the median per-input total.

Measurements exclude JTAG programming, loading data to CPU memory, quantization, preprocessing and postprocessing. Caches and MMU were disabled; clock and PMU calibration were not independently checked. The experiments occurred in separate sessions and do not isolate interface differences from IP architecture, routing, or CPU-side behavior. Results do not represent a typical Linux/DMA system or general model speed. Recompute with `analyze-board-phases.py`; its 0.042 s invocation is analysis time, not model development time.

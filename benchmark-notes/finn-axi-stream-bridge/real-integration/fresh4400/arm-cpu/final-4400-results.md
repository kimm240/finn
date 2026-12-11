# Cortex-A9 and FPGA RF comparison: all 4,400 frames

The same quantized RF ResNet was evaluated on the Arty Z7 Cortex-A9 and
three FPGA implementations on 4,400 RadioML2016a frames. ARM outputs matched
all 48,400 individual scores from each of the FINN, direct HLS and direct
RTL physical board runs. These frames are outside the original selected
train/validation rows but are drawn from the same corpus.

| Implementation | Median ARM PMU cycles | Nominal median at 650 MHz |
|---|---:|---:|
| Cortex-A9 CPU model inference | 13,445,505 | 20.6854 ms |
| FINN FPGA incl. AXI/poll | 1,043,514 | 1.6054 ms |
| Direct HLS FPGA incl. AXI/poll | 580,617 | 0.8933 ms |
| Direct RTL FPGA incl. AXI/poll | 5,269,242 | 8.1065 ms |

The ARM inference measurement excludes copying its input/output; FPGA
measurements include AXI writes, accelerator polling and reads. Both exclude
JTAG, input quantization, preprocessing and postprocessing. Bare-metal ARM
runs with caches and MMU disabled and OCM for input, code, weights and stack.
This is not an optimized Linux CPU baseline. The 650 MHz clock and PMU have
not been independently calibrated, and FPGA implementations and interfaces
differ. These numbers therefore do not establish a general speedup.

The CPU 95th percentile was 13,449,945 cycles; min/max were
13,439,793/13,455,441 cycles. Total ARM batch-run wall time was 1,083.58 s;
this includes JTAG and a fixed 10-second watchdog per batch and is not
inference latency or development time. The 4,400-frame comparison uses
[summarize_comparison.py](summarize_comparison.py), and retains the
limitations and local prerequisites in the [README](README.md).

# Same-board Cortex-A9 RF baseline

This folder contains the bare-metal Cortex-A9 runner and batch driver used
for the same quantized RF ResNet and Arty Z7 board as the FINN experiment.
It is an experiment harness, not an upstream FINN change.

The first 16-frame run (using the earlier 16-frame OCM layout) matched
176/176 FINN output scores. Its median was 13,445,013 ARM PMU cycles,
or 20.6846 ms at a configured 650 MHz. For those same 16 frames, the
FINN CPU/AXI/poll median was 1.6054 ms, direct HLS 0.8933 ms and
direct RTL 8.1065 ms. The CPU number excludes its input/output copies;
the FPGA numbers include AXI transactions and polling. Neither clock nor
PMU is independently calibrated. All measurements use bare-metal ARM with
MMU, instruction and data caches disabled, and OCM for program, weights,
stack and I/O; they do not represent optimized Linux inference.

The files here implement the subsequent up-to-64-frame version. The
4,400-frame run was still in progress when this note was written; do not
interpret the 16-frame result as its final result. The driver aborts on a
mismatch and compares 11 integer scores per input with saved FINN physical
board outputs. It saves per-batch data and separate XSDB wall times.

## Prerequisites and build

The scripts reference the existing remote experiment root
`/home/user/ai-toolchain-benchmark-20261208/rf`, Vitis 2024.2,
the FINN bitstream and PS initialization Tcl, the original saved 4,400
board input/output binaries, and the previously generated local
`scalehls_integer8_full_probe_20261210/weights.h`. The integer model source
`rf_integer8.cpp` is included here. Those model and board artifacts are not included in this
folder; this record is not a standalone reproduction package.

From the matching experiment directory, compile:

```sh
/tools/Xilinx/Vitis/2024.2/gnu/aarch32/lin/gcc-arm-none-eabi/bin/arm-none-eabi-g++ \
  -O2 -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -ffreestanding \
  -fno-exceptions -fno-rtti -nostdlib -T runner.ld start.S runner.cpp \
  -I../scalehls_integer8_full_probe_20261210 rf_integer8.cpp -lgcc -o runner.elf
bash run_all.sh
```

The run reconfigures and resets the connected board for each batch.
Do not run it simultaneously with other board users. The driver is a
single fresh run and expects its output paths not to exist.

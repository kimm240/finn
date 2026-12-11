# RF Cortex-A9 instruction cache experiment

The same physical board and first 64 RF frames were run with the
[phased CPU runner](runner.cpp), changing startup to enable instruction cache.
All 704 output scores matched the earlier cache-disabled CPU run and, through
that run, the FPGA outputs.

| CPU configuration | Median total PMU cycles | Nominal total at 650 MHz |
|---|---:|---:|
| Instruction and data cache disabled | 13,599,406.5 | 20.9222 ms |
| Instruction cache enabled, data cache disabled | 11,159,626 | 17.1687 ms |

The board's recorded SCTLR was 0x08c51078 for the second run: instruction
cache enabled, data cache and MMU disabled. Each total includes input copying,
model inference and output copying. JTAG, preprocessing and postprocessing
are excluded. The two runs used separate binaries and did not invalidate
instruction cache per frame, so program layout and warm-up are confounders.
The clock and PMU remain uncalibrated; this is not an optimized Linux CPU
baseline or an isolated cache-effect measurement.

The [startup code](icache_start.S) enables instruction cache; other sources
and local-artifact prerequisites are described in [results.md](results.md).

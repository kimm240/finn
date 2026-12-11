# Queued same-DDR ARM cache control

The initial instruction-cache-only ARM binary placed code and stack in OCM; the subsequent both-cache/MMU binary placed code and stack in DDR. Their interim timings therefore do not isolate caching or explain why the DDR run was slower.

This queued control compiles the same RF source and runner as the both-cache experiment with the same Cortex-A9 `-O2` options, linker script and DDR stack but without `ENABLE_CPU_CACHE`. Readelf confirmed `.text` begins at `0x00100028` in both binaries. It waits until the both-cache 4,400-frame board run completes and validates all outputs, then runs the same input sequence with caches and MMU disabled, checks the control register and every score, and records input copy, model and output copy timing. The prior job and this job are serialized on JTAG. The control board run has started. For the first 1,024 inputs, all 11,264 scores matched each of the cached DDR ARM, OCM ARM and three FPGA outputs; the complete 4,400-frame result remains pending.

The additional `queue_final_comparison.py` will check exact inputs and scores against the cached DDR ARM, OCM ARM, FINN, direct HLS and direct RTL runs after completion. This comparison changes the cache and MMU settings together, and code layout differs slightly; it does not isolate data cache alone. Both runs remain bare-metal, with OCM I/O, and the nominal 650 MHz and PMU are not independently calibrated. Neither is a general Linux CPU benchmark. FPGA AXI polling and CPU OCM copy have different boundaries.

Reproduction requires the original workspace, saved inputs/reference, AMD XSDB and bitstream, and `rf/zynq7_rf_axi_rtl_20261210/cpu_cached` sources. The compile command used its existing `runner_cpu.ld`, `start_cache.S`, `cache_mmu.S`, `cache_mmu.cpp`, `runner_cpu.cpp` and `rf_integer8.cpp` with `arm-none-eabi-g++ -Wall -Wextra -Werror -O2 -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -fno-exceptions -fno-rtti -nostdlib`, omitting the cache define. Compile wrapper wall time was 0.403 s on a loaded host; this is not inference or agent development time. No PR was sent.


## Interim DDR comparison

On the same first 1,024 inputs, the DDR cache/MMU-off run measured a 69.586 ms median for input-copy + model + output-copy, versus 63.816 ms for the DDR cache/MMU-on run. The earlier OCM I-cache run measured 17.169 ms with the same phase boundary, but changes memory placement and configuration. These are separate bare-metal runs with nominal uncalibrated 650 MHz/PMU; the DDR comparison changes caches and MMU together, so it does not isolate data cache. The queued DDR MMU+I-cache-on/D-cache-off run is intended to narrow that question. See `cross_path_partial_1024.json`; the complete results are pending.

# Queued RF Cortex-A9 instruction/data-cache run

A previously built bare-metal Cortex-A9 executable enables instruction cache, data cache and MMU, keeps JTAG-visible input/output buffers strongly ordered in OCM, and uses cacheable DDR for code and stack. Its source and weights match the same integer RF implementation used for the existing CPU baseline. A prior five-frame check of this exact DDR-stack executable matched 55/55 scores. This is not a 4,400-frame validation.

`queue_after_icache.py` waits for the current 4,400-frame instruction-cache-only board job to finish and match all 48,400 scores, then starts `run_all.py`. This serializes board resets and avoids competing JTAG jobs. The new run uses the same saved FINN inputs and scores, checks cache/MMU control registers and every result, records input copy/model/output copy phase counters and a separate elapsed board-job timer, and stops on the first error. The full 4,400-frame run completed: all 48,400 scores matched each previous CPU and FPGA path. Median input-copy + model + output-copy time was 63.815762 ms at nominal 650 MHz; see `comparison_final.json`.

The experiment still uses bare metal, noncacheable JTAG buffers, a 128-frame warm-up interval and a nominal uncalibrated 650 MHz/PMU; it is not an optimized Linux inference baseline. CPU direct memory copies differ from FPGA AXI copy/poll/read, and separate runs are affected by different data placement and cache warm-up. FPGA synthesis is not part of the CPU run.

Scripts rely on the original remote workspace, board bitstream, XSDB, prebuilt ELF, prior data and outputs, none of which are bundled in this note. The source runner path is `rf/zynq7_rf_axi_rtl_20261210/cpu_cached`; the results path is `rf/arm_cpu_dcache_fresh4400_20261211`. Both queue and run state should be checked before drawing conclusions. No PR was sent.


`queue_final_comparison.py` separately waits for the data-cache job to finish, verifies the exact input bytes and 48,400 scores against the previous CPU and all three FPGA runs, then records phase and total timing statistics. It completed successfully; see `comparison_final.json`.


## Interim observation

For the first 1,024 frames, the both-cache/MMU ARM run measured a median 63.816 ms for input copy + model + output copy, versus 17.169 ms for the I-cache-only run over those frames. The former places code/stack in cacheable DDR with OCM I/O; the latter uses an OCM-linked program and stack, so this result does not isolate the effect of data cache. Both use the nominal, uncalibrated 650 MHz/PMU. A previous five-frame profiling run recorded cache access event count 2,375,093 with two zero event counts; event configuration and interpretation have not been independently validated, so those figures do not establish a cache-miss diagnosis. See `cross_path_partial_1024.json`; no controlled speedup or root cause is claimed.


The independent DDR cache/MMU-disabled control began after this run and matched its first 128 inputs; its complete result is pending. A further queued DDR MMU/I-cache-on, D-cache-off run will help isolate D-cache enablement from the MMU setting. No cause for the timing difference has yet been established.

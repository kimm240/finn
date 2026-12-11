# Queued RF Cortex-A9 instruction/data-cache run

A previously built bare-metal Cortex-A9 executable enables instruction cache, data cache and MMU, keeps JTAG-visible input/output buffers strongly ordered in OCM, and uses cacheable DDR for code and stack. Its source and weights match the same integer RF implementation used for the existing CPU baseline. A prior five-frame check of this exact DDR-stack executable matched 55/55 scores. This is not a 4,400-frame validation.

`queue_after_icache.py` waits for the current 4,400-frame instruction-cache-only board job to finish and match all 48,400 scores, then starts `run_all.py`. This serializes board resets and avoids competing JTAG jobs. The new run uses the same saved FINN inputs and scores, checks cache/MMU control registers and every result, records input copy/model/output copy phase counters and a separate elapsed board-job timer, and stops on the first error. At creation it was waiting; no new full-run timing or correctness result is claimed.

The experiment still uses bare metal, noncacheable JTAG buffers, a 128-frame warm-up interval and a nominal uncalibrated 650 MHz/PMU; it is not an optimized Linux inference baseline. CPU direct memory copies differ from FPGA AXI copy/poll/read, and separate runs are affected by different data placement and cache warm-up. FPGA synthesis is not part of the CPU run.

Scripts rely on the original remote workspace, board bitstream, XSDB, prebuilt ELF, prior data and outputs, none of which are bundled in this note. The source runner path is `rf/zynq7_rf_axi_rtl_20261210/cpu_cached`; the results path is `rf/arm_cpu_dcache_fresh4400_20261211`. Both queue and run state should be checked before drawing conclusions. No PR was sent.


`queue_final_comparison.py` separately waits for the data-cache job to finish, verifies the exact input bytes and 48,400 scores against the previous CPU and all three FPGA runs, then records phase and total timing statistics. It remains waiting; the comparison has not run yet.

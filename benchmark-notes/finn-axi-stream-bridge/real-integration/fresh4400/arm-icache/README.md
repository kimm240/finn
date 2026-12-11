# ARM instruction-cache run on the same RF frames

This physical-board job extends the prior 64-frame instruction-cache test to the same 4,400 RF input frames used by the FINN, direct HLS, RTL and previous ARM runs. It reuses the verified ARM executable, records three cycle-counter phases (input copy, model computation, output copy), and checks every score against saved FINN board outputs. An interim snapshot of the first 640 frames matched all 7,040 scores, with median input-copy + model + output-copy time 17.169 ms at the nominal 650 MHz; the complete run remains in progress. No 4,400-frame latency result is claimed yet.

This is bare-metal Cortex-A9 with the instruction cache enabled, data cache and MMU disabled. The program and device are reset between 64-frame batches, so instruction-cache warm-up occurs per batch. The configured 650 MHz and PMU are not independently calibrated. CPU direct OCM input/output copies do not have the same boundary as CPU-to-FPGA AXI writes, polling and reads. JTAG, preprocessing and postprocessing are excluded. This is not an optimized Linux CPU baseline or a controlled speedup.

`run_all.py` assumes the original remote workspace, prior FINN input/output files, the previously generated ARM ELF, board initialization scripts, bitstream and AMD XSDB; none of those binaries or datasets are bundled here. It runs the existing board reset and bitstream load sequence per batch and saves timing and control-register checks. On the original host see `rf/arm_cpu_icache_fresh4400_20261211/result.json` and the per-batch logs. No PR was sent.


`queue_final_comparison.py` waits for all 4,400 cases, then checks all inputs and 48,400 scores against the previously recorded CPU/FINN/direct-HLS/direct-RTL board runs and computes separate phase and total timing summaries. At the interim snapshot it was waiting; no final result is claimed.

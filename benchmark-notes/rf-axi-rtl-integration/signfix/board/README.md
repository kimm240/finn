# Corrected RF model: actual Zynq-7000 board results

The signed-input RTL candidate ran on the connected xc7z020 using Cortex-A9 -> AXI-Lite -> FPGA -> Cortex-A9. For the same 220 RF inputs and same quantized model/weights, both CPU-only and CPU/FPGA runs matched all 2,420 integer reference logits. The FPGA run was split into 128 and 92 samples. This is correctness on these inputs, not dataset-level accuracy or proof on all inputs; these RadioML inputs were examined during earlier training.

| Median | CPU only | CPU/AXI/FPGA/CPU |
|---|---:|---:|
| CPU-observed input + compute + output cycles | 33,712,986 | 5,269,242 |
| Nominal time at configured 650 MHz | 51.866 ms | 8.107 ms |
| FPGA wrapper compute cycles | — | 198,658 at configured 25 MHz (~7.946 ms) |

The ratio of these CPU-observed median times is about 6.40 for this setup. The CPU-only reference uses a hand-written integer C++ kernel and both CPU and FPGA runs report MMU, I-cache and D-cache disabled. This is not a representative optimized CPU baseline or a general FPGA speedup. CPU/FPGA times include the CPU's per-sample input writes, start/poll and output reads. Both exclude JTAG, reset, programming, external preprocessing/postprocessing, and input creation. The 650 MHz/25 MHz values are configured clocks, not independently measured, and PMU counts are not independently calibrated. Batch JTAG command wall times 15.392 s and 15.518 s include a fixed ten-second watchdog wait and are not inference timings.

Whole-system routed resources: 8,550 LUTs, 930 FFs, 4 DSPs, 0 BRAM tiles on xc7z020clg400-1; WNS +14.639 ns, WHS +0.049 ns, user constraints reported met. Synthesis wall 277.574 s, implementation through bitstream 120.051 s, complete guarded invocation 428.115 s. This excludes earlier candidate development and queueing. First uncorrected hardware attempt failed all 1,408 checked outputs and remains recorded on the earlier branch.

RTL SHA-256 b4b1c9439eff6bf5bb0e4074dc3a445b1c49da43956aaabe02833b5aa8d8934e; ARM runner ELF SHA-256 c55f3dd83e28f3a44e7d89f782d322fea198fde111439f003eec77f315230136; bitstream SHA-256 7f0fd86731523cb9f90d96c987b467266a2d50f626eba8d7f39ffced4b2f4acc; fixture SHA-256 d6ddc5db5e1b5739e19957d3bfc42b36bea0ab7c31946ef11c2965f064fd67d2. Full source, raw outputs, check reports, timing records, timing/resource reports are included here or in the parent branch. Bitstream, XSA and fixtures remain on the remote experiment workspace. No claim is made about other FPGA routes or full-model comparisons on other targets.

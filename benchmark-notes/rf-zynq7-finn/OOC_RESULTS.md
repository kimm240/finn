# Full RF FINN build for Zynq-7020, 25 MHz

The full quantized RF integer model was built using FINN and Vivado/Vitis 2024.2 for xc7z020clg400-1, target clock 40 ns. This is the existing model and folding configuration, not a fresh-agent development-time measurement. The model SHA-256 is `8d9c1aa6f6d3dade25a76ca7abbf44bdcb69a47b8efd660345e71ce2935e0865`.

The requested stitched-IP and out-of-context (OOC) synthesis output completed successfully. The OOC result reports LUT 17,541, FF 5,739, DSP 1, RAMB36 5, RAMB18 9, SRL 188 and LUTRAM 132, and WNS +23.091 ns under the 40 ns OOC constraint. The device has 53,200 LUTs, so the reported LUT count is approximately 33.0% of capacity. This IP-only result excludes the CPU, AXI bridge, interconnect, full-system timing and board execution. It is not directly comparable to whole-system utilization.

The guarded build measured 3,963.35 seconds elapsed, including 984.08 seconds paused for memory. Phase accounting inside FINN reported 480.07 seconds building hardware and 3,474.56 seconds generating outputs; these are tool phase durations, not agent development time. The builder's separate network estimate is 139,353 critical-path cycles and 5.574 ms at 25 MHz; it is a compiler estimate, not a cycle-accurate or board measurement.

Evidence on the host: `rf/finn_zynq25_20261210/{build.log,guarded_build_status.json}` and `rf/finn/output_integer8_zynq25_20261210/report/{ooc_synth_and_timing.json,estimate_network_performance.json}`. Hardware integration, complete system routing and board execution remain pending.

## Stitched-IP RTL simulation, 2026-12-11

The exact Zynq stitched IP was executed with FINN XSI against three of the same 220 reference input vectors. All 33 output integers matched; each separately reset inference reported 36,131 cycles, approximately 1.44524 ms at 25 MHz. This is a simulated stream-interface duration, without CPU preprocessing, AXI bridge transfer or board measurements, and three cases do not establish model-wide correctness.

The first attempt spent 30.080 s compiling before failing to load the Vivado simulation library. A retry reused that compiled simulation with the library path fixed but hit the default 10,000-cycle liveness watchdog after 3.559 s. A second retry set the liveness threshold to 200,000 cycles and completed in 12.082 s, excluding the first compilation. Tool wall time is not FPGA inference latency. The original FINN critical-path estimate (139,353 cycles) remains recorded above, and differs from this observed XSI stream simulation. Evidence: `timing/finn_zynq25_rtl_verify3{,_retry,_retry2}.{json,log}` on the original host. No agent development time was recorded.

# RF benchmark measurement boundaries

The small two-block RF ResNet benchmark targets ZCU104 (xczu7ev-ffvc1156-2-e), with a 10 ns target. FINN RTL simulation matched three test cases and reported 36,131 cycles. The original floating-point and FINN integer models share a model and weights but differ in numerical representation.

The reported FINN post-route utilization is out-of-context: 17,839 LUT, 5,752 FF, 1 DSP, 5 BRAM tiles and 1 URAM, with WNS +4.499 ns. These results exclude processor, interconnect, transfer, and full system costs. Different flow interfaces and transaction boundaries prevent treating the numbers as an end-to-end comparison. Device execution and real DPU latency have not been established by these measurements.

Dataset evaluation used 220 stratified RadioML2016.10a signals; it is exploratory, not an untouched final test. See the experiment workspace for detailed artifacts and paired results.

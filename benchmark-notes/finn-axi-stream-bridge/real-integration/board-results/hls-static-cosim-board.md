# Direct HLS RF model: static estimate, RTL simulation, and board

The direct HLS implementation and FINN accelerator use the same quantized RF ResNet and Zynq-7 target, but different architectures and interfaces. The HLS project IP was integrated into the board design.

| Measurement | Result |
|---|---:|
| Vitis HLS schedule estimate | 20,962 cycles |
| XSim C/RTL cosimulation, five transactions | min 21,425; mean 21,535; max 21,563 cycles |
| Co-simulation correctness | 55/55 integer outputs match QONNX |
| Board end-to-end CPU/AXI/IP/CPU median | 0.8933 ms at configured clocks; 2,420/2,420 outputs match |

The estimate is 573 cycles (2.66%) below the co-simulation mean for these five transactions; this is **not** an estimate of true hardware kernel cycle error. Co-simulation uses an AXI memory model and a different set of inputs. The physical HLS IP has no cycle counter: the board time measures CPU/AXI transfer plus the IP and excludes JTAG, preprocessing and postprocessing. At a nominal 25 MHz, co-simulation's mean corresponds to 0.8614 ms, which is not a direct measurement on the board. Configured clocks/PMU were not independently calibrated, and caches/MMU were disabled. See JSON for exact boundaries.

For context the FINN graph estimate and FINN hardware wrapper counter are documented in the adjacent `static-vs-board-cycles.md`, but their operators, parallelism, and measurement boundaries differ. A near estimate for this particular HLS design and a pessimistic FINN graph estimate do not establish a general accuracy ranking between compilers.

The analysis script validates co-simulation output and board reference counts and checks that the board design references the HLS IP. Its own invocation took 0.031 s; agent development time was not independently measured.

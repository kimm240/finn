# ResNet-50 FINN FIFO graph audit

The original one-image-calibrated FINN stitched partition has 505 nodes, including 261 streaming FIFOs; every recorded FIFO has depth 2. All 16 DuplicateStreams nodes have an ElementwiseAdd as their nearest common downstream node under this script's shortest-node-path heuristic. Recorded branch lengths are operator counts, not cycles.

This inventory identifies residual branches where FIFO occupancy and ready/valid behavior may be worth observing. It cannot establish that a simulation is deadlocked, determine a correct FIFO depth, or predict end-to-end latency. The model differs from other quantization variants. The currently running XSim job was left unchanged; its output had not completed when this audit was made.

Reproduce using `python audit.py` with ONNX installed and the local stitched_model.onnx at the absolute path in the script. The large input ONNX and generated RTL are not included; its SHA-256 is in result.json. Treat the graph analysis as descriptive evidence, not an upstream FINN fix or hardware result.

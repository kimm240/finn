# Three distinct-class public-IQ RTL result

The full FINN VGG10 stitched accelerator targeting xczu7ev-ffvc1156-2-e was simulated on three public I/Q-like inputs selected to produce different QONNX classes. QONNX predicted `[[20], [22], [10]]`; independently loading the stitched RTL verification artifact returned `[[20], [22], [10]]`: **3/3 top-1 values match exactly**. The underlying model emits a top-1 class, not its score vector.

The simulator invocation ran 2026-12-11 02:25:26–02:37:28 UTC: 722.318 s wall time including tool setup and contention; the verifier reported 718.012 s. This is simulation wall time, not FPGA latency or agent development time. No new exact per-frame RTL cycle figure is inferred from its progress log.

The samples are from the public dataset described in `public-iq-investigation.md`; original RadioML lineage, training overlap, semantic label mapping, and the provisional float-to-INT8 preprocessing are not established. This verifies agreement with QONNX for three selected inputs, not real-world accuracy, DPU execution or physical board performance. The 1020-point rows were excluded, not padded.

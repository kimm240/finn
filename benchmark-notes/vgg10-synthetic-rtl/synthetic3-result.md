# Three-frame stitched RTL result

The full FINN VGG10 stitched accelerator targeting xczu7ev-ffvc1156-2-e was simulated on zero, alternating -8/7, and seeded random [-8,7] inputs. The model input is **INT8**; the recorded result file's phrase “INT4 inputs” refers to their limited numerical range and is an incorrect description of interface width.

The QONNX expected top-1 tensor was `[[0], [0], [0]]`; the RTL verification artifact was independently loaded and confirmed identical in shape and value: **3/3 top-1 matches**. Output logits are not exposed, all three expected classes are 0, and these are synthetic inputs. Thus this is not a multi-class or real-data accuracy result. The run started 2026-12-11 02:13:53 UTC and completed at 02:25:23 UTC; timed invocation wall was 689.637 s and verifier-reported wall 685.687 s, under concurrent synthesis load. Neither is agent development time or FPGA inference latency.

Following completion, a separate three-frame RTL run for public I/Q-like samples with expected classes 20, 22 and 10 started at 02:25:26 UTC. Data provenance and input preprocessing remain uncertain, and that second run was still executing at recording time. Consult its eventual result separately.

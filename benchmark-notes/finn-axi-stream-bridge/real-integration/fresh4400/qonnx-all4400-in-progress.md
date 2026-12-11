# Full 4,400-input QONNX verification

After physical FINN matched the native integer proxy on all 4,400 fresh RF frames, a separate host QONNX execution was started to check that proxy on **all** 48,400 integer scores, rather than only the previously checked 12 fresh inputs. The script records progress every 50 frames and stops on the first mismatch. At launch this is an ongoing host-software verification, not another RTL or FPGA run; no full pass is claimed until the final result and live process have been checked.

The analysis runs alongside other builds, with a process-tree memory guard. Its eventual wall time measures the QONNX test command on the loaded host and is neither agent development time nor FPGA inference latency. The model and data must already be present in the original workspace; neither is redistributed here.

**Later update:** the job completed successfully, matching all 48,400 scores. See `qonnx-all4400-result.md`.

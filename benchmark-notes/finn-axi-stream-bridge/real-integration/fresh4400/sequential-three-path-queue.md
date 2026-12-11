# Sequential 4,400-frame physical-board comparison

The FINN 4,400-input RF ResNet board run is followed by two conditional, sequential runs of the **same inputs and integer expected outputs** on the direct HLS and sign-corrected direct RTL designs. The job starts HLS only after the FINN run completes with 48,400 matching outputs; it starts RTL only after HLS likewise completes with 48,400 matches. This avoids reprogramming the shared board during another run. A separate watcher waits for both and then checks per-batch input hashes, all 48,400 output integers across implementations, class accuracy and per-phase timing.

At enqueue time the FINN run had matched 1,792/4,400 frames; HLS and RTL had **not started**, so no result or completion is claimed for them. A failed or interrupted predecessor stops the queue and requires examination; status files do not survive host restarts as live processes. All three designs target the same Arty Z7-20 but have different interfaces and architectures. The direct HLS packs four inputs per AXI word while the other designs use one; CPU caches/MMU are disabled and configured clock and PMU are not independently calibrated.

These records measure test/FPGA process wall time and on-board PMU phases, not the time an agent took to develop each design. Input data is a held-out split from the same RadioML2016.10a corpus, not an independent acquisition. Scripts refer to existing remote workspace paths, bitstreams and data; the dataset itself is not included in this branch.

**Later update:** FINN and direct HLS each completed all 4,400 frames, and their 48,400 board output scores were directly checked equal. The direct RTL run has started and remains separate; see `finn-hls-board-and-vai-host.md` for completed results.

**Later update:** the direct RTL board run also completed all 4,400 frames. All three physical designs' 48,400 integer outputs were directly compared equal; see `all-three-board-results.md`. Earlier pending statements describe the state at their observation time.

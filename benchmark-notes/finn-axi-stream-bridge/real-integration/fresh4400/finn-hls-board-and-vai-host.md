# FINN and direct HLS: paired 4,400-frame physical-board results

On Arty Z7-20, the FINN and direct HLS implementations each completed all 4,400 fresh RadioML2016.10a inputs. Their input binaries were SHA-256 matched for every batch; their actual board output binaries were compared directly and **all 48,400 integer scores were equal**. The shared native reference had also been checked against QONNX over all 4,400 inputs. Both FPGA implementations thus had 1,260/4,400 correct top-1 predictions (28.64%) against labels; FP32 was 1,304/4,400 (29.64%). Board predictions agreed with FP32 on 3,686/4,400 (83.77%).

| Measured segment | FINN | Direct HLS |
|---|---:|---:|
| CPU input / start-and-poll / output median cycles | 99,873 / 939,852 / 3,789 | 31,683 / 545,151 / 3,783 |
| CPU↔FPGA median, nominal 650 MHz CPU | 1.6054 ms | 0.8933 ms |
| FPGA-side counter | 36,129 cycles | not available |

The paths use different architectures and AXI packing. CPU 650 MHz / FPGA 25 MHz and PMU are not independently calibrated; caches and MMU were disabled. The per-frame interval excludes JTAG and pre/postprocessing. The full board batch commands took 554.675 s FINN and 555.524 s HLS including 35 reprogramming/JTAG sessions and fixed 10-second waits; these are not inference latencies or agent development times. The direct RTL 4,400-frame run is still separate and must not be treated as complete.

For additional context, the identical 4,400 source frames and original FP32 weights were evaluated with Vitis AI 1.3's CPU fake quantizer, using equivalent Conv2D graph and distinct quantization: default-calibration with equalization and bias correction disabled scored 908/4,400 (20.64%), and max-range calibration scored 1,177/4,400 (26.75%). These are **host simulations**, not compiled DPU execution; their quantization differs from the FINN/HLS integer model. The max-range option was selected using another exploratory sample; this 4,400 subset did not guide that selection. Original model training/validation examples were excluded, but these frames are from the same source corpus.

SNR breakdown on 2,200 negative-SNR frames: FP32 413, FINN board 403, VAI default host 335, VAI max-range host 353 correct. On 2,200 nonnegative-SNR frames: 891, 857, 573, 824 respectively. See `finn-board-vai-host-by-snr.csv` for all 20 SNRs and `finn-hls-board-comparison.json` for batch hashes and measured phases. These figures are not a general compiler or FPGA speed/accuracy ranking.

**Later update:** the direct RTL board run also completed all 4,400 frames. All three physical designs' 48,400 integer outputs were directly compared equal; see `all-three-board-results.md`. Earlier pending statements describe the state at their observation time.

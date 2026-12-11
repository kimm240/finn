# RF integer reference interval analysis

The [analysis script](rf_reference_interval_bounds.py) reads the local
`scalehls_integer8_full_probe_20261210/weights.h` and calculates conservative
independent-value intervals for the hand-written RF integer reference. For
all signed 8-bit inputs it bounds each product independently, including
zero in each product interval so that padding and intermediate partial sums
are also covered. It relies on the reference implementation's threshold
function returning a value between 0 and 255, plus its stated offset.

| Reference operation | Conservative sum interval | Signed bits |
|---|---:|---:|
| head convolution | -62,263 .. 62,177 | 17 |
| residual block 1 convolution 1 | -148,665 .. 91,800 | 19 |
| residual block 1 convolution 2 | -52,020 .. 104,040 | 18 |
| residual block 2 convolution 1 | -136,680 .. 141,780 | 19 |
| residual block 2 convolution 2 | -111,690 .. 158,100 | 19 |
| dense, including bias | -8,680,456 .. 5,256,824 | 25 |

The hls4ml-generated full RF project currently has 70-bit convolution and
75-bit dense accumulator typedefs for parts of the graph. The discrepancy
is an optimization lead. These bounds concern the separately implemented
integer reference and its local weight file; they do **not** prove the
hls4ml graph has identical intermediate values, rounding, types or constants
for all inputs. No hls4ml precision was changed based on this analysis, and
there is no synthesis, resource or timing improvement claim. The model
weights remain local and the script requires that local file.

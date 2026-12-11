# Spatial ReduceMean conversion for FINN

A W4 ResNet-50 graph contains a spatial ONNX ReduceMean on an NCHW rank-four tensor. FINN's GlobalAccPool inference recognizes GlobalAveragePool, so this graph originally failed during hardware-layer conversion. This branch adds a Streamline pass that replaces only constant axes [2,3] (including equivalent negative axes) with keepdims=1. Dynamic axes and overridable initializers remain untouched.

## Validation

- 14 focused tests pass, including opsets 13 and 18, negative and reversed axes, dynamic/overridable axes, non-spatial axes, other rank, and integration in Streamline. A first integration test incorrectly assumed output names survive Streamline; it was fixed to use the actual graph output.
- On the existing W4 ResNet-50 model, the generated graph matches the earlier manually rewritten graph except for the pool node's name. One input matched the original CPU graph within max absolute error 5.7220458984375e-6, and the top-1 index was identical. The pool was subsequently lowered to one FINN GlobalAccPool operator. The standalone validation run took 19.03 s under shared load; it used the same conversion behavior before an additional protection for overridable initializers was added. The actual model uses a non-overridable initializer.
- Earlier manual-patch testing used three inputs and completed hardware graph conversion; this new validation did not repeat full hardware conversion or run synthesis. One input does not establish numerical equivalence for all inputs or FPGA functionality. The exploratory W4 quantization disagreed with FP32 top-1 on 32/32 earlier unlabeled inputs.

Test on this machine from the benchmark root:

```sh
FINN_ROOT=$PWD/finn-spatial-mean-worktree PYTHONPATH=$PWD/finn-spatial-mean-worktree/src:$PWD/finn/deps/brevitas/src:$PWD/resnet50_comparison/finn/realcal_im2col_hw_20261211/extra ./hls4ml-isolated-py312/bin/python -m pytest -q finn-spatial-mean-worktree/tests/streamline/test_spatial_mean_to_global_pool.py
```

CPU test data, scripts and timing: `resnet50_comparison/finn/spatial_mean_general_pass_20261211/` on the benchmark PC. No independent specification-to-working-model agent development time is asserted. No PR opened.

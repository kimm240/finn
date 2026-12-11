# Copyright (C) 2026, Advanced Micro Devices, Inc.
# SPDX-License-Identifier: BSD-3-Clause
import pytest
from onnx import helper
from qonnx.custom_op.registry import getCustomOp


@pytest.mark.parametrize("lhs_dtype,rhs_dtype", [("INT8", "INT8"), ("INT27", "FLOAT32")])
def test_elementwise_resource_estimation_warns_about_arithmetic(lhs_dtype, rhs_dtype):
    node = helper.make_node(
        "ElementwiseMul_hls",
        ["lhs", "rhs"],
        ["out"],
        name="test_mul",
        domain="finn.custom_op.fpgadataflow.hls",
        lhs_dtype=lhs_dtype,
        rhs_dtype=rhs_dtype,
        out_dtype="FLOAT32" if rhs_dtype == "FLOAT32" else "INT16",
        lhs_shape=[1, 4],
        rhs_shape=[1, 4],
        out_shape=[1, 4],
    )
    inst = getCustomOp(node)
    with pytest.warns(UserWarning, match="exclude arithmetic LUT and DSP"):
        estimate = inst.node_res_estimation("xczu7ev-ffvc1156-2-e")
    assert set(estimate) == {"BRAM_18K", "BRAM_efficiency", "LUT", "URAM", "URAM_efficiency", "DSP"}

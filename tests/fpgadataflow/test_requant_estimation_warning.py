# Copyright (c) 2026, FINN contributors
# SPDX-License-Identifier: BSD-3-Clause

import pytest
from onnx import helper
from qonnx.custom_op.registry import getCustomOp


@pytest.mark.parametrize("op,domain", [
    ("Requant", "finn.custom_op.fpgadataflow"),
    ("Requant_hls", "finn.custom_op.fpgadataflow.hls"),
    ("Requant_rtl", "finn.custom_op.fpgadataflow.rtl"),
])
def test_unmodeled_requant_resources_warn(op, domain):
    node = helper.make_node(op, ["x", "scale", "bias"], ["y"], name="requant", domain=domain)
    inst = getCustomOp(node)
    with pytest.warns(UserWarning, match="Requant.*resource.*not modeled"):
        result = inst.node_res_estimation("xczu7ev-ffvc1156-2-e")
    assert result["LUT"] == 0
    assert result["BRAM_18K"] == 0
    assert result["DSP"] == 0

# Copyright (C) 2026, Advanced Micro Devices, Inc.
# SPDX-License-Identifier: BSD-3-Clause
import pytest
from onnx import helper
from qonnx.custom_op.registry import getCustomOp


def make_mvau(tmem, no_activation=0):
    node = helper.make_node(
        "MVAU_hls",
        ["inp", "weight", "thresh"],
        ["out"],
        name="mvau",
        domain="finn.custom_op.fpgadataflow.hls",
        backend="fpgadataflow",
        MW=147,
        MH=tmem,
        SIMD=1,
        PE=1,
        inputDataType="INT8",
        weightDataType="INT8",
        outputDataType="UINT8",
        accDataType="INT20",
        noActivation=no_activation,
        ram_style_thresholds="auto",
    )
    return getCustomOp(node)


@pytest.mark.parametrize(
    "depth,auto_binds_lutram", [(1, False), (2, True), (64, True), (65, False)]
)
def test_auto_threshold_lut_estimate_tracks_codegen(depth, auto_binds_lutram):
    inst = make_mvau(depth)
    pragmas = inst.threshold_memory_pragmas(inst.calc_tmem(), "auto")
    assert any("impl=lutram" in pragma for pragma in pragmas) == auto_binds_lutram
    auto_estimate = inst.lut_estimation("xczu7ev-ffvc1156-2-e")
    inst.set_nodeattr("ram_style_thresholds", "distributed" if auto_binds_lutram else "block")
    assert auto_estimate == inst.lut_estimation("xczu7ev-ffvc1156-2-e")


def test_no_activation_does_not_estimate_threshold_memory():
    inst = make_mvau(64, no_activation=1)
    auto_estimate = inst.lut_estimation("xczu7ev-ffvc1156-2-e")
    inst.set_nodeattr("ram_style_thresholds", "distributed")
    assert auto_estimate == inst.lut_estimation("xczu7ev-ffvc1156-2-e")

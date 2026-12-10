import pytest

from onnx import helper
from qonnx.custom_op.registry import getCustomOp


@pytest.mark.parametrize(
    "th,mode,expected", [(1, "external_mem", 64), (2, "external_mem", 0), (1, "external", 0)]
)
def test_external_weight_buffer_bram(th, mode, expected):
    node = helper.make_node(
        "MVAU_rtl",
        ["inp", "weights"],
        ["out"],
        domain="finn.custom_op.fpgadataflow.rtl",
        backend="fpgadataflow",
        MW=576,
        MH=64,
        PE=32,
        SIMD=4,
        TH=th,
        inputDataType="INT8",
        weightDataType="INT8",
        outputDataType="INT32",
        mem_mode=mode,
        noActivation=1,
        numInputVectors=[1, 56, 56],
    )
    op = getCustomOp(node)
    assert op.bram_estimation("xczu7ev-ffvc1156-2-e") == expected


def test_external_weight_buffer_wide_words_bram():
    node = helper.make_node(
        "MVAU_rtl",
        ["inp", "weights"],
        ["out"],
        domain="finn.custom_op.fpgadataflow.rtl",
        backend="fpgadataflow",
        MW=576,
        MH=64,
        PE=8,
        SIMD=8,
        TH=1,
        inputDataType="INT8",
        weightDataType="INT8",
        outputDataType="INT32",
        mem_mode="external_mem",
        noActivation=1,
        numInputVectors=[1, 56, 56],
    )
    assert getCustomOp(node).bram_estimation("xczu7ev-ffvc1156-2-e") == 64


def test_external_weight_buffer_deep_bram():
    node = helper.make_node(
        "MVAU_rtl",
        ["inp", "weights"],
        ["out"],
        domain="finn.custom_op.fpgadataflow.rtl",
        backend="fpgadataflow",
        MW=576,
        MH=64,
        PE=4,
        SIMD=1,
        TH=1,
        inputDataType="INT8",
        weightDataType="INT8",
        outputDataType="INT32",
        mem_mode="external_mem",
        noActivation=1,
        numInputVectors=[1, 56, 56],
    )
    assert getCustomOp(node).bram_estimation("xczu7ev-ffvc1156-2-e") == 64


def test_external_weight_buffer_24bit_words_bram():
    node = helper.make_node(
        "MVAU_rtl",
        ["inp", "weights"],
        ["out"],
        domain="finn.custom_op.fpgadataflow.rtl",
        backend="fpgadataflow",
        MW=576,
        MH=64,
        PE=8,
        SIMD=3,
        TH=1,
        inputDataType="INT8",
        weightDataType="INT8",
        outputDataType="INT32",
        mem_mode="external_mem",
        noActivation=1,
        numInputVectors=[1, 56, 56],
    )
    assert getCustomOp(node).bram_estimation("xczu7ev-ffvc1156-2-e") == 48


def test_external_weight_buffer_mixed_width_modes():
    # Vivado xczu7ev synth: 32 RAMB36 + 32 RAMB18, i.e. 96 BRAM18s.
    node = helper.make_node(
        "MVAU_rtl",
        ["inp", "weights"],
        ["out"],
        domain="finn.custom_op.fpgadataflow.rtl",
        backend="fpgadataflow",
        MW=3328,
        MH=256,
        PE=16,
        SIMD=13,
        TH=1,
        inputDataType="INT8",
        weightDataType="BINARY",
        outputDataType="INT32",
        mem_mode="external_mem",
        noActivation=1,
        numInputVectors=[1, 2],
    )
    assert getCustomOp(node).bram_estimation("xczu7ev-ffvc1156-2-e") == 96

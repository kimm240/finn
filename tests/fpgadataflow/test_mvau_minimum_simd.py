"""Regression coverage for legal HLS MVAU folding choices."""
import numpy as np
import pytest
from onnx import TensorProto, helper
from qonnx.core.datatype import DataType
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
from qonnx.util.basic import qonnx_make_model
from finn.transformation.fpgadataflow.set_folding import SetFolding


def make_mvau(width, kind):
    x = helper.make_tensor_value_info("x", TensorProto.FLOAT, [1, width])
    y = helper.make_tensor_value_info("y", TensorProto.FLOAT, [1, 16])
    node = helper.make_node(
        kind,
        ["x", "w"],
        ["y"],
        name="mvau",
        domain="finn.custom_op.fpgadataflow." + ("hls" if kind == "MVAU_hls" else "rtl"),
        backend="fpgadataflow",
        MW=width,
        MH=16,
        SIMD=1,
        PE=1,
        inputDataType="UINT8",
        weightDataType="INT8",
        outputDataType="INT32",
        noActivation=1,
        numInputVectors=[1],
    )
    m = ModelWrapper(qonnx_make_model(helper.make_graph([node], "mvau", [x], [y])))
    m.set_initializer("w", np.zeros((width, 16), dtype=np.float32))
    m.set_tensor_datatype("x", DataType["UINT8"])
    m.set_tensor_datatype("w", DataType["INT8"])
    m.set_tensor_datatype("y", DataType["INT32"])
    return m


@pytest.mark.parametrize("width,expected", [(1024, 1), (1025, 5), (1152, 2), (4608, 6)])
def test_hls_folding_respects_codegen_minimum(width, expected):
    model = make_mvau(width, "MVAU_hls")
    model = model.transform(
        SetFolding(
            target_cycles_per_frame=10**9,
            mvau_wwidth_max=8,
            two_pass_relaxation=False,
        )
    )
    op = getCustomOp(model.graph.node[0])
    simd = op.get_nodeattr("SIMD")
    assert simd == expected
    assert width % simd == 0
    assert simd * 1024 >= width
    op.defines("ipgen")


def test_rtl_folding_does_not_impose_hls_constraint():
    model = make_mvau(4608, "MVAU_rtl")
    model = model.transform(
        SetFolding(
            target_cycles_per_frame=10**9,
            mvau_wwidth_max=8,
            two_pass_relaxation=False,
        )
    )
    assert getCustomOp(model.graph.node[0]).get_nodeattr("SIMD") == 1

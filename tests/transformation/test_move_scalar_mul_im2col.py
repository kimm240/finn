import numpy as np
import pytest
from onnx import helper, TensorProto, numpy_helper
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.datatype import DataType
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.infer_shapes import InferShapes
from finn.transformation.streamline.move_scalar_mul_im2col import MoveScalarMulPastIm2Col


def make_model(pad_value=0, scale=0.25, fork=False):
    init = numpy_helper.from_array(np.array(scale, dtype=np.float32), "scale")
    mul = helper.make_node("Mul", ["x", "scale"], ["scaled"], name="mul")
    col = helper.make_node(
        "Im2Col",
        ["scaled"],
        ["y"],
        domain="qonnx.custom_op.general",
        name="col",
        stride=[1, 1],
        kernel_size=[2, 2],
        input_shape="(1, 2, 2, 1)",
        pad_amount=[1, 1, 1, 1],
        pad_value=pad_value,
    )
    outputs = [helper.make_tensor_value_info("y", TensorProto.FLOAT, None)]
    nodes = [mul, col]
    if fork:
        nodes.append(helper.make_node("Identity", ["scaled"], ["extra"], name="fork"))
        outputs.append(helper.make_tensor_value_info("extra", TensorProto.FLOAT, [1, 2, 2, 1]))
    g = helper.make_graph(
        nodes,
        "test",
        [helper.make_tensor_value_info("x", TensorProto.FLOAT, [1, 2, 2, 1])],
        outputs,
        [init],
    )
    m = helper.make_model(
        g,
        opset_imports=[
            helper.make_opsetid("", 13),
            helper.make_opsetid("qonnx.custom_op.general", 1),
        ],
    )
    m.ir_version = 10
    model = ModelWrapper(m).transform(InferShapes())
    model.set_tensor_datatype("x", DataType["FLOAT32"])
    model.set_tensor_datatype("scaled", DataType["FLOAT32"])
    return model


@pytest.mark.parametrize("scale", [0.25, -2.0, 0.0])
def test_preserves_output(scale):
    before = make_model(scale=scale)
    after = before.transform(MoveScalarMulPastIm2Col())
    x = np.arange(4, dtype=np.float32).reshape(1, 2, 2, 1)
    assert [n.op_type for n in after.graph.node] == ["Im2Col", "Mul"]
    np.testing.assert_array_equal(
        execute_onnx(before, {"x": x})["y"], execute_onnx(after, {"x": x})["y"]
    )


def test_nonzero_padding_not_rewritten():
    before = make_model(pad_value=1)
    after = before.transform(MoveScalarMulPastIm2Col())
    assert [n.op_type for n in after.graph.node] == ["Mul", "Im2Col"]


def test_fork_not_rewritten():
    before = make_model(fork=True)
    after = before.transform(MoveScalarMulPastIm2Col())
    assert [n.op_type for n in after.graph.node] == ["Mul", "Im2Col", "Identity"]


def test_streamline_integration():
    from finn.transformation.streamline import Streamline

    before = make_model(scale=0.25)
    after = before.transform(Streamline())
    x = np.arange(4, dtype=np.float32).reshape(1, 2, 2, 1)
    assert [node.op_type for node in after.graph.node] == ["Im2Col", "Mul"]
    np.testing.assert_array_equal(
        execute_onnx(before, {"x": x})["y"],
        execute_onnx(after, {after.graph.input[0].name: x})[after.graph.output[0].name],
    )

import numpy as np
import onnx
import onnxruntime as ort
import pytest
from onnx import TensorProto, helper, numpy_helper
from qonnx.core.modelwrapper import ModelWrapper
from finn.transformation.lower_conv1d import LowerConv1DTo2D


@pytest.mark.parametrize('groups,stride,pads,dilation', [(1, 1, [0, 0], 1), (1, 2, [1, 2], 1), (2, 1, [2, 1], 2)])
def test_conv1d_equivalence(groups, stride, pads, dilation):
    rng = np.random.default_rng(23)
    x = rng.standard_normal((1, 4, 19)).astype(np.float32)
    weight = rng.standard_normal((6, 4 // groups, 3)).astype(np.float32)
    bias = rng.standard_normal(6).astype(np.float32)
    output_len = (19 + sum(pads) - dilation * 2 - 1) // stride + 1
    graph = helper.make_graph(
        [helper.make_node('Conv', ['x', 'w', 'b'], ['y'], group=groups, strides=[stride], pads=pads, dilations=[dilation], kernel_shape=[3])],
        'conv1d', [helper.make_tensor_value_info('x', TensorProto.FLOAT, [1, 4, 19])],
        [helper.make_tensor_value_info('y', TensorProto.FLOAT, [1, 6, output_len])],
        [numpy_helper.from_array(weight, 'w'), numpy_helper.from_array(bias, 'b')],
    )
    proto = helper.make_model(graph, opset_imports=[helper.make_opsetid('', 13)], ir_version=8)
    original = proto.SerializeToString()
    converted = ModelWrapper(proto).transform(LowerConv1DTo2D())
    onnx.checker.check_model(converted.model)
    reference = ort.InferenceSession(original, providers=['CPUExecutionProvider']).run(None, {'x': x})[0]
    actual = ort.InferenceSession(converted.model.SerializeToString(), providers=['CPUExecutionProvider']).run(None, {'x': x})[0]
    np.testing.assert_allclose(actual, reference, rtol=1e-5, atol=1e-5)
    assert [n.op_type for n in converted.graph.node] == ['Unsqueeze', 'Conv', 'Squeeze']

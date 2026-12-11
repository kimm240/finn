# Copyright (c) 2026, FINN contributors
# SPDX-License-Identifier: BSD-3-Clause

import numpy as np
import onnx
import pytest
from onnx import TensorProto, helper, numpy_helper
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx

from finn.transformation.streamline.spatial_mean import ConvertSpatialReduceMeanToGlobalAveragePool


def make_model(axes, keepdims=1, opset=18, dynamic=False, rank=4):
    shape = [1, 2, 3, 4] if rank == 4 else [1, 2, 3]
    inputs = [helper.make_tensor_value_info("x", TensorProto.FLOAT, shape)]
    init = []
    node_inputs = ["x"]
    attrs = {"keepdims": keepdims}
    if axes is not None:
        if opset < 18:
            attrs["axes"] = axes
        else:
            node_inputs.append("axes")
            if dynamic:
                inputs.append(helper.make_tensor_value_info("axes", TensorProto.INT64, [len(axes)]))
            else:
                init.append(numpy_helper.from_array(np.asarray(axes, dtype=np.int64), "axes"))
    n = helper.make_node("ReduceMean", node_inputs, ["y"], **attrs)
    y = helper.make_tensor_value_info("y", TensorProto.FLOAT, [1, 2, 1, 1] if rank == 4 and axes in ([2, 3], [-1, -2], [3, 2], [-2, -1]) and keepdims == 1 else None)
    graph = helper.make_graph([n], "mean", inputs, [y], initializer=init)
    return ModelWrapper(helper.make_model(graph, opset_imports=[helper.make_opsetid("", opset)]))


@pytest.mark.parametrize("axes,opset", [([2, 3], 18), ([-1, -2], 18), ([3, 2], 13), ([-2, -1], 13)])
def test_equivalent_spatial_means(axes, opset):
    model = make_model(axes, opset=opset)
    x = np.random.default_rng(27).normal(size=(1, 2, 3, 4)).astype(np.float32)
    expected = execute_onnx(model, {"x": x})["y"]
    transformed = model.transform(ConvertSpatialReduceMeanToGlobalAveragePool())
    assert transformed.graph.node[0].op_type == "GlobalAveragePool"
    result = execute_onnx(transformed, {"x": x})["y"]
    np.testing.assert_allclose(result, expected, rtol=1e-6, atol=1e-6)


@pytest.mark.parametrize("axes,keepdims,dynamic,rank", [
    ([1, 2], 1, False, 4), ([2, 3], 0, False, 4),
    ([2, 3], 1, True, 4), (None, 1, False, 4),
    ([], 1, False, 4), ([2, 2], 1, False, 4),
    ([-6, 3], 1, False, 4), ([1, 2], 1, False, 3),
])
def test_unsupported_mean_is_unchanged(axes, keepdims, dynamic, rank):
    model = make_model(axes, keepdims=keepdims, dynamic=dynamic, rank=rank)
    result = model.transform(ConvertSpatialReduceMeanToGlobalAveragePool())
    assert result.graph.node[0].op_type == "ReduceMean"

def test_integrated_streamline():
    from finn.transformation.streamline import Streamline
    model = make_model([-1, -2])
    x = np.random.default_rng(3).normal(size=(1, 2, 3, 4)).astype(np.float32)
    expected = execute_onnx(model, {"x": x})["y"]
    model = model.transform(Streamline())
    assert model.graph.node[0].op_type == "GlobalAveragePool"
    np.testing.assert_allclose(execute_onnx(model, {model.graph.input[0].name: x})[model.graph.output[0].name], expected, rtol=1e-6, atol=1e-6)


def test_overridable_initializer_is_not_constant():
    model = make_model([2, 3])
    model.graph.input.append(helper.make_tensor_value_info("axes", TensorProto.INT64, [2]))
    model = model.transform(ConvertSpatialReduceMeanToGlobalAveragePool())
    assert model.graph.node[0].op_type == "ReduceMean"


@pytest.mark.parametrize("dtype", [TensorProto.INT32, TensorProto.INT64, TensorProto.UINT32, TensorProto.UINT64, TensorProto.BFLOAT16, TensorProto.UNDEFINED])
def test_unsupported_onnx_element_types_are_not_converted(dtype):
    model = make_model([2, 3])
    model.graph.input[0].type.tensor_type.elem_type = dtype
    model = model.transform(ConvertSpatialReduceMeanToGlobalAveragePool())
    assert model.graph.node[0].op_type == "ReduceMean"


@pytest.mark.parametrize("dtype", [TensorProto.FLOAT16, TensorProto.FLOAT, TensorProto.DOUBLE])
def test_supported_onnx_float_element_types_are_converted(dtype):
    model = make_model([2, 3])
    model.graph.input[0].type.tensor_type.elem_type = dtype
    model = model.transform(ConvertSpatialReduceMeanToGlobalAveragePool())
    assert model.graph.node[0].op_type == "GlobalAveragePool"

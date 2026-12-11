# Copyright (c) 2026, FINN contributors
# SPDX-License-Identifier: BSD-3-Clause

from onnx import TensorProto, helper
from qonnx.transformation.base import Transformation


class ConvertSpatialReduceMeanToGlobalAveragePool(Transformation):
    """Convert static spatial means on rank-four tensors to ONNX global pooling.

    Only reduction over dimensions 2 and 3 with keepdims=1 is equivalent.
    Dynamic axes, empty axes, and unknown input ranks are deliberately left alone.
    """

    def apply(self, model):
        modified = False
        for node in list(model.graph.node):
            if node.op_type != "ReduceMean" or node.domain not in ("", "ai.onnx"):
                continue
            # ONNX ReduceMean supports integer and bfloat16 inputs, whereas
            # GlobalAveragePool permits only float16, float and double.
            info = model.get_tensor_valueinfo(node.input[0])
            if info is None or not info.type.HasField("tensor_type"):
                continue
            if info.type.tensor_type.elem_type not in (
                TensorProto.FLOAT16, TensorProto.FLOAT, TensorProto.DOUBLE
            ):
                continue
            shape = model.get_tensor_shape(node.input[0])
            if shape is None or len(shape) != 4:
                continue
            attrs = {a.name: helper.get_attribute_value(a) for a in node.attribute}
            if attrs.get("keepdims", 1) != 1:
                continue
            if len(node.input) > 1 and node.input[1]:
                if any(i.name == node.input[1] for i in model.graph.input):
                    continue
                axes = model.get_initializer(node.input[1])
                if axes is None or axes.ndim != 1:
                    continue
                axes = axes.tolist()
            else:
                axes = attrs.get("axes")
            if axes is None or len(axes) != 2:
                continue
            if any(axis < -4 or axis >= 4 for axis in axes):
                continue
            if sorted(axis % 4 for axis in axes) != [2, 3]:
                continue
            replacement = helper.make_node(
                "GlobalAveragePool", [node.input[0]], list(node.output), name=node.name
            )
            index = list(model.graph.node).index(node)
            model.graph.node.remove(node)
            model.graph.node.insert(index, replacement)
            modified = True
        return model, modified

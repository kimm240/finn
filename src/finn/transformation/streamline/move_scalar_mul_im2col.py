# Copyright (c) 2026, Advanced Micro Devices, Inc. All rights reserved.
# SPDX-License-Identifier: BSD-3-Clause
"""Move scalar input multiplication through zero-padded Im2Col."""
import numpy as np
from qonnx.custom_op.registry import getCustomOp
from qonnx.transformation.base import Transformation
from qonnx.transformation.infer_datatypes import InferDataTypes
from qonnx.transformation.infer_shapes import InferShapes


class MoveScalarMulPastIm2Col(Transformation):
    """Apply Im2Col(s*x) = s*Im2Col(x) when padding is zero.

    Non-zero padding makes this identity invalid. Scalar multiplication feeding
    multiple consumers or a graph output must not be moved in isolation.
    """

    def apply(self, model):
        graph = model.graph
        for mul in list(graph.node):
            if mul.op_type != "Mul" or len(mul.input) != 2:
                continue
            scale = model.get_initializer(mul.input[1])
            if scale is None or scale.size != 1 or not np.isfinite(scale).all():
                continue
            mid = mul.output[0]
            if any(v.name == mid for v in graph.output):
                continue
            consumers = model.find_consumers(mid)
            if consumers is None or len(consumers) != 1 or consumers[0].op_type != "Im2Col":
                continue
            im2col = consumers[0]
            inst = getCustomOp(im2col)
            pads = inst.get_nodeattr("pad_amount")
            if any(pads) and inst.get_nodeattr("pad_value") != 0:
                continue
            src, dst = mul.input[0], im2col.output[0]
            shape = model.get_tensor_shape(dst)
            if shape is None:
                continue
            src_dtype = model.get_tensor_datatype(src)
            index = list(graph.node).index(mul)
            graph.node.remove(mul)
            graph.node.remove(im2col)
            im2col.input[0] = src
            im2col.output[0] = mid
            mul.input[0] = mid
            mul.output[0] = dst
            graph.node.insert(index, im2col)
            graph.node.insert(index + 1, mul)
            model.set_tensor_shape(mid, shape)
            model.set_tensor_datatype(mid, src_dtype)
            model = model.transform(InferShapes())
            model = model.transform(InferDataTypes())
            return model, True
        return model, False

"""Experimental, opt-in ONNX Conv1D -> Conv2D rewrite for FINN preprocessing.

This changes tensor ranks locally only. FINN hardware conversion may still reject
other nodes in the graph, including the inserted Squeeze and Unsqueeze.
"""
import copy
import numpy as np
from onnx import helper, numpy_helper
from qonnx.transformation.base import Transformation


class LowerConv1DTo2D(Transformation):
    """Rewrite constant-weight 1D convolutions with explicit spatial axes.

    Requires ONNX opset >=13, fixed initializer weights, and explicit rank-3
    input shapes. Leaves other nodes untouched and preserves external names.
    """

    def apply(self, model):
        graph = model.graph
        opset = next((x.version for x in model.model.opset_import if x.domain in ('', 'ai.onnx')), 0)
        if opset < 13:
            raise ValueError('LowerConv1DTo2D requires ONNX opset >= 13')
        used = {x.name for x in graph.initializer}
        used.update(x.name for x in graph.value_info)
        used.update(x.name for x in graph.input)
        used.update(x.name for x in graph.output)
        used.update(v for node in graph.node for v in (*node.input, *node.output) if v)

        def fresh(base):
            candidate = base
            i = 0
            while candidate in used:
                i += 1
                candidate = f'{base}_{i}'
            used.add(candidate)
            return candidate

        nodes = []
        modified = False
        for node in graph.node:
            shape = model.get_tensor_shape(node.input[0]) if node.op_type == 'Conv' else None
            if node.op_type != 'Conv' or shape is None or len(shape) != 3:
                nodes.append(copy.deepcopy(node))
                continue
            weight = model.get_initializer(node.input[1])
            if weight is None or weight.ndim != 3:
                raise ValueError('Conv1D weights must be rank-3 initializers')
            attrs = {a.name: helper.get_attribute_value(a) for a in node.attribute}
            if attrs.get('auto_pad', b'NOTSET') not in (b'NOTSET', 'NOTSET'):
                raise ValueError('automatic padding is not yet supported')
            axes = fresh('conv1d_axis')
            lifted_in = fresh(node.input[0] + '_2d')
            lifted_out = fresh(node.output[0] + '_2d')
            lifted_weight = fresh(node.input[1] + '_2d')
            graph.initializer.append(numpy_helper.from_array(np.array([2], dtype=np.int64), axes))
            graph.initializer.append(numpy_helper.from_array(np.expand_dims(weight, 2), lifted_weight))
            nodes.append(helper.make_node('Unsqueeze', [node.input[0], axes], [lifted_in]))
            converted = copy.deepcopy(node)
            converted.input[0], converted.input[1], converted.output[0] = lifted_in, lifted_weight, lifted_out
            del converted.attribute[:]
            for name, value in attrs.items():
                if name in ('kernel_shape', 'strides', 'dilations'):
                    if len(value) != 1:
                        raise ValueError(f'Unexpected {name} rank')
                    value = [1, value[0]]
                elif name == 'pads':
                    if len(value) != 2:
                        raise ValueError('Unexpected pads rank')
                    value = [0, value[0], 0, value[1]]
                converted.attribute.append(helper.make_attribute(name, value))
            nodes.append(converted)
            nodes.append(helper.make_node('Squeeze', [lifted_out, axes], list(node.output)))
            modified = True
        if modified:
            del graph.node[:]
            graph.node.extend(nodes)
        return model, False

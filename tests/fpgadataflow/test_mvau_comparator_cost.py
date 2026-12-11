# Copyright (C) 2026, Advanced Micro Devices, Inc.
# SPDX-License-Identifier: BSD-3-Clause
import pytest
from test_mvau_auto_threshold_lut_estimate import make_mvau


@pytest.mark.parametrize("style,depth", [("block", 64), ("auto", 128)])
def test_comparator_cost_present_when_thresholds_not_lutram(style, depth):
    active = make_mvau(depth)
    inactive = make_mvau(depth, no_activation=1)
    active.set_nodeattr("ram_style_thresholds", style)
    inactive.set_nodeattr("ram_style_thresholds", style)
    # UINT8 gives 255 comparisons; INT20 accumulator and PE=1.
    delta = active.lut_estimation("xczu7ev-ffvc1156-2-e") - inactive.lut_estimation(
        "xczu7ev-ffvc1156-2-e"
    )
    assert abs(delta - 1.1 * 255 * 20) <= 1


def test_distributed_threshold_memory_cost_is_in_addition_to_comparators():
    block = make_mvau(64)
    dist = make_mvau(64)
    block.set_nodeattr("ram_style_thresholds", "block")
    dist.set_nodeattr("ram_style_thresholds", "distributed")
    delta = dist.lut_estimation("xczu7ev-ffvc1156-2-e") - block.lut_estimation(
        "xczu7ev-ffvc1156-2-e"
    )
    assert abs(delta - 1.1 * 255 * 20) <= 1

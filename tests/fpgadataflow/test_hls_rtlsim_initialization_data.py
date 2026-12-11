# Copyright (C) 2026, Advanced Micro Devices, Inc.
# SPDX-License-Identifier: BSD-3-Clause
from types import SimpleNamespace

import pytest

from finn.custom_op.fpgadataflow import hlsbackend


def prepare(tmp_path, monkeypatch, files):
    output = tmp_path / "sim"
    output.mkdir()
    sources = []
    for directory, content in files:
        d = tmp_path / directory
        d.mkdir(exist_ok=True)
        (d / "rom.dat").write_text(content)
        source = d / "model.v"
        source.write_text("module model; endmodule\n")
        sources.append(str(source))
    monkeypatch.setattr(hlsbackend, "make_build_dir", lambda prefix: str(output))
    monkeypatch.setattr(
        hlsbackend.finnxsi,
        "compile_sim_obj",
        lambda *args: (str(output), "xsim.dir/model/xsimk.so"),
    )
    attrs = {}
    inst = SimpleNamespace(
        onnx_node=SimpleNamespace(name="model"),
        get_all_verilog_filenames=lambda abspath: sources,
        get_nodeattr=lambda key: "",
        get_verilog_top_module_name=lambda: "model",
        set_nodeattr=lambda key, value: attrs.update({key: value}),
    )
    hlsbackend.HLSBackend.prepare_rtlsim(inst)
    return output, attrs


def test_rtlsim_stages_initialization_data(tmp_path, monkeypatch):
    output, attrs = prepare(tmp_path, monkeypatch, [("hdl", "1234\n")])
    assert (output / "rom.dat").read_text() == "1234\n"
    assert attrs["rtlsim_so"].endswith("xsim.dir/model/xsimk.so")


def test_identical_duplicate_initialization_data_is_allowed(tmp_path, monkeypatch):
    output, _ = prepare(tmp_path, monkeypatch, [("hdl1", "abcd"), ("hdl2", "abcd")])
    assert (output / "rom.dat").read_text() == "abcd"


def test_conflicting_initialization_data_is_rejected(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="rom.dat"):
        prepare(tmp_path, monkeypatch, [("hdl1", "aaaa"), ("hdl2", "bbbb")])

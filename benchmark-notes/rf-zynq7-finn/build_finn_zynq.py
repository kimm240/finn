#!/usr/bin/env python3
"""Build the existing full quantized RF model for the connected Zynq part."""
import json
import os
from pathlib import Path
import sys
import time
from finn.builder.build_dataflow_config import DataflowBuildConfig, DataflowOutputType
from finn.builder.build_dataflow import build_dataflow_cfg

root=Path('/home/user/ai-toolchain-benchmark-20261208')
os.chdir(root)
model=root/'rf/finn/rf_integer8_full.onnx'
fold=root/'rf/finn/output_integer8_auto/final_hw_config.json'
out=root/'rf/finn/output_integer8_zynq25_20261210'
out.mkdir(parents=True,exist_ok=False)
cfg=DataflowBuildConfig(output_dir=str(out),synth_clk_period_ns=40.0,
  fpga_part='xc7z020clg400-1',folding_config_file=str(fold),
  generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS,DataflowOutputType.STITCHED_IP,DataflowOutputType.OOC_SYNTH],
  save_intermediate_models=True,verbose=True,enable_build_pdb_debug=False,
  auto_fifo_depths=False,target_fps=None)
start=time.monotonic()
try:
    result=build_dataflow_cfg(str(model),cfg)
except Exception as exc:
    print('FINN_BUILD_EXCEPTION',repr(exc),flush=True)
    raise
print('FINN_BUILD_RESULT',json.dumps({'result':result,'elapsed_seconds':time.monotonic()-start,
    'part':cfg.fpga_part,'clock_ns':cfg.synth_clk_period_ns,'folding_config':str(fold)}),flush=True)
if result not in (0,None): sys.exit(1)

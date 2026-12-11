import json,time
from pathlib import Path
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from finn.core.onnx_exec import execute_onnx
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=root/'rf/finn/output_integer8_zynq25_20261210'
m=ModelWrapper(str(p/'intermediate_models/step_create_stitched_ip.onnx'))
m.set_metadata_prop('exec_mode','rtlsim')
m.set_metadata_prop('rtlsim_so','/home/user/ai-toolchain-benchmark-20261208/finn_build_zynq25_20261210/rtlsim_finn_design_wrapper_3syy9ewh/xsim.dir/finn_design_wrapper/xsimk.so')
xs=np.loadtxt(root/'rf/direct_integer8_finn_matched_20261210/native_220_inputs.txt',dtype=np.int32).reshape(220,2,1,128)
ys=np.loadtxt(root/'rf/direct_integer8_finn_matched_20261210/native_220_outputs.txt',dtype=np.int32).reshape(220,11)
result=[]
for i in range(3):
 x=xs[i:i+1].transpose(0,2,3,1).astype(np.float32); t=time.monotonic()
 y=execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name].reshape(11)
 if not np.array_equal(y,ys[i]):
  print('FAIL',i,'expected',ys[i].tolist(),'actual',y.tolist(),flush=True);raise SystemExit(1)
 entry={'sample':i,'outputs_matched':11,'cycles':m.get_metadata_prop('cycles_rtlsim'),'host_seconds':time.monotonic()-t}
 result.append(entry);print(json.dumps(entry),flush=True)
print('FINN_ZYNQ_RTLSIM_PASS',json.dumps(result),flush=True)

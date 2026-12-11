from pathlib import Path
import json,time,numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf');p=Path(__file__).resolve().parent
m=ModelWrapper(str(r/'finn/rf_integer8_full.onnx'))
f=np.loadtxt(p/'fixtures.txt',dtype=np.int64);assert f.shape==(4400,267)
indices=[0,199,400,799,1200,1599,2000,2399,2800,3199,3600,4399]
start=time.monotonic();results=[]
for i in indices:
 x=f[i,:256].astype(np.float32).reshape(1,2,1,128)
 y=execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name].reshape(-1)
 assert y.shape==(11,)
 expected=f[i,256:]
 matches=int(np.sum(y==expected));results.append({'index':i,'matched':matches})
 if matches!=11:raise ValueError('QONNX vs native mismatch at '+str(i))
report={'scope':'12 fresh RF samples, QONNX software versus native C++ integer reference; no RTL or board execution','samples':len(results),'matched_outputs':sum(x['matched'] for x in results),'indices':indices,'wall_seconds':time.monotonic()-start}
(p/'fresh12_qonnx_reference.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
